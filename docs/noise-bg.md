# 首頁全頁雜訊層 `.bc-nbg`

> 2026-12-23 第二版。使用者指示：「雜訊 noise 背景動態效果**不是只加在頁尾，而是整個頁面
> 都要調整**，雜訊調小顆粒」＋「**還原 .bc-sf 頁尾**」。
> 第一版（`.bc-nf` 頁尾模組：`bc-noise-footer.css/js`／`bc_noise_footer.html`／
> `docs/home-noise-footer.md`）已刪除。原站 soles-gaufrette.com 當時連不上（origin 521/522），
> 做法＝SVG `feTurbulence` 動態雜訊疊層（純 SVG/CSS，最省效能）。

## 檔案

| 檔案 | 內容 |
|---|---|
| `templates/betweencoffee_delivery/partials/bc_noise_bg.html` | `<div class="bc-nbg">` ＋2 張濾鏡 `<defs>` ＋2 層雜訊 |
| `static/css/bc-noise-bg.css` | 版面、濾鏡引用、階梯位移 keyframes（`?v=20261229a`） |
| `static/js/bc-noise-bg.js` | 閒置後加 `.is-live`、`visibilitychange` 暫停（`?v=20261229a`） |
| `docs/verify/cdp_verify_noise_bg.py` | 驗證腳本（1440／390／about 回歸） |

掛載：`index.html` 的 `{% block bcc_footer %}`（`.bc-sf` 之前）＝「頁面那顆」；
**2026-12-29 起**另有第二顆在 `partials/bc_menu.html`（選單內，見下方專節）。
CSS／JS 自 2026-12-29 改由 `base.html` 全站載入（原本只在 index.html `extra_css`／`extra_scripts`）。

## 結構

```
div.bc-nbg[data-bc-nbg]          position:fixed; inset:0; z-index:-1; pointer-events:none
  svg.bc-nbg__defs               0×0；#bc-nbg-grain-fine／#bc-nbg-grain-soft
  div.bc-nbg__grain--fine        細顆粒（2s 階梯位移）
  div.bc-nbg__grain--soft        柔焦層（3.6s；≤767 不畫）
```

## 濾鏡參數（12-23 第四版＝更細更柔，但「點」拉回可見）

| 層 | baseFrequency | numOctaves | seed | alpha 列 | feGaussianBlur | opacity |
|---|---|---|---|---|---|---|
| fine（二版 1.2／2） | **1.8** | **1** | 3 | `3.5 0 0 0 -1.9` | .45 | .16（≤767 .19） |
| soft（二版 .85／2） | **1.2** | **1** | 17 | `3.0 0 0 0 -1.55` | .65 | .09 |

- 其餘三列固定 `0 0 0 0 1`（RGB 全白）⇒ 只有 R 大於門檻的像素透出＝深底上的稀疏白點。
- `baseFrequency` 越高＝顆粒越小；`numOctaves` 1 ⇒ **完全沒有塊狀**（2 仍看得到小團）。
- alpha 斜率＝白點對比：4.4→3.3→**3.5**（細）／3.6→2.8→**3.0**（柔）⇒ 門檻約 .54／.52，
  點比第二版暗一階、但比第三版亮（第三版糊過頭，使用者回報「幾乎看不見」）。
- `feGaussianBlur` 接在 feColorMatrix 之後（0.45／0.65px）⇒ 把 1px 硬點糊成柔邊。
- 12-23 黑底 #0e0e0e 200×200 量測（同一張圖比對候選）：
  | | 亮度 mean | std | p99 | 最亮 | 亮點比(>40) |
  |---|---|---|---|---|---|
  | 第二版（1.2／4.4／2 oct） | 18.4 | 6.9 | 43 | 59 | 1.63% |
  | 第三版（1.8／3.3／1 oct／blur .5） | 17.6 | 5.0 | 34 | 48 | 0.08% |
  | **第四版本版**（1.8／3.5／1 oct／blur .45、op .16） | 19.4 | 7.4 | 44 | 62 | 2.1% |
  第三版＝硬亮點幾乎消失（「柔」）但同時變太淡；第四版把「點」拉回比第二版略高，細度不變。
- 反例（不要用）：blur .8／1.0 ⇒ std 掉到 1.3（幾乎看不見）；bf 2.0 + blur .5 ⇒ 亮度掉太多（mean 15.5）；
  斜率 4.0 + op .16（同時加）⇒ 亮點比 5.4%、最亮 70（比第二版還刺）；斜率 4.2／blur .5 + op .18 ⇒ 8.2%／最亮 77。

## 做法（為什麼最省）

