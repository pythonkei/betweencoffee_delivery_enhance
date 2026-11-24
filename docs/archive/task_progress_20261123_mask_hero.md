# task_progress 封存 — about 頁「窗口拼貼」主視覺 `.bc-mh`（2026-11-23）

> 從 `task_progress.md` 移出（僅保留 3 行摘要）。只在追查舊細節時 grep 本檔。

**about 頁「窗口拼貼」主視覺 `.bc-mh`（移植 seiwaceramics `.index__hero`）— ✅ 2026-11-23 完成（待部署）**

- 位置：`/about/` 的 `aside.bc-search` **正下方**、`bc-home-service` 之前（`about.html:414` include）。
  新檔 4 支：`partials/bc_mask_hero.html`（markup）、`static/css/bc-mask-hero.css`、
  `static/js/bc-mask-hero.js`、`static/images/mask-hero/bmh-mask-{1,2,3}.svg`（自製，1440×1620 網格、
  `preserveAspectRatio="none"`＋`mask-size:100% 100%`，與視窗尺寸無關）。素材沿用 `who_01.jpg`（外帶窗口）／
  `who_02.jpg`（產地採收），每張 slide 的底圖＋3 層遮罩都用同一張（同原站）。
- 做法：原站 GSAP ScrollTrigger pin → 本站 **純 CSS `position:sticky`**（`.bc-mh__meta` 1 屏）；
  進度由 rAF 讀一次 `getBoundingClientRect()` → `p = clamp01(-rect.top / (height - innerHeight))`
  → 只寫 `--bmh-p`（0.0005 死區），位移量在 CSS `calc()` 算（base −2%、layer-1 −10%、layer-2 −7.5%、
  layer-3 −5%；圖盒 140% 高、上下各 20% 餘裕 ⇒ 最大 227px 不會露邊）。**不加 GSAP／Alpine／three.js**。
- 換圖：7000ms 切 `data-position`（0↔1、進場 2.5s 由下往上）；離開視窗／分頁隱藏暫停並記住剩餘時間
  （最少 800ms）；`prefers-reduced-motion` 不自動換圖、不做視差。`data-position="0"` 寫在 markup ⇒ JS 失效仍是靜態首圖。
- 版號：`bc-mask-hero.css?v=20261123b`／`.js?v=20261123b`（about.html:110／1693）。
- 實測（1440×900）：hero 高 1620、`geo` sticky top 0、p=0.5 時 base −45.4／layer-1 −226.8px；
  p=1 無露邊；遮罩 3 支皆 200；換圖間隔 7.0s（6.0s→13.0s）；390×844 hero＝844（100svh）、`overflowX 0`、
  mark 隱藏、p 恆 0（手機只換圖不做視差）；reduced-motion 8.6s 內 0 次換圖、文字直接可見；console 0 error。
- 已知取捨：`.bc-mh__mark`（右上直書）在 ≥768px 往左讓開站方浮動 Order／購物袋（`--bmh-pad + 4.5rem`）。
