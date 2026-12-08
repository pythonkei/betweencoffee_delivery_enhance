# 首頁 TTFB 5.6s → 1.1s：QuerySet N+1（2026-12-06 已修並上線 `182740cd`／`dep-dcai683rjlhs73a3g2c0`）

> 2026-12-08 自 `task_progress.md` 封存（原檔超標 11.7K）。已結案＋已上線，只在追查效能細節時 grep。

- **現象**：正式站 `/` TTFB 5.5–6.0s（連 6 次一致、HEAD 也一樣），同一個 context builder 的
  `/landing/` 只有 0.99s、`/about/` 0.89s、`/coffee_menu/` 0.78s；Render CPU 0.3%（上限 0.15 core）、
  記憶體 120/512MB ⇒ 不是冷啟動、不是 CPU、不是頻寬，是**純 I/O 等待且只發生在 `/`**。
- **根因**：`views._build_landing_context()` 的 `hero_coffees` 是**未求值的 sliced QuerySet**，而
  `index.html:620-626`（21 次）＋ `partials/bc_brand_stage_hero.html:233-280`（44 次）共 **65 次**
  用 `hero_coffees.0` ~ `.6` 數字索引；Django 對未求值 QuerySet 做整數索引＝各發一次
  `LIMIT 1 OFFSET n` 且不回填 `_result_cache` ⇒ 首頁每次渲染 **71 queries**（實測；landing 6、about 3）。
- **修正**：`hot_coffees`／`all_coffees`／`hero_coffees`／`beans` 一律 `list(...)` 先求值（首頁 query 71 → **6**）；
  移除 `Index.get()` 內重複且未使用的 `shop_hot_coffees` 查詢。
- **附帶**（全站 baseline ≈0.85s/請求的來源）：`settings.py` Render `CONN_MAX_AGE` 0 → 60 ＋
  `CONN_HEALTH_CHECKS=True`（原本每請求重做 TCP/TLS 握手連 Supabase；可用環境變數 `DB_CONN_MAX_AGE`
  覆寫，設 0 即回復舊行為）；`SESSION_SAVE_EVERY_REQUEST` True → False（純瀏覽不再每請求 UPDATE
  `django_session`，購物車／結帳寫入會自動標記 `modified`，行為不變）。
- **實測（部署後，正式站）**：`/` **5.77s → 1.09~1.32s**（連 5 次）、`/landing/` 1.09–1.13s、
  `/about/` 0.96s、`/coffee_menu/` 0.70s、`/eshop/api/health/` 0.70s、`/health/` 0.10s（不碰 DB）；
  `bc-reviews.css?v=20261204a` 版號正確。本機 test client 渲染 218.5KB、14 個 `hero_bc_item`、
  0 個空 `src`、7 個 series caption 正常。
- **殘留成本**：DB 頁仍有 ~0.6s（pooler 在 `ap-northeast-1`、Render 在 `singapore`，每 query ≈70ms RTT）
  ⇒ 再降只剩「換同區 Supabase」或「減查詢」（首頁已 6 queries）。**P2 選配媒體瘦身**：hero_*.webm
  3.9MB／`bean_bg.webm` 2.26MB／`who_02.jpg` 847KB／`clip-coffee-ani.png` 809KB。
