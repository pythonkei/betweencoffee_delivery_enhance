# eshop/views/api_views.py

import json
import logging
import time
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import JsonResponse
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

# ✅ 導入統一的API響應格式
from core.api_response import api_error, api_success
from eshop.api_utils import BaseApiView, OrderApiMixin, staff_api_required
from eshop.models import CoffeeQueue, OrderModel
from eshop.order_status_manager import OrderStatusManager
from eshop.queue_manager_refactored import CoffeeQueueManager

# 導入新的序列化和工具
from eshop.serializers import OrderDataSerializer
from eshop.time_calculation import unified_time_service  # ✅ 唯一時間服務

# ✅ 導入共用工具模塊

logger = logging.getLogger(__name__)


# ==================== 統一的訂單API ====================


class UnifiedOrderAPI(BaseApiView, OrderApiMixin):
    """統一的訂單API - 替換所有分散的訂單API"""

    order_model = OrderModel
    decorators = [login_required]

    def get(self, request, order_id=None):
        """獲取訂單信息"""
        try:
            if order_id:
                # 獲取單個訂單
                order = self.get_order(order_id)
                include_queue_info = (
                    request.GET.get("include_queue", "true").lower() == "true"
                )
                include_items = (
                    request.GET.get("include_items", "true").lower() == "true"
                )

                order_data = self.serialize_order(
                    order,
                    include_queue_info=include_queue_info,
                    include_items=include_items,
                )

                return self.success_response(data=order_data)
            else:
                # 獲取訂單列表
                status_filter = request.GET.get("status", "")
                time_range = request.GET.get("time_range", "today")
                page = int(request.GET.get("page", 1))
                page_size = int(request.GET.get("page_size", 20))

                # 構建查詢
                query = self.order_model.objects.all()

                # 權限過濾：員工查看所有，用戶只看自己的
                if not request.user.is_staff:
                    query = query.filter(user=request.user)

                # 狀態過濾
                if status_filter:
                    if status_filter == "active":
                        query = query.filter(status__in=["preparing", "ready"])
                    elif status_filter == "pending_payment":
                        query = query.filter(payment_status="pending", status="pending")
                    else:
                        query = query.filter(status=status_filter)

                # 時間範圍過濾
                if time_range == "today":
                    today_start = timezone.now().replace(
                        hour=0, minute=0, second=0, microsecond=0
                    )
                    query = query.filter(created_at__gte=today_start)
                elif time_range == "week":
                    week_start = timezone.now() - timedelta(days=7)
                    query = query.filter(created_at__gte=week_start)
                elif time_range == "month":
                    month_start = timezone.now() - timedelta(days=30)
                    query = query.filter(created_at__gte=month_start)

                # 分頁
                total = query.count()
                start_idx = (page - 1) * page_size
                end_idx = start_idx + page_size
                orders = query.order_by("-created_at")[start_idx:end_idx]

                # 序列化
                orders_data = [
                    self.serialize_order(
                        order, include_queue_info=False, include_items=False
                    )
                    for order in orders
                ]

                return self.success_response(
                    data=orders_data, total=total, page=page, page_size=page_size
                )

        except Exception as e:
            # ✅ 使用統一的錯誤處理
            logger.error(f"獲取訂單失敗: {str(e)}")
            return api_error(
                message=f"獲取訂單失敗: {str(e)}",
                status_code=500,
                details={"error_type": "order_retrieval"},
            )


