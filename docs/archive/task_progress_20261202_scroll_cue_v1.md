# 首頁第一屏「SCROLL」提示 — 建置與首輪實測（2026-12-02）

> 自 `task_progress.md` 移出（2026-12-02 第二輪修正後體積超標）。
> 第二輪（位置改 ≥1200 右下、文字改 SCROLL、hover 特異度）仍留在 `task_progress.md`。

**首頁第一屏「Scroll Down」提示（移植 aflac-recruit `.p-top-mv__scrollDown-link.c-hover`）— ✅ 2026-12-02 完成（本機驗證通過；待 commit／部署；無 migration）**

- 使用者指示：「使用 https://watchhouse.com/ 內 https://www.aflac-recruit.jp/newgraduate/ 的
  .p-top-mv__scrollDown-link c-hover 相同 UI 設計效果和響應式設計，針對使用者提示，整合到現有 index.html 中」。
- 新檔：`static/css/bc-scroll-cue.css`（**純 CSS，無 js 檔**）＋ `partials/bc_scroll_cue.html`；
  `index.html`＝在 `<section class="hero bc-brand-stage-hero">` 內 include（hand-badge 之後）、
  extra_css 加 `<link … ?v=20261202a>`（bc-photoarea.css 之後）、推薦雙卡補 `id="bc-lineup"` 當連結目標。
- 效果：文字「Scroll Down」＋圓形箭頭（同列）＋貼底 3px 白線，線上一條品牌金區段 2s 無限滑過；
  hover（僅 `hover:hover`＋`pointer:fine`）文字／箭頭／圓框**立刻**轉淡（`transition: color 0s`）、
  移出以 .5s `cubic-bezier(.26,.06,0,1)` 淡回、箭頭播一次 0.2s（往下掉出→由上回來）；
  進場 0.6s 自下方 1rem 淡入、底線 1.6s 後淡入；`prefers-reduced-motion: reduce` 全停（提示仍顯示）。
- 與原站不同處：① 落點改「**左下角**」——首頁右下角被 `.tax-nav` 公告球佔用（桌面與行動端都有）；
  ② 貼「第一屏下緣」`top: min(100svh, 100%)`（hero 實測 1202@1440×900、1595@990×800 皆高於視窗，
  用 `bottom:0` 會落到首屏之外）；③ 強調色段由原站藍 `#0085c7` 改品牌金 `var(--bc-gold)`；
  ④ 不新增 JS（原站靠 `.is-loadingEnd` 切 class＋CSS transition，這邊改用 animation-delay）。
- 實測（Chrome 151 CDP，cache disabled）：cue 底＝第一屏底（1440 845.2–900、990 745–800、768 969–1024；
  390×844 因 hero 只有 730px ⇒ 貼 hero 下緣 684.9–730.3）、左內縮 72／49.5／38.4／20px、
  `barOpacity 1`（底線有出現）、hover `rgba(255,255,255,.5)`＋`animationName bc-sc-arrow`、移出回 `rgb(255,255,255)`、
  與 `.tax-nav`／`.bc-floating-cart`／`.bc-attract-buy` 重疊面積 0、`overflowX 0`、console 0 error、
  點擊後 `scrollY 1202`＋`#bc-lineup` 貼視窗頂；`/about/` 不加載本模組。
- ⚠ 地雷：Django 的 `{# … #}` **不支援跨行**（會被當純文字原樣輸出）→ 多行註解一律用
  `{% comment %}…{% endcomment %}`。本次若留多行 `{# #}`，partial 內的 `<section …>` 會被瀏覽器當成真標籤，
  後面所有 section 都會被吃進 hero（實測 hero 高度 1202 → 5706、整頁版面錯亂）。
