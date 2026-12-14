# task_progress 封存：首頁 #who 隱藏／.bc-mh 搬移／字帶 .bc-lineup-band（12-14 封存）

> 自 `task_progress.md`「最近任務」移出，內容原樣保留（皆已上線）。

**首頁隱藏 `.bc-lineup` 下方的 `.bc-who-section`（`#who`，2026-12-14；已上線 `31a68d63`）**

需求：「隱藏 bc-lineup 下方 .bc-who-section」。

- 位置：`aside.bc-lineup` 的 `nextElementSibling` ＝ `section.section.who.bc-who-section#who`；再下一段
  `#bc-deco-who` **同名同 class**，不動、仍顯示。
- 做法：`#who` 加 `hidden`（markup／兩個 include 全保留，移除即恢復）；`bc-who.css` 補
  `.bc-who-section[hidden]{display:none}`（作者樣式會壓過 UA `[hidden]`）；`bc-who.js` 的
  `initWhoScrub()` 以 `getClientRects()` 略過被隱藏的實例（免幾何全 0 空轉）。
- 版號 `bc-who.css`／`bc-who.js` `?v=20261214a`。驗證：1440 `#who` h 0、`#bc-deco-who` 仍 flex
  h 1212、`.bc-lineup` 幾何未變、`.bc-mh` 貼底 gap 0、docH 8191→6860；390 `#who` 0、`#bc-deco-who` 870、docH 4199。

**首頁頁尾「窗口拼貼」`.bc-mh`（2026-12-12，自 about.html 搬移）**

需求：「將 about.html `.bc-mh is-armed is-in` section 移至 index.html 改成頁尾 footer」。

- about.html 三處移除（extra_css `<link>`、內容區 `{% include %}`、extra_scripts `<script>`）；
  index.html 三處新增（extra_css 末段、extra_scripts 末段、`bcc_footer` 區塊內
  `<footer class="bc-mh-footer">` ＋ include `bc_mh_footer=True`）；partial 吃 flag ⇒ 按鈕
  「Scroll ↓」→「Top ↑」、section 帶 `data-bmh-target="top"`（`window.scrollTo({top:0})`）。
  順帶：index 頁尾重新有 `<footer>` ⇒ `bc-yama-header.js` 的 footer 交會觀察恢復。
- 驗證：1440 `.bc-mh` top 6570.8＝`.bc-page-content` 底（無空隙）、`is-armed is-in`、
  p 0.5 時 sticky meta top 0／layer1 −113px；390 高 844、p 恆 0；`/about/` 已無 `.bc-mh`、
  `.bc-search` 直接接 `.bc-home-service`。

**首頁字帶 `.bc-lineup-band`（LINE UP 空心字＋膠囊照片跑馬燈，2026-12-11；細節 `docs/home-lineup-band.md`）**
- 字型 `Akzidenz Grotesk Pro` 500＋`color:transparent`＋`-webkit-text-stroke:max(1px,.012em)`（包 `@supports`）、
  `letter-spacing:-.05em`、光學置中 `--bc-word-lift`；新檔 `partials/bc_lineup_band.html`（10 item＝5 圖×2 輪）、
  腳本 `bc-lineup.js` 的 `setupBand()`；`slide -500%` 25s＋front/back 滾字 5s，進視口才 `.is-running`。
- 尺寸吃 `--spacing`：字 100／55、裁切盒 120／66、膠囊 110×80／70×50；`lineup_05.jpg`→`.webp`（84→29KB）。