class UnifiedQueueAPI(BaseApiView):
    """統一的隊列API"""

    decorators = [staff_api_required]

    def get(self, request):
        """獲取隊列信息"""
        try:
            status_filter = request.GET.get("status", "")
            queue_type = request.GET.get("type", "waiting")  # waiting, preparing, ready

            # 構建查詢
            query = CoffeeQueue.objects.all().select_related("order")

            if status_filter:
                query = query.filter(status=status_filter)
            else:
                # 默認根據類型過濾
                if queue_type == "waiting":
                    query = query.filter(status="waiting").order_by("position")
                elif queue_type == "preparing":
                    query = query.filter(status="preparing").order_by("position")
                elif queue_type == "ready":
                    query = query.filter(status="ready").order_by("position")
                elif queue_type == "all":
                    query = query.order_by("position")

            queue_items = list(query)

            # 序列化隊列數據
            queue_data = OrderDataSerializer.serialize_queue_list(
                queue_items, include_order_info=True
            )

            # 統計信息
            stats = {
                "waiting_count": CoffeeQueue.objects.filter(status="waiting").count(),
                "preparing_count": CoffeeQueue.objects.filter(
                    status="preparing"
                ).count(),
                "ready_count": CoffeeQueue.objects.filter(status="ready").count(),
                "total_count": CoffeeQueue.objects.count(),
            }

            return api_success(
                data={
                    "queue_items": queue_data,
                    "stats": stats,
                    "queue_type": queue_type,
                },
                message="隊列信息獲取成功",
            )

        except Exception as e:
            # ✅ 使用統一的錯誤處理
            logger.error(f"獲取隊列信息失敗: {str(e)}")
            return api_error(
                message=f"獲取隊列信息失敗: {str(e)}",
                status_code=500,
                details={"error_type": "queue_retrieval"},
            )

    def post(self, request, action=None, order_id=None):
        """隊列操作"""
        try:
            if not action and order_id:
                # 開始製作訂單
                return self.start_preparation(order_id, request.user.username)
            elif action == "ready" and order_id:
                # 標記為就緒 - 改為使用 OrderStatusManager
                return self.mark_as_ready_using_manager(order_id, request.user.username)
            elif action == "complete" and order_id:
                # 標記為完成 - 改為使用 OrderStatusManager
                return self.mark_as_complete_using_manager(
                    order_id, request.user.username
                )
            elif action == "reorder":
                # 重新排序隊列
                return self.reorder_queue(request)
            else:
                return api_error(
                    message="無效的操作",
                    status_code=400,
                    details={"action": action, "order_id": order_id},
                )

        except Exception as e:
            # ✅ 使用統一的錯誤處理
            logger.error(f"隊列操作失敗: {str(e)}")
            return api_error(
                message=f"隊列操作失敗: {str(e)}",
                status_code=500,
                details={"error_type": "queue_operation"},
            )

    def start_preparation(self, order_id, barista_name):
        """開始製作訂單（統一使用 OrderStatusManager）"""
        try:
            from eshop.order_status_manager import OrderStatusManager

            # 使用 OrderStatusManager 處理狀態變更
            result = OrderStatusManager.mark_as_preparing_manually(
                order_id=order_id, barista_name=barista_name
            )

            if not result["success"]:
                return api_error(
                    message=result["message"],
                    status_code=400,
                    details={"order_id": order_id},
                )

            logger.info(f"訂單 {order_id} 已開始製作，咖啡師: {barista_name}")

            return api_success(
                data=self.serialize_order_with_queue(result["order"]),
                message="已開始製作訂單",
            )

        except Exception as e:
            # ✅ 使用統一的錯誤處理
            logger.error(f"開始製作失敗: {str(e)}")
            return api_error(
                message=f"開始製作失敗: {str(e)}",
                status_code=500,
                details={"order_id": order_id, "error_type": "start_preparation"},
            )

    def mark_as_ready_using_manager(self, order_id, barista_name):
        """標記訂單為就緒 - 使用 OrderStatusManager"""
        try:
            logger.info(f"🔄 使用 OrderStatusManager 標記訂單 #{order_id} 為就緒")

            # 使用 OrderStatusManager
            result = OrderStatusManager.mark_as_ready_manually(order_id, barista_name)

            if result.get("success"):
                # 重新獲取訂單以序列化
                order = OrderModel.objects.get(id=order_id)
                order_data = self.serialize_order_with_queue(order)

                return api_success(data=order_data, message="訂單已標記為就緒")
            else:
                error_msg = result.get("error", "標記就緒失敗")
                logger.error(f"標記就緒失敗: {error_msg}")
                return api_error(
                    message=f"標記就緒失敗: {error_msg}",
                    status_code=400,
                    details={"order_id": order_id},
                )

        except Exception as e:
            # ✅ 使用統一的錯誤處理
            logger.error(f"標記就緒失敗: {str(e)}")
            return api_error(
                message=f"標記就緒失敗: {str(e)}",
                status_code=500,
                details={"order_id": order_id, "error_type": "mark_ready"},
            )

    def mark_as_complete_using_manager(self, order_id, staff_name):
        """標記訂單為完成 - 使用 OrderStatusManager"""
        try:
            logger.info(f"🔄 使用 OrderStatusManager 標記訂單 #{order_id} 為完成")

            # 使用 OrderStatusManager
            result = OrderStatusManager.mark_as_completed_manually(order_id, staff_name)

            if result.get("success"):
                # 重新獲取訂單以序列化
                order = OrderModel.objects.get(id=order_id)
                order_data = self.serialize_order_with_queue(order)

                return api_success(data=order_data, message="訂單已標記為完成")
            else:
                error_msg = result.get("error", "標記完成失敗")
                logger.error(f"標記完成失敗: {error_msg}")
                return api_error(
                    message=f"標記完成失敗: {error_msg}",
                    status_code=400,
                    details={"order_id": order_id},
                )

        except Exception as e:
            # ✅ 使用統一的錯誤處理
            logger.error(f"標記完成失敗: {str(e)}")
            return api_error(
                message=f"標記完成失敗: {str(e)}",
                status_code=500,
                details={"order_id": order_id, "error_type": "mark_complete"},
            )

    def reorder_queue(self, request):
        """重新排序隊列"""
        try:
            data = self.get_json_data(request)
            new_order = data.get("order", [])

            if not new_order:
                return api_error(
                    message="無效的排序數據", status_code=400, details={"data": data}
                )

            queue_manager = CoffeeQueueManager()
            success = queue_manager.reorder_queue(new_order)

            if success:
                return api_success(message="隊列重新排序成功")
            else:
                return api_error(
                    message="隊列重新排序失敗",
                    status_code=500,
                    details={"new_order": new_order},
                )

        except Exception as e:
            # ✅ 使用統一的錯誤處理
            logger.error(f"重新排序隊列失敗: {str(e)}")
            return api_error(
                message=f"重新排序隊列失敗: {str(e)}",
                status_code=500,
                details={"error_type": "reorder_queue"},
            )

    def serialize_order_with_queue(self, order):
        """序列化訂單及隊列信息"""
        order_data = OrderDataSerializer.serialize_order(
            order, include_queue_info=True, include_items=True
        )
        return order_data


