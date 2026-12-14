# 2026-12-10：bc-reviews 跑馬燈改為 overlay（已結案，封存）
> 由 task_progress.md 於 2026-12-14 封存（`bc-reviews.css?v=20261211a`）。

需求：「overlay 顯示在 feed__video 上層、距底部 30px」（第二輪「再上移 30px」）。

- `index.html`：`.bc-reviews-section` 整段搬進 `.feed--video` 尾端、加 `--overlay`；原位置只留
  三組 `.ftco-section-blank-small`（影片區上移約一個帶高）。
- `bc-reviews.css`：`--overlay`＝`absolute; bottom:60px; z-index:3; pointer-events:none`
  ＋其 `.bc-reviews` padding 歸零；版號 `20261210a`。
- 2026-12-11（「上下加白色水平線條＋增加間距」）：上下 `1px rgba(255,255,255,.9)` 滿版細線＋
  `--rv-gap`（18／14 ×`--rv-scale 1.15` ⇒ 實測 24／19px），只套 `--overlay`（about 不動）；
  bottom 改對齊「框下緣」⇒ 膠囊再上移約 21px；版號 `20261211a`。
