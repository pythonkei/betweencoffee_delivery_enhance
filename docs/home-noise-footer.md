# 首頁頁尾 `.bc-nf`（雜訊動態頁尾）

> 2026-12-23 建立。使用者指示：「使用 https://soles-gaufrette.com/ 內雜訊 noise 背景動態
> 效果，加入到 index.html 內，換成新的頁尾」。原站當時連不上（DNS 有解析、origin 連
> Cloudflare 也回 521/522）⇒ 依使用者當場選定的做法自製：
> **SVG feTurbulence 動態雜訊疊層（純 SVG/CSS、最省效能）**。

## 檔案

| 檔案 | 內容 |
|---|---|
| `templates/betweencoffee_delivery/partials/bc_noise_footer.html` | `<footer class="bc-nf">` ＋ 2 張 feTurbulence 濾鏡 `<defs>` ＋ 2 層雜訊 ＋ 內容 |
| `static/css/bc-noise-footer.css` | 版面、顆粒濾鏡引用、階梯位移 keyframes（版號 `?v=20261223a`） |
| `static/js/bc-noise-footer.js` | IntersectionObserver（`.is-live`）＋ `[data-bc-nf-top]` 回頂端 |
| `docs/verify/cdp_verify_noise_footer.py` | 19 項驗證（1440 / 390 / about 回歸） |

掛載：`index.html` 的 `{% block bcc_footer %}`（`{% include %}`）；CSS／JS 分別在
`extra_css` 末段、`extra_scripts` 末段。

## 結構

```
footer.bc-nf[data-bc-nf]          100svh、#0e0e0e 底
  svg.bc-nf__defs                 0×0 隱藏；#bc-nf-grain-fine／#bc-nf-grain-coarse
  div.bc-nf__grain--fine          細顆粒層（0.75s 階梯位移）
  div.bc-nf__grain--coarse        粗顆粒層（1.25s，≤767 不畫）
  div.bc-nf__inner                grid：標語 ／ 大字標 ／ 底列
    p.bc-nf__tagline              品牌敘述（同 .bc-sf 那段文案）
    p.bc-nf__mark                 BETWEEN COFFEE（Mogra、opacity .08）
    div.bc-nf__bottom             __copy 版權｜__nav 4 連結｜__actions（WhatsApp／Facebook＋回頂端）
```

## 做法（為什麼最省）

1. **顆粒**＝SVG filter 的 `feTurbulence type="fractalNoise"`；`feColorMatrix` 的 alpha 列
   `4.2 0 0 0 -2.4`（粗顆粒 `3.4 … -2.1`）⇒ 只有最亮那一小撮像素透出，深底上是稀疏白點。
2. **兩層分工**：`.bc-nf__grain`（絕對定位 `inset:-14%`）只被 `transform` 位移；
   真正掛 `filter: url(#…)` 的是它的 `::before` ⇒ 濾鏡點陣圖算一次就被快取，
   動畫由合成器搬圖層，**不逐格重算 feTurbulence**。
3. **流動**＝`step-end` keyframes，每格 75~125ms（≈8~13fps）、位移 ≤5%（超尺寸 14% 保證
   四邊不漏空）。
4. **省電**：CSS 預設 `animation-play-state: paused`；JS 只在頁尾進視窗時加 `.is-live`、
   離窗／分頁隱藏就移除。`prefers-reduced-motion: reduce` 完全不動；≤767 不畫粗顆粒層。
5. **沒有 JS** ⇒ 靜態雜訊（版面完整）；沒有 SVG filter ⇒ 純黑底，文字按鈕照常。

## 版面數值（實測 2026-12-23，CDP 9222）

| 項目 | ≤767 | 768–991 | ≥992 |
|---|---|---|---|
| `--bc-nf-pad`（四角留白） | 1rem | 1.875rem | 1.875rem |
| `--bc-nf-txt-left`（標語／版權左緣） | 16px | 16px | 68px |
| `--bc-nf-top-gap`（讓開左上品牌字） | 3.5rem | 4rem | 5.75rem |
| 左上品牌字底緣（實際量到） | 55px | 74px | 100px |
| 標語 top（實測） | 65.5px | — | 122px |
| 社群鈕邊長／回頂端高 | 37px | — | 44px |

- `.bc-nf` 高 ＝ 100svh（1440×900 → 900；390×844 → 844），`scrollWidth == innerWidth`（無溢出）。
- 顆粒層 rect 恆大於視窗（1440：`[-183,-94,1641,1058]`）⇒ 位移不會露邊。

## 地雷

- **上緣一定會撞到 `.bc-navbar-brand-fixed`**：品牌字是 `position: fixed`、桌機底緣 100px，
  `.bc-sf` 的 `calc(pad + 3.2rem)`（=81px）在 1440 會重疊 19px ⇒ 本模組用
  `--bc-nf-top-gap` 分三段取值（見上表）。改品牌字大小時要一起重量。
- **filter 不要掛在會動的元素上**：一定要 `grain`（動 transform）／`::before`（掛 filter）分開，
  否則每格重算濾鏡，全螢幕 feTurbulence 會很貴。
- **`.bc-sf` 沒刪**：about.html 中段仍在用；首頁只是把 link／script／include 註解休眠。
  要回頭用＝取消註解兩行＋把 include 換回 `bc_shop_footer.html`（並補回
  inline `.bc-sf__main{display:none}`）。
- **Instagram 鈕**：依 12-22 指示，社群列只放 WhatsApp／Facebook（partial 內有註解說明）。
- 版號：WhiteNoise 快取 1 年 ⇒ 動這三檔任一都要同步升 `?v=`（現 `20261223a`）。

## 驗證

```bash
python3 docs/verify/cdp_verify_noise_footer.py
# 2026-12-23：19 passed, 0 failed（截圖 ~/bc_verify_logs/noise_footer_{1440,390}.png）
```