# ==================== 新的API端點 ====================


@csrf_exempt
@require_POST
@staff_api_required
def api_mark_order_as_ready(request, order_id):
    """API: 手動標記訂單為就緒（使用OrderStatusManager）"""
    try:
        logger.info(
            f"📋 API: 員工 {request.user.username} 請求標記訂單 #{order_id} 為就緒"
        )

        # 使用 OrderStatusManager
        staff_name = request.user.username
        result = OrderStatusManager.mark_as_ready_manually(order_id, staff_name)

        if result.get("success"):
            logger.info(f"✅ API: 訂單 #{order_id} 已標記為就緒")

            # 修復：移除無法序列化的對象，只返回可序列化的數據
            serializable_result = {
                "success": True,
                "order_id": order_id,
                "message": f"訂單 #{order_id} 已標記為就緒",
                "staff_name": staff_name,
                "timestamp": timezone.now().isoformat(),
            }

            # 如果有隊列項信息，添加可序列化的部分
            if "queue_item" in result and result["queue_item"]:
                queue_item = result["queue_item"]
                serializable_result["queue_item"] = {
                    "id": queue_item.id,
                    "status": queue_item.status,
                    "actual_completion_time": (
                        queue_item.actual_completion_time.isoformat()
                        if queue_item.actual_completion_time
                        else None
                    ),
                }

            return JsonResponse(serializable_result)
        else:
            logger.error(
                f"❌ API: 標記訂單 #{order_id} 為就緒失敗: {result.get('error')}"
            )
            return api_error(
                message=result.get("error", "標記就緒失敗"),
                status_code=400,
                details={"order_id": order_id},
            )

    except Exception as e:
        # ✅ 使用統一的錯誤處理
        logger.error(f"❌ API: 標記訂單為就緒失敗: {str(e)}")
        return api_error(
            message=f"伺服器錯誤: {str(e)}",
            status_code=500,
            details={"order_id": order_id, "error_type": "api_mark_ready"},
        )


