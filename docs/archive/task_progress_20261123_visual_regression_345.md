# 視覺回歸清單 #3／#4／#5 複驗（2026-11-23）

> 2026-11-23 從 `task_progress.md` 移出（控制 11.7K 預算）。結論：三項全部通過、無需改碼；以下為原始實測紀錄。

**視覺回歸清單 #3／#4／#5 複驗（行動端 `.bc-reviews-section` 縮放、`/bean_menu/` REAL 模組、yama `tax-nav` 平板層）— ✅ 2026-11-23 複驗通過，無需改碼**

- **#3 `.bc-reviews-section` 縮放**：`bc-reviews.css` 的 ≤768／≤480 媒體查詢**早已存在**、全尺寸走
  `calc(基準px * var(--rv-scale,1))`（首頁 `--lg` 給 1.15、其餘 1）⇒ 純 CSS、可逆，本次只複驗。
  實測（CDP dpr1）1440／768／390：section 高 首頁 **148／113／86**、about **129／98／74**；字級 **18.975／16.675／13.8px**；
  7 組視窗 `overflowX=0`（`textW>boxW` 係 `scaleX(1.15)` 既有外擴，由左右 padding 吸收，非行動端問題）。
- **#4 `/bean_menu/` REAL 模組驗收**：4 個 `.c-sec-real`、圖片 **4/4 載入**（1920×1920／1280×1280）。
  桌機 1440／1199／1024：圖寬 461／552／472 偏左、文字卡 520／433／370 貼右（右內距 16）、奇偶交替、`overflowX=0`。
  手機 680／600／430／390／320：文字卡與圖片底部**重疊 23%**（197／174／125／114／94px，比例恆定）、`overflowX=0`；
  超出視窗的 `.js-img-poster`／`IMG` 是 ken-burns `scale(1.1)` 被 `overflow:hidden` 裁掉，非版面溢出。
  hover／tap 展開（`is-pointer-enter`）：白色詳情面板 opacity **0→1**（延遲 1.5s 量測＝1、`rgb(255,255,255)`）、
  `.c-real-detail-i` `clientHeight==scrollHeight`（文字不裁切）、面板底與卡片底對齊（−1px）、向上長出 49／72／93／68px（1440／1024／768／390）、
  全程 `overflowX=0`、console **0 筆**、Network 無 4xx。
- **#5 yama `tax-nav` 平板層（744–1199.98px）**：球徑 **148.8–150**（`min(20vw,150px)`）、右距 **28**、底距 **44**、
  `deco` 67.7%（101–102）、`ring` 138% 自動等比、兩行 `<p>` 完整落在球內（`pInside:true`，上／下殘留 56–75／51–71）；
  744／750／768／900／1024／1199 數值一致。手機層（≤743.98）球 **183(743)／148(600)／96(390)**、右距 20、底距 44、`pInside:true`。
  `.header-bot`（購物車 `[ n ]`）在 1440／1024／744／390 皆 `display:none`（2026-09-21 起由全站浮動購物車取代）⇒
  CSS 內平板／手機層的 `display:block` 屬被覆蓋的歷史碼，無副作用。
  ⚠ **已知交界**：743→744 球徑 **183→149**（−34px）。成因是手機層 `min(24.615vw,189px)`（09-16「手機整體 ×0.8」定案、上限 189）
  與平板層 `min(20vw,150px)` 兩條不同公式；兩側實測皆置中、不裁切、無溢位，要連續化得改 09-16 定案值 ⇒ 本次不動，僅記錄。
- 驗證環境：本機 `runserver 8082 --noreload` ＋ Chromium headless（CDP `Emulation.setDeviceMetricsOverride`，dpr1）；
  探針 `_shot/probe3.js`／`_shot/probe4.js`（本機未追蹤，不入庫）、截圖 `_shot/probe3_expand_*.png`、`_shot/t4_real_expand_*`、`_shot/t5_yama_*`。