1. 掛 `filter:url(#bc-nbg-grain-*)` 的是 `.bc-nbg__grain::before`，`.bc-nbg__grain` 自己只被
   `transform` 位移 ⇒ 濾鏡點陣圖算一次就快取，動畫由合成器搬圖層，**不逐格重算 feTurbulence**。
2. `step-end` keyframes，每格 200ms（細）／514ms（柔）、位移 ≤4%；`inset:-12%` 超尺寸保證四邊不漏。
   （12-23 依指示「雜訊閃爍動態調慢一點」細 0.6s→1.2s、柔 1.1s→2.2s；再依「再調慢一點」
   → 細 2s／柔 3.6s。）
3. 預設 `animation-play-state:paused`；JS 用 `requestIdleCallback`（不吃就 300ms 計時器）
   才加 `.is-live`；`visibilitychange` 隱藏時移除。`prefers-reduced-motion:reduce` ⇒ 不動。
4. 無 JS ⇒ 靜態雜訊；無 SVG filter ⇒ 只有頁面本身，版面不受影響。

## 層級（z-index -1；12-23 依指示「影響閱讀」調整）

- 原 9980 是蓋在內容之上 ⇒ 閃動時文字／照片／卡片全被顆粒掃過。改成 **-1**：
  在 body 的背景圖（`bg_4.jpg`，畫在最底）之上、**所有頁面內容之下**
  （navbar(100)、`.bc-top-blur`(90)、`.bc-page-content`、`.bc-navbar-brand-fixed`(9990)、
  `.bc-cart-overlay`(9998)、`.bc-cart-drawer`(9999)、toast(10000)、`#bc-menu`(99995)、
  `#bc-floating-cart`(100000)、`footer.bc-sf`(z1)）⇒ 抽屜／選單／toast 天然在更上層。
- 首頁多數區塊（hero／lineup／deco-who…）背景是透明的 ⇒ 顆粒照樣透出：
  12-23 實測與「關掉雜訊層」比對，**24% 像素有變化**（原本蓋在內容上 27~37%）；
  文字、照片、白底卡片完全不吃顆粒。
- `.bc-nbg` 用 `contain: strict` 把版面／繪製限縮在自己這層。

## 第二個實例：全頁選單內 `.bc-nbg--menu`（2026-12-29）

- 全頁 MENU `#bc-menu` 內也放一顆（`partials/bc_menu.html` include 同一支 partial）。
- 兩個 include 參數（**都不傳＝輸出與原本完全相同**，首頁零變化）：
  `nbg_suffix='-menu'`（filter id 後綴）／`nbg_class='bc-nbg--menu'`（額外 class）。
  不後綴會與首頁那顆撞 `#bc-nbg-grain-fine/soft` ⇒ 兩顆吃同一個 filter。
- `bc-noise-bg.js` 改 `querySelectorAll`（否則 DOM 較前面那顆會偷走 `.is-live`）；
  CSS／JS 皆改由 `base.html` 全站載入。
- 透明度只覆寫選單那顆（`bc-menu.css`）：細 `.16→.24`／柔 `.09→.14`；≤767 細 `.28`
  （柔層在手機本就 hidden）。首頁那顆維持 `.16`／`.09`。

## 還原 `.bc-sf` 頁尾（同步做了）

`index.html`：`bc-shop-footer.css`／`bc-shop-footer.js`／`bc_shop_footer.html` 三處恢復載入，
inline `.bc-sf__main{display:none}` 補回；`.bc-sf` 再次回到首頁頁尾＋ about 中段兩處。

## 調整速查

- 顆粒濃淡：`bc-noise-bg.css` 的 `opacity`（fine `.16`／soft `.09`；≤767 `.19`）—— **先動這個**，
  一次 .02 就有感；動 alpha 斜率會同時改變點的對比（容易過頭）。
- 閃爍速度：`bc-noise-bg.css` 的 `animation: bc-nbg-flow-* 2s／3.6s`（秒數越大越慢）。
- 顆粒大小：`bc_noise_bg.html` 的 `baseFrequency`（越大越小；>2.0 會因取樣過密而變暗）。
- 顆粒軟硬：`bc_noise_bg.html` 的 `<feGaussianBlur stdDeviation>`（.45／.65；>1.0 幾乎看不見）。
- 亮度門檻（白點疏密）：`feColorMatrix` 的 alpha 列（`3.5x − 1.9`；門檻 ≈ 1.9/3.5 ≈ .543）——
  斜率越大點越亮越刺，連同 opacity 一起加會過頭。
- 改了任一檔 → 同步升 `?v=`（WhiteNoise 快取 1 年）。

## 驗證

```bash
python3 docs/verify/cdp_verify_noise_bg.py
```