@csrf_exempt
@require_POST
@staff_api_required
def api_mark_order_as_completed(request, order_id):
    """API: 手動標記訂單為已提取（使用OrderStatusManager）"""
    try:
        logger.info(
            f"📋 API: 員工 {request.user.username} 請求標記訂單 #{order_id} 為已提取"
        )

        # 使用 OrderStatusManager
        staff_name = request.user.username
        result = OrderStatusManager.mark_as_completed_manually(order_id, staff_name)

        if result.get("success"):
            logger.info(f"✅ API: 訂單 #{order_id} 已標記為已提取")
            return JsonResponse(result)
        else:
            logger.error(
                f"❌ API: 標記訂單 #{order_id} 為已提取失敗: {result.get('error')}"
            )
            return api_error(
                message=result.get("error", "標記已提取失敗"),
                status_code=400,
                details={"order_id": order_id},
            )

    except Exception as e:
        # ✅ 使用統一的錯誤處理
        logger.error(f"❌ API: 標記訂單為已提取失敗: {str(e)}")
        return api_error(
            message=f"伺服器錯誤: {str(e)}",
            status_code=500,
            details={"order_id": order_id, "error_type": "api_mark_completed"},
        )


@csrf_exempt
@require_POST
@staff_api_required
def api_expedite_order(request, order_id):
    """API: 切換優先處理狀態 + 重新排隊"""
    try:
        from eshop.models import CoffeeQueue, OrderModel
        from eshop.queue_manager_refactored import CoffeeQueueManager
        from django.shortcuts import get_object_or_404

        order = get_object_or_404(OrderModel, id=order_id)
        queue_item = CoffeeQueue.objects.filter(order=order).first()

        new_expedited = True
        if queue_item:
            # Toggle: if already expedited, remove it
            new_expedited = not queue_item.is_expedited
            queue_item.is_expedited = new_expedited
            queue_item.save()
            logger.info(f"✅ 優先處理切換訂單 #{order_id}: is_expedited={new_expedited}")

            # 重新排隊：調用隊列管理器的重新計算
            try:
                manager = CoffeeQueueManager()
                manager.recalculate_all__times()
                logger.info(f"🔄 重新排隊完成（訂單 #{order_id} 優先處理切換後）")
            except Exception as re_e:
                logger.warning(f"⚠️ 重新排隊失敗: {str(re_e)}")
        else:
            logger.warning(f"⚠️ 優先處理 #{order_id}: 未找到對應隊列項")

        return api_success(
            data={"order_id": order_id, "is_expedited": new_expedited},
            message=f"訂單 #{order_id} 已{'設為優先處理' if new_expedited else '取消優先處理'}",
        )
    except Exception as e:
        logger.error(f"❌ 優先處理訂單 #{order_id} 失敗: {str(e)}")
        return api_error(message=f"優先處理失敗: {str(e)}", status_code=500)


# ==================== 倒計時API（保持不變） ====================


