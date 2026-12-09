# 手機／平板 Rive 濾鏡「邊緣崩邊」（2026-12-09）

> 2026-12-09 由 `task_progress.md` 封存（該檔只留現況與未完成項）。

**手機／平板「邊緣崩邊」：濾鏡 px 半徑隨杯身等比縮小（2026-12-09，本次上線）**

- 症狀（使用者）：首頁 `#bc-deco-who` 雙杯（cheio／pingado）在手機／平板邊緣「崩邊」，
  桌機正常（環境＝桌機 Chrome 拉窄視窗／DevTools 裝置模式）。
- 量測（DPR1、Playwright 原生 context）：390 時 canvas 顯示寬 151、液體只有 **58×81 CSS px**；
  1280 時 canvas 323、液體 ~126px。CSS `filter:url(#…)` 的 px 值（`feMorphology radius`
  3／1.5、`feGaussianBlur stdDeviation` 1.1／3／0.4）固定不隨尺寸縮放 ⇒
  小杯身時方形結構元素的對角落差（r3 ≈4.2px）佔杯寬 7%、桌機只佔 3.3% ⇒ 小尺寸才看得出來。
- 修法：`static/js/bc-deco-rive.js` 新增 `cacheFilter()`＋`syncFilterScale()`；`resize()` 內先算
  `scale = canvas 顯示寬 / FILTER_REF_WIDTH(322.5)`，**上限 1、下限 0.4（只縮不放）**，
  把所有 `feMorphology radius`／`feGaussianBlur stdDeviation` 乘上該倍率。
  原始值快取在 DOM 節點（`__bcFilterBase`）而非實例上 —— 同一份濾鏡被兩個 `[data-bc-deco]`
  共用時才不會二次縮放。版號 `bc-deco-rive.js?v=20261209b`（index.html、about.html 都升）。
- 實測（DPR1，無 console／page error）：
  390 → `1.4/1.4/0.51/0.19`（milks：`0.7/1.4/1.4/1.4/0.51/0.19`）、
  820 → `1.92/1.92/0.7/0.26`、1280／1440 → **維持 `3/3/1.1/0.4` 不動**；
  390→820→1280→1440→390→820 來回 resize 不累乘；`/about/` 品牌舞台同步生效。
- A/B（同格 390、4× 放大）：原始半徑＝邊緣 2–3px 寬漸層＋背景 `noise_animation` 顆粒透上來
  （看起來「髒／崩」）；縮半徑後邊界乾淨。液體 bbox 58×81 vs 58×80（±1px，肉眼不可辨）。
- 量測踩雷（別再重犯）：CDP `Emulation.setDeviceMetricsOverride` 與 Playwright viewport 打架 ⇒
  截圖變空白、尺寸退回 CSS px（profile 全是 255）。要 device pixel 就用
  `browser.newContext({ viewport, deviceScaleFactor })` ＋ `screenshot({ scale: 'device' })`。
- 另外：headless 下 Rive 偶發 `Problem loading file; may be corrupt!`（`data-bc-deco-ready` 不會出現、
  顯示 fallback PNG）⇒ 驗證腳本要「重載最多 3 次直到 ready」，否則會誤量到 fallback。
- 追加（使用者：「目前需要移除 _deco_pingado_static.png」）：該檔 2026-12-08（`084daf99`）已從
  partial／版控／磁碟刪除；live 首頁與 `/about/` HTML 實測 0 次引用，載入時只請求
  `_deco_cheio_static.png`（reduced-motion 亦然）。唯一還會「產生」它的是
  `scripts/bake_deco_flat_png.py` ⇒ 已改為**預設只烘 cheio**，要 pingado 得明確加 `--with-pingado`。
