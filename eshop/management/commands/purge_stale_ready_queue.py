# eshop/management/commands/purge_stale_ready_queue.py
"""
清理卡在「已就緒（ready）」的舊佇列項目。

背景（2026-12-04 補）：
- `cleanup_queue` 只把超時的 waiting 推進成 ready（不刪除任何東西）
- `cleanup_old_queues` 只刪 status="completed" 的舊記錄
- `debug_queue --list` 只讀
⇒「做好了放很久沒人取餐」的 ready 殘留沒有任何命令處理
（正式站 /eshop/api/health/ 曾顯示 queue_system ready: 300）

處理方式：
- action=complete（預設）：走 OrderStatusManager.mark_as_completed_manually()
  → 訂單改 completed、picked_up_at 寫入、CoffeeQueue.status 同步、重算時間、
    送 WebSocket、寫審計日誌。**不刪資料**，訂單歷史保留。
- action=delete：只刪「訂單已 completed／cancelled」的佇列列；
  訂單還沒結案的會跳過並提示先跑 complete。
- 任何情況都先跑 --dry-run 看數量與清單再決定。

用法：
    python manage.py purge_stale_ready_queue --dry-run
    python manage.py purge_stale_ready_queue --days 7
    python manage.py purge_stale_ready_queue --days 7 --action delete --dry-run
"""
import logging
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db.models import Count
from django.utils import timezone

from eshop.models import CoffeeQueue
from eshop.order_status_manager import OrderStatusManager

logger = logging.getLogger(__name__)

# 訂單已是 completed 時，佇列列本身就能安全收尾，不需再走狀態流轉
QUEUE_ONLY_FIX_STATUSES = {"completed"}
# 這些狀態代表訂單已作廢，不該被這支命令「補成已完成」
NEVER_COMPLETE_STATUSES = {"cancelled"}
# delete 模式只允許刪這些狀態的訂單佇列列
DELETABLE_ORDER_STATUSES = {"completed", "cancelled"}


class Command(BaseCommand):
    help = "清理停在 ready 超過指定天數的佇列項目（預設標記訂單為已提取，不刪資料）"

    def add_arguments(self, parser):
        parser.add_argument(
            "--days",
            type=int,
            default=7,
            help="處理多少天前就停在 ready 的佇列（預設 7 天）",
        )
        parser.add_argument(
            "--action",
            choices=["complete", "delete"],
            default="complete",
            help="complete=標記訂單為已提取（保留歷史，預設）；delete=刪除已結案訂單的佇列列",
        )
        parser.add_argument(
            "--dry-run", action="store_true", help="模擬運行，不實際修改數據"
        )
        parser.add_argument(
            "--limit",
            type=int,
            default=500,
            help="單次最多處理幾筆（預設 500，0 = 不限）",
        )

    def handle(self, *args, **options):
        days = options["days"]
        action = options["action"]
        dry_run = options["dry_run"]
        limit = options["limit"]

        cutoff_time = timezone.now() - timedelta(days=days)

        stale_queues = (
            CoffeeQueue.objects.filter(status="ready", updated_at__lt=cutoff_time)
            .select_related("order")
            .order_by("updated_at")
        )
        total = stale_queues.count()

        self.stdout.write(
            f"找到 {total} 筆停在 ready 超過 {days} 天"
            f"（cutoff: {cutoff_time:%Y-%m-%d %H:%M}）"
        )

        if total == 0:
            self.stdout.write(self.style.SUCCESS("沒有需要處理的佇列項目"))
            return

        # 依訂單狀態分佈，讓使用者一眼看出這批殘留是什麼
        # （先 order_by() 清掉排序，否則 updated_at 會被帶進 GROUP BY，每組都變 1 筆）
        breakdown = {
            row["order__status"]: row["n"]
            for row in stale_queues.order_by()
            .values("order__status")
            .annotate(n=Count("id"))
        }
        self.stdout.write(f"訂單狀態分佈: {breakdown}")

        if limit and total > limit:
            stale_queues = stale_queues[:limit]
            self.stdout.write(
                self.style.WARNING(
                    f"本次只處理前 {limit} 筆（其餘請再跑一次或用 --limit 調整）"
                )
            )

        if dry_run:
            self.stdout.write(
                self.style.WARNING(f"模擬運行（action={action}），不會修改數據")
            )
            for queue in stale_queues:
                order = queue.order
                self.stdout.write(
                    f"  [queue #{queue.id}] 訂單 #{order.id}"
                    f" - {order.contact_name or '(無姓名)'}"
                    f" - order.status={order.status}"
                    f" - ready 停留自 {queue.updated_at:%Y-%m-%d %H:%M}"
                )
            self.stdout.write(
                f"合計 {min(total, limit) if limit else total} 筆；"
                "確認無誤後拿掉 --dry-run 再執行"
            )
            return

        processed = 0
        failed = 0
        skipped = 0

        for queue in stale_queues:
            order = queue.order
            label = (
                f"訂單 #{order.id} - {order.contact_name or '(無姓名)'}"
                f"（order.status={order.status}）"
            )

            if action == "delete":
                if order.status not in DELETABLE_ORDER_STATUSES:
                    skipped += 1
                    self.stdout.write(
                        self.style.WARNING(
                            f"  跳過 {label}：訂單尚未結案，請先跑 --action complete"
                        )
                    )
                    continue
                queue.delete()
                processed += 1
                self.stdout.write(f"  已刪除 {label} 的佇列列")
                continue

            # action == "complete"
            if order.status in NEVER_COMPLETE_STATUSES:
                skipped += 1
                self.stdout.write(
                    self.style.WARNING(f"  跳過 {label}：訂單已取消，不補成已完成")
                )
                continue

            if order.status in QUEUE_ONLY_FIX_STATUSES:
                # 訂單早就 completed，只是佇列列沒收尾 → 直接修正，不再跑狀態流轉
                queue.status = "completed"
                queue.position = 0
                queue.save(update_fields=["status", "position", "updated_at"])
                processed += 1
                self.stdout.write(f"  已收尾 {label} 的佇列列（訂單本來就已提取）")
                continue

            if order.status != "ready":
                skipped += 1
                self.stdout.write(
                    self.style.WARNING(
                        f"  跳過 {label}：狀態不是 ready，需人工判斷後處理"
                    )
                )
                continue

            try:
                result = OrderStatusManager.mark_as_completed_manually(
                    order_id=order.id, staff_name="purge_stale_ready_queue"
                )
            except Exception as e:
                # 單筆失敗不中斷整批
                failed += 1
                logger.error(f"處理訂單 #{order.id} 失敗: {str(e)}")
                self.stdout.write(self.style.ERROR(f"  處理失敗 {label}：{str(e)}"))
                continue

            if result.get("success"):
                processed += 1
                self.stdout.write(self.style.SUCCESS(f"  已標記為已提取 {label}"))
            else:
                failed += 1
                self.stdout.write(
                    self.style.ERROR(
                        f"  失敗 {label}："
                        f"{result.get('message') or result.get('error') or '未知錯誤'}"
                    )
                )

        if processed:
            self.stdout.write(self.style.SUCCESS(f"處理完成！成功 {processed} 筆"))
        if skipped:
            self.stdout.write(self.style.WARNING(f"跳過 {skipped} 筆"))
        if failed:
            self.stdout.write(self.style.ERROR(f"失敗 {failed} 筆"))

        remaining = CoffeeQueue.objects.filter(status="ready").count()
        self.stdout.write(f"目前仍停在 ready 的佇列共 {remaining} 筆")