@method_decorator(login_required, name="dispatch")
class CountdownAPI(View):
    """倒數計時API"""

    def get(self, request, order_id):
        try:
            order = OrderModel.objects.get(id=order_id)

            # 驗證訂單屬於當前用戶
            if request.user.is_authenticated and order.user != request.user:
                return api_error(
                    message="無權存取此訂單",
                    status_code=403,
                    details={"order_id": order_id, "user_id": request.user.id},
                )

            if order.payment_status != "paid":
                return api_error(
                    message="訂單未支付",
                    status_code=400,
                    details={
                        "order_id": order_id,
                        "payment_status": order.payment_status,
                    },
                )

            # 使用統一的序列化器
            order_data = OrderDataSerializer.serialize_order(
                order, include_queue_info=True, include_items=False
            )

            return api_success(data=order_data, message="訂單倒計時信息獲取成功")

        except OrderModel.DoesNotExist:
            return api_error(
                message="訂單不存在", status_code=404, details={"order_id": order_id}
            )
        except Exception as e:
            # ✅ 使用統一的錯誤處理
            logger.error(f"倒數API錯誤: {str(e)}", exc_info=True)
            return api_error(
                message="伺服器錯誤",
                status_code=500,
                details={"order_id": order_id, "error_type": "countdown_api"},
            )


# ==================== 統計API ====================


@csrf_exempt
@require_GET
@staff_api_required
def get_dashboard_stats(request):
    """獲取儀表板統計數據"""
    try:
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        # 今日訂單統計
        today_orders = OrderModel.objects.filter(created_at__gte=today_start)
        today_count = today_orders.count()
        today_revenue = sum(
            order.total_price
            for order in today_orders
            if order.payment_status == "paid"
        )

        # 隊列統計
        waiting_count = CoffeeQueue.objects.filter(status="waiting").count()
        preparing_count = CoffeeQueue.objects.filter(status="preparing").count()
        ready_count = CoffeeQueue.objects.filter(status="ready").count()

        # 支付統計
        pending_payment_count = OrderModel.objects.filter(
            payment_status="pending", status="pending", payment_timeout__gt=now
        ).count()

        stats = {
            "today": {
                "orders": today_count,
                "revenue": float(today_revenue),
            },
            "queue": {
                "waiting": waiting_count,
                "preparing": preparing_count,
                "ready": ready_count,
                "total": waiting_count + preparing_count + ready_count,
            },
            "payments": {
                "pending": pending_payment_count,
            },
            "timestamp": now.isoformat(),
        }

        return api_success(data=stats, message="儀表板統計數據獲取成功")

    except Exception as e:
        # ✅ 使用統一的錯誤處理
        logger.error(f"獲取統計數據失敗: {str(e)}")
        return api_error(
            message=f"獲取統計數據失敗: {str(e)}",
            status_code=500,
            details={"error_type": "dashboard_stats"},
        )


# ==================== 簡化的舊API（兼容性） ====================


@csrf_exempt
@require_GET
@login_required
def get_recent_orders(request):
    """獲取最近訂單（兼容舊API）"""
    try:
        # 使用統一的API
        unified_api = UnifiedOrderAPI()
        unified_api.request = request
        return unified_api.get(request)

    except Exception as e:
        # ✅ 使用統一的錯誤處理
        logger.error(f"獲取最近訂單失敗: {str(e)}")
        return api_error(
            message=f"獲取最近訂單失敗: {str(e)}",
            status_code=500,
            details={"error_type": "recent_orders"},
        )


# 在适当的地方使用缓存查询
@csrf_exempt
@require_GET
@login_required
def get_active_orders(request):
    """获取活动订单（使用缓存）"""
    try:
        from .query_optimizer import query_optimizer

        # 使用缓存的查询
        orders = query_optimizer.get_active_orders_cached(
            request.user if request.user.is_authenticated else None
        )

        # 序列化
        orders_data = [
            OrderDataSerializer.serialize_order(
                order, include_queue_info=True, include_items=False
            )
            for order in orders
        ]

        return api_success(
            data={
                "orders": orders_data,
                "count": len(orders_data),
                "cached": True,  # 指示是否来自缓存
            },
            message="活動訂單獲取成功",
        )

    except Exception as e:
        # ✅ 使用統一的錯誤處理
        logger.error(f"获取活动订单失败: {str(e)}")
        return api_error(
            message=f"獲取活動訂單失敗: {str(e)}",
            status_code=500,
            details={"error_type": "active_orders"},
        )


