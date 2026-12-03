# 免費方案防休眠（Render + Supabase）

> 2026-12-03 建立。目的：避免 Render 免費 Web Service 因閒置 spin down（使用者首訪要等 30–60 秒）、
> 以及 Supabase 免費專案因長期無 DB 活動被 pause（站台直接 500）。

## 一、兩件事要分清楚

| 平台 | 休眠條件 | 醒來方式 | 代價 |
|---|---|---|---|
| Render 免費 Web Service | **15 分鐘**無 HTTP 流量 → spin down | 下一個請求自動喚醒（約 30–60 秒） | 免費 750 instance hours/月；單一服務 24h 全開 ≈ 730h，仍在上限內 |
| Supabase 免費專案 | **連續 7 天**無 DB 活動 → pause | **必須**到 dashboard Restore（流量叫不醒） | 免費方案，restore 需手動 |

⇒ 對 `SELECT 1` 的健康端點每 5–10 分鐘打一次，就同時解決上面兩件事（有 DB 查詢才算 Supabase 的「活動」）。

## 二、打哪一個端點

| 端點 | 內容 | 用途 |
|---|---|---|
| `/health/` | 只回 JSON，**不碰 DB** | Render `render.yaml:17` 的 `healthCheckPath`（純存活探針，DB 掛掉也不該讓 Render 重啟容器） |
| `/eshop/api/health/` | `SELECT 1` + `CoffeeQueue` 統計 + 時間服務，健康回 **200**、異常回 **503** | **keep-alive / 監控用這個**（會產生 DB 活動） |

> 2026-12-03 修正：`/eshop/api/health/` 原本呼叫不存在的 `CoffeeQueueManager.get_queue_stats()` 與
> `unified_time_service.get_current_hk_time()`，導致它**長期回 503 degraded**（`eshop/views/api_views.py:729`）。
> 已改成 `CoffeeQueue.objects.aggregate(...)` 與 `unified_time_service.get_hong_kong_time()`。

## 三、做法 A：GitHub Actions（已入庫，零成本）

`.github/workflows/keep-alive.yml`：每 10 分鐘 curl `/eshop/api/health/`，失敗自動重試 3 次（吃 cold start）。

- 前提：repo 是 **public**（`pythonkei/betweencoffee_delivery_enhance` 目前是 public）→ Actions 分鐘數免費無限。
- 手動測試：GitHub → Actions → **Keep Alive (Render + Supabase)** → Run workflow。
- 限制：GitHub 排程本身會有數分鐘延遲；repo 連續 **60 天沒有 commit** 會被自動停用（按 Enable 即恢復）。
- 若 repo 改成 private：每次跑約 10–20 秒，一天 144 次 ≈ 約 720 分鐘/月，會吃掉免費 2000 分鐘的一部分。

## 四、做法 B：UptimeRobot（免費 50 個監控、最短 5 分鐘，建議設為主監控）

1. 註冊 https://uptimerobot.com（免費方案不需信用卡）。
2. **Add New Monitor**：
   - Monitor Type：`HTTP(s)`
   - Friendly Name：`Between Coffee 健康檢查`
   - URL：`https://betweencoffee-delivery-enhance-v1.onrender.com/eshop/api/health/`
   - Monitoring Interval：`5 minutes`
   - Alert Contacts：勾選 email（未設定就先 Add Alert Contact）
   - （進階）`Keyword` 監控可勾「Alert when keyword exists」並填 `"status": "degraded"` 來抓降級狀態，但一般 HTTP 監控已足夠。
3. 存檔後 5 分鐘內會看到 **Up**，並可在 **Response Time** 看到 200 與 ms 數。
4. 好處：順便變成「站台掛掉就寄信通知」的免費監控（比靜默失敗好）。

替代服務：`cron-job.org`（免費最短 1 分鐘）、BetterStack、HetrixTools，設定方式相同（貼同一個 URL）。
**Render Cron Job 不適用**：Render 的 cron job 最低要 paid instance type，免費方案無法建立。

## 五、怎麼確認真的有作用

- Render → service `srv-d8jce6rtqb8s73897t4g` → **Logs**：每 5–10 分鐘會出現一筆 `GET /eshop/api/health/` 的 request log。
- Render Metrics → `http_request_count` 會出現規則的脈波；CPU 幾乎為 0（只有 3 個輕查詢）。
- Supabase dashboard → Project 保持 Active，不會出現 7 天 inactivity 的 pause 警告。
- 本機快速驗證：
  ```bash
  curl -s -w '\n%{http_code}\n' https://betweencoffee-delivery-enhance-v1.onrender.com/eshop/api/health/ | head -c 400
  ```
  健康時應為 `200` 且 `"status": "healthy"`、`"database": {"status": "healthy"}`。

## 六、注意事項

- 免費方案「保持常開」= 750 instance hours/月上限內可接受；若同帳號還有其他免費服務就要留意總時數。
- 把 5 分鐘間隔改成 1 分鐘沒有額外好處（15 分鐘才會 spin down），反而增加冷啟風險外的無謂流量。
- 若之後升級 Render 付費方案，可直接刪掉 workflow 與 UptimeRobot 監控，只留 UptimeRobot 當「掛站通知」。
