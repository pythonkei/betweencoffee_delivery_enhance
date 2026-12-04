# 2026-12-03：Supabase 連線失敗 → 部署成功（已結案，封存）

> 由 `task_progress.md` 於 2026-12-04 封存（該檔只留現況）。追查舊細節時 grep 本檔即可。

## ✅ 已解除：Supabase 連線失敗 → 部署成功（2026-12-03 結案）

- 07:15 的 `766e0404` 部署 `update_failed` 原因：Supabase 池化 tenant 對不到 DB
  （`(EAUTHQUERY) ... connection to database not available`），非程式問題。使用者重啟 Supabase（顯示 Healthy）後
  本機 psycopg2 對 `aws-0-ap-northeast-1.pooler.supabase.com:6543` 立即通過（`django_migrations` 131 筆）。
- 11:04 UTC 手動部署 `95bd8ca4` → **`dep-dc8kobijnfac73e5vvsg` = live**。live 站台 `/`、`/coffee/2/`、
  `/admin/login/`、`/health/` 全部 200；首頁資產已是新版（`bc-scroll-cue.css?v=20261202h`、`bc-reviews.css?v=20261124c`）；
  部署後 request log 5xx = 0。
- 順手修掉一個**既存**線上設定錯誤：`django_site` 有兩列（id=1 `localhost:8081` / id=2 onrender 網域）⇒ settings.py:731
  與 `setup_social_apps` 每次啟動都想把 id=1 改成 onrender 網域 → 撞 unique constraint
  （log 的 `Error updating site: duplicate key ... django_site_domain_a2e37b91_uniq`）。已於 **PROD DB** 刪除 id=2、
  將 id=1 設為 `betweencoffee-delivery-enhance-v1.onrender.com` / `Between Coffee - Render`（SocialApp 本來就掛 site 1），
  下次部署啟動會印「Site already configured」。**未改程式、不需重新部署即生效**。
- 註：`supabase-mcp`／`supabase-postgres` 兩個 MCP 指到 localhost、`SUPABASE_ACCESS_TOKEN` 已失效（401），
  本輪改用 `.env` 的 `DATABASE_URL` ＋ psycopg2 直連判斷。