@csrf_exempt
@require_GET
def get_quick_order_times(request):
    """獲取快速訂單時間信息API"""
    try:
        result = unified_time_service.calculate_all_quick_order_times()
        return api_success(data=result, message="快速訂單時間信息獲取成功")

    except Exception as e:
        # ✅ 使用統一的錯誤處理
        logger.error(f"獲取快速訂單時間信息失敗: {str(e)}")
        return api_error(
            message=f"獲取快速訂單時間信息失敗: {str(e)}",
            status_code=500,
            details={"error_type": "quick_order_times"},
        )


@csrf_exempt
@require_POST
@staff_api_required
def update_order_pickup_times_api(request):
    """更新訂單取貨時間API（僅限員工）"""
    try:
        data = json.loads(request.body)
        order_ids = data.get("order_ids", [])

        if not order_ids:
            return api_error(
                message="未提供訂單ID", status_code=400, details={"data": data}
            )

        result = unified_time_service.update_order_pickup_times(order_ids)
        return api_success(data=result, message="訂單取貨時間更新成功")

    except json.JSONDecodeError:
        return api_error(
            message="無效的JSON數據",
            status_code=400,
            details={"request_body": str(request.body)},
        )

    except Exception as e:
        # ✅ 使用統一的錯誤處理
        logger.error(f"更新訂單取貨時間API失敗: {str(e)}")
        return api_error(
            message=f"更新訂單取貨時間API失敗: {str(e)}",
            status_code=500,
            details={"error_type": "update_pickup_times"},
        )


# ==================== 健康檢查API ====================


@csrf_exempt
@require_GET
def health_check(request):
    """系統健康檢查端點"""
    try:
        # 檢查資料庫連接
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            db_ok = True

        # 檢查隊列系統（2026-12-03：改用 ORM aggregate。原 CoffeeQueueManager.get_queue_stats()
        # 方法不存在，導致此端點長期回 503 degraded，無法當 keep-alive 監測目標）
        queue_ok = True
        try:
            queue_stats = CoffeeQueue.objects.aggregate(
                waiting=Count("id", filter=Q(status="waiting")),
                preparing=Count("id", filter=Q(status="preparing")),
                ready=Count("id", filter=Q(status="ready")),
            )
        except Exception:
            queue_ok = False
            queue_stats = None

        # 檢查時間服務（方法名為 get_hong_kong_time()）
        time_ok = True
        try:
            current_time = unified_time_service.get_hong_kong_time().isoformat()
        except Exception:
            time_ok = False
            current_time = None

        # 構建回應
        response_data = {
            "status": "healthy" if db_ok and queue_ok and time_ok else "degraded",
            "timestamp": timezone.now().isoformat(),
            "services": {
                "database": {
                    "status": "healthy" if db_ok else "unhealthy",
                    "message": (
                        "Database connection OK"
                        if db_ok
                        else "Database connection failed"
                    ),
                },
                "queue_system": {
                    "status": "healthy" if queue_ok else "unhealthy",
                    "message": "Queue system OK" if queue_ok else "Queue system failed",
                    "stats": queue_stats,
                },
                "time_service": {
                    "status": "healthy" if time_ok else "unhealthy",
                    "message": "Time service OK" if time_ok else "Time service failed",
                    "current_time": current_time,
                },
            },
            "version": "1.0.0",
            "message": "BetweenCoffee Delivery System",
        }

        status_code = 200 if db_ok and queue_ok and time_ok else 503

        return api_success(
            data=response_data, message="健康檢查完成", status_code=status_code
        )

    except Exception as e:
        # ✅ 使用統一的錯誤處理
        logger.error(f"健康檢查失敗: {str(e)}")
        return api_error(
            message=f"Health check failed: {str(e)}",
            status_code=503,
            details={"error_type": "health_check"},
        )


# ==================== FPS 動態 QR Code API ====================


