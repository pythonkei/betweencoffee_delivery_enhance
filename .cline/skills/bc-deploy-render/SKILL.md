---
name: bc-deploy-render
description: 把 Between Coffee 推上正式站（Render）：部署前檢查、手動部署、追蹤 deploy 狀態與日誌、驗證版本號與 health 端點、排查 update_failed／503／正式站沒更新。當使用者說「部署」「上線」「正式站沒更新」「看一下部署狀態」時使用。
---

# Render 部署與驗收

## 0. 最重要的前提
**autoDeploy 已關閉（2026-10-06 起）⇒ `git push` 不會上線**，一定要到 dashboard 按 **Manual Deploy**。
Service：`srv-d8jce6rtqb8s73897t4g`（name `betweencoffee`、singapore、Docker、free、branch `main`、healthCheckPath `/health/`）。
資料庫在 Supabase，`DATABASE_URL` 由 Render env 注入（詳見 `docs/guides/RENDER_DEPLOY_GUIDE.md`、`render.yaml`）。

## 1. 部署前（任一項沒過就不要按部署）
```bash
git status --short                     # 要乾淨
python3 manage.py check                # 0 issues
python3 manage.py makemigrations --check
python3 scripts/docs_size_check.py
```
- 動過 `static/js/*.js`、`static/css/*.css` → **`?v=` 必須升**（`{% static '...' %}?v=YYYYMMDDx`）；
  影片免（`betweencoffee_delivery/views.py:72 _mv_versioned_static()` 自動用 mtime 當版號）。
- 新檔（CSS／JS／partial）必須和引用它的模板**同一個 commit**（曾漏 `bc-catch.css` → 正式站 404）。

## 2. 推送並確認檔案真的進庫
```bash
git push origin main
git ls-tree -r origin/main --name-only static/css static/js | grep <檔名>
```

## 3. 觸發部署
Render dashboard → 該 service → **Manual Deploy** → **Deploy latest commit**（不要用 Clear build cache 除非懷疑快取）。

## 4. 追蹤（有接 Render MCP 就直接查，比 dashboard 快）
- `list_deploys`（serviceId 如上）→ 找最新一筆與 `commit.id`。
- `get_deploy`（serviceId + deployId）→ `status` 應為 `live`；`update_failed`／`build_failed` 看 `logs`。
- `list_logs`（resource + `type: ["build"]` 或 `["app"]`）→ Docker build 錯誤、啟動 traceback。
- 沒接 MCP 就問使用者貼 dashboard 狀態；**不要瞎猜已上線**。

## 5. 驗收（部署完照這串跑）
```bash
BASE=https://betweencoffee-delivery-enhance-v1.onrender.com
curl -s -o /dev/null -w '%{http_code}\n' $BASE/health/            # 200（純存活探針，不碰 DB）
curl -s -o /dev/null -w '%{http_code}\n' $BASE/eshop/api/health/  # 200 healthy（會 SELECT，keep-alive 打這支）
curl -s -o /dev/null -w '%{http_code}\n' $BASE/                   # 200
curl -s -o /dev/null -w '%{http_code}\n' $BASE/coffee/2/          # 200
curl -s -o /dev/null -w '%{http_code} -> %{redirect_url}\n' $BASE/eshop/staff/order-management/  # 302→/accounts/login/
curl -s $BASE/ | grep -o 'bc-[a-z-]*\.css?v=[0-9a-z]*' | sort -u  # 要看到剛升的版號
```
- 版號沒變 ⇒ 部署沒生效或 `?v=` 忘了升（不是瀏覽器問題，先查這兩件事）。
- 落後 commit 數：`git rev-list --count <live-sha>..main`（部署後應為 0）。
- DBeaver／DB：部署時 `Dockerfile` 的 CMD 會自動跑 `migrate` → `setup_social_apps` → `cleanup_duplicate_user` → daphne，
  **不需要**手動 migrate（但 migration 有問題會讓整個啟動失敗，這是最常見的「部署成功但站掛掉」）。

## 6. 常見失敗對照
| 現象 | 原因／處理 |
|---|---|
| `update_failed` + `(EAUTHQUERY) ... connection to database not available` | Supabase 池化 tenant 掛掉／專案被 pause，**不是程式問題**；重啟或 Restore DB 後重新部署 |
| 啟動 log `django_site` duplicate key | PROD DB 有重複 site 列，見 `docs/archive/task_progress_20261203_supabase_deploy.md` |
| build 失敗 | 看 build log：`requirements.txt`／`Dockerfile`／`collectstatic` |
| 第一次 curl 逾時 30–60s | free plan cold start，curl 加重試（`--retry 3 --retry-delay 5`） |
| 想用 Render cron job | free plan 不支援（要付費）→ 改用 GitHub Actions，見 `docs/keep-alive.md` |

## 7. 不要做
- 不要把任何 key／連線字串寫進 repo 或技能文件（repo 是 public）。
- 不要為了「看起來有更新」去改無關檔案觸發重建。
- 不要在未驗證 health 前就回報「已上線」。

## 8. 資料殘留清理（只能在 Render Shell 跑）
本機 `.env` 是 dev DB，**本機跑命令清不到正式資料**。正式站健康檢查若報 `queue_system.ready` 很大：
```bash
python manage.py purge_stale_ready_queue --dry-run    # 先看數量／清單（days 預設 7）
python manage.py purge_stale_ready_queue --days 7      # 標記為已提取，不刪資料
```
`cleanup_queue` 只把 waiting 推成 ready、`cleanup_old_queues` 只刪 completed，**都清不掉 ready**。

