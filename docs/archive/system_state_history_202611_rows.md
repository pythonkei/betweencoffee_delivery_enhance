# 04_SYSTEM_STATE 近期變更（封存：2026-11-09 以前的 2 列：11-10 / 11-11）

> 2026-12-09 由 `betweencoffee_memory_bank/04_SYSTEM_STATE.md` 的「近期變更」表移出，
> 讓該表維持「最近 14 筆」並符合 `scripts/docs_size_check.py` 的大小上限。

| 日期 | 內容 |
|---|---|
| 2026-11-11 | **品牌舞台 `#bc-brand-stage` 的 `footer*` class 全面改名為 `bc-stage-*`**（`b78d82d1`，外觀零變化）：16 組對照表寫在 `static/css/bc-brand-stage.css` 檔頭（`.footer`→`.bc-stage-content`、`.footer-time`→`.bc-stage-time`、`.footer-logo-*`→`.bc-stage-photo-*`、`.footer-socials`→`.bc-stage-socials`、`.m-footer-*`→`.bc-stage-m-*`、Webflow 拼錯的 `.foooter-mail`→`.bc-stage-marquee`…）；同步 2 partial＋CSS＋JS（`_footerLogoClick`→`_stagePhotoClick`）＋`index/about.html`（`?v=20261110c`）＋`docs/verify/` 六支 CDP 腳本 selector；**不動** `<footer>` 標籤、所有 `id`／`data-*` 與 `#bc-sticky-mv .foooter-mail`。驗證：CSS 套表後與改名前逐字元相同（245 規則）、partial 結構相同、`/` 390×844 六項幾何不變、`cdp_verify_bg_footer.py` 41/41 PASS |
| 2026-11-10 | ① **sukima「who」section 由 `/about/` 搬到首頁**「推薦頁面」雙卡下方（`15c2b93c`，只改兩個模板，CSS／JS 未動）；② **浮動購物車圖示定案 `04 手提包（線條）`**：`base.html` inline SVG 雙態（`.bc-fc-line`／`.bc-fc-solid`）＋`bc-components.css` `svg.bc-fc-icon` 尺寸，版號 `20261109a`；③ 品牌舞台子 class 改名完成並驗證（見 11-11） |
| 2026-10-31 | `/about/` 新增「字體輪播」（移植 eightdesign.co.jp `.PZL1xq_catch`：3 行 × 4 種字體、`.74s` step-end／每格 185ms、行相位 −0.09／−0.18s、純 CSS 無 JS＋`prefers-reduced-motion` 靜止），置於 `.bc-reviews-section` 正下方；樣式 `static/css/bc-catch.css`（本輪 `e9bdefdb` 才入庫） |
| 2026-10-24 | #60 品牌舞台環形照片列「第一張咖啡」改 goo 揭示（沿用標題文字的 `stdDeviation 50→0` 時間軸，不再 scale 0.5→1）；`bc-hand-ring.js/css`、`bc-brand-stage.js`（新增 `window.BC_MEDIA_REVEAL`）、index／about `?v=20261024a`（`7a073263` 已 push） |
| 2026-10-28 | capabilities 模組搬家（about→首頁）＋`--cap-scale` 等比放大（≥834 1.30／≥1280 1.40／≥1920 1.60）＋頁面置中；`/bean/<id>/` `.bc-staff` 字級放大（`bc-components.css?v=20261028a`）；自架 `trade-gothic` 字型＋`.bc-series-heading` 行距／字級；bean SERIES 括號滑桿搬到商品主區下方（`29eb67d1`／`f57eb768`／`f730abab`） |
| 2026-10-24 | #61 首頁「推薦頁面」雙卡（移植 union-tec.jp `recommendedPages`）＋同日調整：① 隱藏首頁 `#bc-stage-socials`（extra_css `.bc-brand-stage-hero #bc-stage-socials{display:none}`，`hidden` 屬性會被 `.footer-socials{display:flex}` 蓋掉）② 模組由 `.feed--video` 下方搬到 `.bc-brand-stage-hero` 正下方。新版號 `?v=20261024b`（css）／`20261024a`（js）（`d27f7c90` 已 push） |
| 2026-10-30 | 首頁「咖啡豆製程」捲動模組 `[2b-2]`（移植 union-tec.jp `homeService`：clip-path 膠囊→滿版、4 段輪播＋模糊轉清晰、標籤與網格字母；原生 JS 不依賴 Alpine／Lenis／three.js／GSAP）；素材 `images/home-service/hs-{1..4}{,-sp,-blur,-clip}.webp`（`scripts/make_hs_images.py` 產生）；完整數據 → `docs/archive/task_progress_20261102_home_service.md` |

> 2026-12-11 由 `04_SYSTEM_STATE.md` 封存（表格維持 13 筆）。