@csrf_exempt
@login_required
def generate_fps_qr_api(request):
    """
    FPS 動態 QR Code 生成 API
    用於 order_confirm.html 頁面中 FPS 支付選項展開時動態加載 QR Code

    安全修復（2026-08-01）：加入登入要求，防止任意用戶生成 QR Code
    """
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "僅支持 POST 請求"}, status=405)

    try:
        data = json.loads(request.body)
        amount = data.get("amount", "0")
        reference = data.get("reference", f"BC{int(time.time()) % 1000000:06d}")

        # 創建一個臨時訂單對象來生成 QR Code
        from eshop.fps_utils import generate_fps_qr_code

        # 使用一個簡單的對象來模擬訂單
        class TempOrder:
            def __init__(self, amount, ref):
                self.total_price = amount
                self.id = int(time.time()) % 1000000

        temp_order = TempOrder(amount, reference)
        qr_code = generate_fps_qr_code(temp_order)

        if qr_code:
            return JsonResponse(
                {
                    "success": True,
                    "qr_code": qr_code,
                    "reference": reference,
                    "amount": amount,
                }
            )
        else:
            return JsonResponse({"success": False, "error": "無法生成 QR Code"})

    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "無效的 JSON 數據"})
    except Exception as e:
        logger.error(f"FPS QR Code 生成失敗: {str(e)}")
        return JsonResponse({"success": False, "error": str(e)})


# ==================== 線下付款確認 API（統一，員工端） ====================


@csrf_exempt
@require_POST
def api_confirm_offline_payment(request, order_id, payment_method):
    """
    統一處理員工確認線下付款（FPS / 現金）API

    由員工端製作隊列頁面調用，當員工確認款項已收到時，
    將訂單從 payment_pending 狀態轉為 paid，並根據訂單類型
    進入對應流程（咖啡→waiting，咖啡豆→ready）。

    POST 參數：
        staff_name: 員工名稱（可選）

    Args:
        order_id: 訂單 ID
        payment_method: 支付方式 ('fps' 或 'cash')

    Returns:
        JSON: {success, message, order_id, payment_status, status}
    """
    method_label = "FPS" if payment_method == "fps" else "現金"
    try:
        # 驗證員工權限（檢查是否為 staff 或 superuser）
        if not request.user.is_authenticated:
            return api_error(
                message="需要登入", status_code=401, details={"order_id": order_id}
            )

        if not (request.user.is_staff or request.user.is_superuser):
            return api_error(
                message="需要員工權限", status_code=403, details={"order_id": order_id}
            )

        # 獲取員工名稱
        staff_name = request.POST.get("staff_name", request.user.username)

        # 使用 OrderStatusManager 確認付款
        from eshop.order_status_manager import OrderStatusManager

        result = OrderStatusManager.confirm_offline_payment(
            order_id=order_id, payment_method=payment_method, staff_name=staff_name
        )

        if result.get("success"):
            logger.info(
                f"✅ API: 員工 {staff_name} 確認 {method_label} 付款，訂單 #{order_id}"
            )
            return api_success(
                data={
                    "order_id": order_id,
                    "payment_status": "paid",
                    "status": result.get("status", "waiting"),
                },
                message=result["message"],
            )
        else:
            logger.warning(
                f"⚠️ API: {method_label} 付款確認失敗: {result.get('message')}"
            )
            return api_error(
                message=result.get("message", "確認失敗"),
                status_code=400,
                details={"order_id": order_id},
            )

    except Exception as e:
        logger.error(f"❌ API: {method_label} 付款確認異常: {str(e)}")
        return api_error(
            message=f"{method_label} 付款確認失敗: {str(e)}",
            status_code=500,
            details={"order_id": order_id, "error_type": "confirm_offline_payment"},
        )


# ==================== 保留向後兼容的包裝函數 ====================


@csrf_exempt
@require_POST
def api_confirm_fps_payment(request, order_id):
    """保留向後兼容 - 調用統一的 api_confirm_offline_payment"""
    return api_confirm_offline_payment(request, order_id, "fps")


