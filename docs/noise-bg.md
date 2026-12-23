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
| `static/css/bc-noise-bg.css` | 版面、濾鏡引用、階梯位移 keyframes（`?v=20261223c`） |
| `static/js/bc-noise-bg.js` | 閒置後加 `.is-live`、`visibilitychange` 暫停 |
| `docs/verify/cdp_verify_noise_bg.py` | 驗證腳本（1440／390／about 回歸） |

掛載：`index.html` 的 `{% block bcc_footer %}`（`.bc-sf` 之前）；CSS 在 `extra_css` 末段、
JS 在 `extra_scripts` 末段（皆 `?v=20261223c`）。

## 結構

```
div.bc-nbg[data-bc-nbg]          position:fixed; inset:0; z-index:-1; pointer-events:none
  svg.bc-nbg__defs               0×0；#bc-nbg-grain-fine／#bc-nbg-grain-soft
  div.bc-nbg__grain--fine        細顆粒（1.2s 階梯位移）
  div.bc-nbg__grain--soft        柔焦層（2.2s；≤767 不畫）
```

## 濾鏡參數（12-23 第二版＝顆粒調小）

| 層 | baseFrequency | numOctaves | seed | feColorMatrix alpha 列 | opacity |
|---|---|---|---|---|---|
| fine（第一版 `.9`／2） | **1.2** | 2 | 3 | `4.4 0 0 0 -2.45` | .12（≤767 .145） |
| soft（第一版 `.55`／3） | **0.85** | 2 | 17 | `3.6 0 0 0 -2.05` | .075 |

- 其餘三列固定 `0 0 0 0 1`（RGB 全白）⇒ 只有 R 大於門檻的像素透出＝深底上的稀疏白點。
- `baseFrequency` 越高＝顆粒越小；`numOctaves` 少＝少結塊（第一版 3 octaves 會看到塊狀）。
- 12-23 實測（1440×900、黑底 #0e0e0e 只留雜訊層）：亮度 mean 16.7／std 3.7／亮點比 15%
  （第一版頁尾 .9/.55＋.22/.15 ⇒ mean 18.6／std 6.6／27%，顆粒較粗）。全頁覆蓋所以比第一版淡。

## 做法（為什麼最省）

1. 掛 `filter:url(#bc-nbg-grain-*)` 的是 `.bc-nbg__grain::before`，`.bc-nbg__grain` 自己只被
   `transform` 位移 ⇒ 濾鏡點陣圖算一次就快取，動畫由合成器搬圖層，**不逐格重算 feTurbulence**。
2. `step-end` keyframes，每格 120ms（細）／314ms（柔）、位移 ≤4%；`inset:-12%` 超尺寸保證四邊不漏。
   （12-23 依指示「雜訊閃爍動態調慢一點」：細 0.6s→1.2s、柔 1.1s→2.2s。）
3. 預設 `animation-play-state:paused`；JS 用 `requestIdleCallback`（不吃就 300ms 計時器）
   才加 `.is-live`；`visibilitychange` 隱藏時移除。`prefers-reduced-motion:reduce` ⇒ 不動。
4. 無 JS ⇒ 靜態雜訊；無 SVG filter ⇒ 只有頁面本身，版面不受影響。

## 層級（z-index -1；12-23 依指示「影響閱讀」調整）

- 原 9980 是蓋在內容之上 ⇒ 閃動時文字／照片／卡片全被顆粒掃過。改成 **-1**：
  在 body 的背景圖（`bg_4.jpg`，畫在最底）之上、**所有頁面內容之下**
  （navbar(100)、`.bc-top-blur`(90)、`.bc-page-content`、`.bc-navbar-brand-fixed`(9990)、
  `.bc-cart-overlay`(9998)、`.bc-cart-drawer`(9999)、toast(10000)、`#bc-fullmenu`(99995)、
  `#bc-floating-cart`(100000)、`footer.bc-sf`(z1)）⇒ 抽屜／選單／toast 天然在更上層。
- 首頁多數區塊（hero／lineup／deco-who…）背景是透明的 ⇒ 顆粒照樣透出：
  12-23 實測與「關掉雜訊層」比對，**24% 像素有變化**（原本蓋在內容上 27~37%）；
  文字、照片、白底卡片完全不吃顆粒。
- `.bc-nbg` 用 `contain: strict` 把版面／繪製限縮在自己這層。

## 還原 `.bc-sf` 頁尾（同步做了）

`index.html`：`bc-shop-footer.css`／`bc-shop-footer.js`／`bc_shop_footer.html` 三處恢復載入，
inline `.bc-sf__main{display:none}` 補回；`.bc-sf` 再次回到首頁頁尾＋ about 中段兩處。

## 調整速查

- 顆粒濃淡：`bc-noise-bg.css` 的 `opacity`（fine `.12`／soft `.075`）。
- 閃爍速度：`bc-noise-bg.css` 的 `animation: bc-nbg-flow-* 1.2s／2.2s`（秒數越大越慢）。
- 顆粒大小：`bc_noise_bg.html` 的 `baseFrequency`（越大越小）。
- 亮度門檻（白點疏密）：`feColorMatrix` 的 alpha 列（`4.4x − 2.45`；門檻 ≈ 2.45/4.4 ≈ .557）。
- 改了任一檔 → 同步升 `?v=`（WhiteNoise 快取 1 年）。

## 驗證

```bash
python3 docs/verify/cdp_verify_noise_bg.py
```
