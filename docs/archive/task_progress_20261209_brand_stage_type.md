# 首頁品牌舞台字級平衡＋移除社群列（2026-12-09，已上線 4f8d557d）

**首頁品牌舞台字級平衡＋移除社群列（2026-12-09，本次上線）**

需求（使用者四點）：① `bc-stage-photo-list` 內咖啡照片增大一點、相對 `{ XX : : XX }` 時鐘字級減少一點；
② 照片內咖啡名稱稍微增大；③ 移除 `bc-stage-socials`；④ 手機／平板（≤991px）的
`Follow Your Rhythm`／`No......... Bullsh*t`／`Available for takeaway & Relaxing` 字級減少一點。

- **照片（只動 ≥992 與 ≤991 兩組，about 頁不動）**：照片區高 400→**440**／180→**198**vw/ratio、
  `--bc-hand-img-w` 280→**308**／126→**138.6**vw、兩段置中算式裡的「照片區高一半」220／99vw
  ——**三處必須同步**（＝照片高 ÷ 1.4286，環形照片才剛好填滿照片區）。
  實測照片：1440 = 280×400 → **308×440**、820 = 263×376 → **289×413**、390 = 125×179 → **138×196**。
- **名稱**：24/13/11 → **26/14/12px**（`--bc-hero-caption-h` 同步 68.4→71.0／42.9→44.2／38.9→40.2）。
  992 最窄桌機斷點名稱最長 144.7px ＜ 可用寬 190px ⇒ 仍單行。
- **時鐘**：只覆寫 `.bc-stage-time .h1`（不動 `--_fonts---h1--size`，否則標語與手機品牌名一起縮）：
  ≥992 = 90→**80**vw/ratio（@1440 90→80px）、≤991 = 45→**40**vw（@390 44.7→39.7、@991 113.5→100.9）。
  `{`／數字／`:` 的 rect 只變小、欄寬與照片環圓心不動。
- **≤991 標語與 marquee**：`#bc-stage-headline-fresh-beans`、`#bc-stage-headline-roasted-daily` 的 `.h1`
  45→**40**vw/ratio；`#bc-stage-marquee .p1` 16→**14**vw/ratio（桌機維持 2026-10-25 的 16vw）。
- **移除社群列**：`#bc-stage-socials`（3 個社群連結 ＋ hero 的 APNG 裝飾）整段 markup 從
  `partials/bc_brand_stage_hero.html`／`bc_brand_stage.html` 刪除，`bc-brand-stage.css` 的
  `display:none` 覆寫一併移除 ⇒ 第 6 列不再產生、下方內容上移；兩支 Rive 咖啡液
  （`bc_deco_duo.html`）不受影響（實測 about 1440／390 `data-bc-deco-ready=1` 兩格）。
- **驗證**：`manage.py check` 0 issue；Playwright 原生 context 量 1440/1280/991/820/767/390：
  0 console error、`scrollWidth == innerWidth`（無水平捲軸）、時鐘列中心 @1440 = 387（＝43%×900，未偏）、
  @1280 = 344（43%×800）。版號 `bc-brand-stage.css?v=20261126d → 20261209c`（index／about 同一次）。