@csrf_exempt
@require_POST
def api_confirm_cash_payment(request, order_id):
    """保留向後兼容 - 調用統一的 api_confirm_offline_payment"""
    return api_confirm_offline_payment(request, order_id, "cash")


# ==================== 審計日誌 API ====================


@staff_api_required
@require_GET
def get_audit_logs_api(request):
    """
    獲取審計日誌 API

    支援過濾：
    - action: 動作類型過濾
    - staff: 員工名稱過濾
    - from: 開始日期 (ISO 格式或 YYYY-MM-DD)
    - to: 結束日期 (ISO 格式或 YYYY-MM-DD)
    - page: 頁碼 (預設 1)
    - per_page: 每頁筆數 (預設 20, 最大 100)
    - export: 設為 'csv' 匯出 CSV
    """
    try:
        from ..models.audit_log import AuditLog

        # 建立查詢
        queryset = AuditLog.objects.all()

        # 過濾：動作類型
        action = request.GET.get("action")
        if action:
            queryset = queryset.filter(action=action)

        # 過濾：員工名稱
        staff = request.GET.get("staff")
        if staff:
            queryset = queryset.filter(staff_name__icontains=staff)

        # 過濾：日期範圍（處理 timezone-aware 比對）
        from django.utils import timezone
        from datetime import datetime

        from_date = request.GET.get("from")
        to_date = request.GET.get("to")
        if from_date:
            try:
                from_dt = datetime.fromisoformat(from_date) if "T" in from_date else datetime.strptime(from_date, "%Y-%m-%d")
                from_dt = timezone.make_aware(from_dt) if timezone.is_naive(from_dt) else from_dt
                queryset = queryset.filter(created_at__gte=from_dt)
            except (ValueError, TypeError):
                pass
        if to_date:
            try:
                to_dt = datetime.fromisoformat(to_date) if "T" in to_date else datetime.strptime(to_date, "%Y-%m-%d")
                to_dt = to_dt.replace(hour=23, minute=59, second=59, microsecond=999999)
                to_dt = timezone.make_aware(to_dt) if timezone.is_naive(to_dt) else to_dt
                queryset = queryset.filter(created_at__lte=to_dt)
            except (ValueError, TypeError):
                pass

        # CSV 匯出
        export = request.GET.get("export")
        if export and export.lower() == "csv":
            import csv
            import io

            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(["時間", "員工", "操作", "訂單編號", "詳細資訊", "IP"])
            for log in queryset[:10000]:  # 限制最多 10000 筆
                writer.writerow(
                    [
                        log.created_at.isoformat(),
                        log.staff_name,
                        log.get_action_display(),
                        log.order_id or "",
                        str(log.detail),
                        log.ip_address or "",
                    ]
                )
            response = JsonResponse(
                {"csv": output.getvalue()}, content_type="application/json"
            )
            return response

        # 分頁
        page = int(request.GET.get("page", 1))
        per_page = min(int(request.GET.get("per_page", 20)), 100)
        total = queryset.count()

        start = (page - 1) * per_page
        end = start + per_page
        logs = queryset.select_related("order").only(
            "action", "staff_name", "order_id", "created_at", "ip_address", "detail"
        )[start:end]

        results = []
        for log in logs:
            results.append(
                {
                    "id": log.id,
                    "action": log.action,
                    "action_display": log.get_action_display(),
                    "staff_name": log.staff_name,
                    "order_id": log.order_id,
                    "order_number": log.order_id,
                    "detail": log.detail,
                    "ip_address": log.ip_address,
                    "created_at": log.created_at.isoformat(),
                }
            )

        return JsonResponse(
            {
                "success": True,
                "data": results,
                "total": total,
                "page": page,
                "per_page": per_page,
                "total_pages": (total + per_page - 1) // per_page,
            }
        )

    except Exception as e:
        logger.error(f"❌ 獲取審計日誌失敗: {str(e)}", exc_info=True)
        return JsonResponse({"success": False, "error": str(e)}, status=500)
