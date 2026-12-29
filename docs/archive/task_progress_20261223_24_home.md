# 2026-12-23／12-24 首頁批次（自 task_progress.md 封存）

> 2026-12-29 封存（為了讓 task_progress.md 塞進 12-29 全頁 MENU 改版紀錄）。
> 以下為原文，未改寫。

**首頁跑馬燈改純 CSS `.bc-roll`（12-24）**：`.scroller-box`＋`main.js` 複製 → 2 個 `span`＋
`@keyframes bcRoll`（-50%／21s／linear），盒座標／字級不變；細節 `docs/stage-roll.md`。

**首頁 3 張 `.bc-sticker` 不打光（12-23，`2b29dadc`＋續修）**：拿掉 `bindLight()`＋
`.bc-sticker{pointer-events:none}`，移除兩個 `feSpecularLighting` 與 `.bc-sticker__lighting`／`--flip`
（`filter:none`）⇒ 原圖＋落影＋紙背灰；版號 `bc-sticker.css?v=20261223b`；`docs/home-sticker.md`。

**`.bc-lineup-page__title-text` 再放大（12-23）**：字級 32 → **40** spacing（≥64rem 64 → **80**），×1.25
（@390 39px、@1440 68px）；卡片／clip／--bg-cup-*／label 未動。實測 1 行、無 overflow、與 clip
距 62px（pc）／11px（手機）；版號 `bc-lineup.css?v=20261223a`。未 push。

**`.feed--video` 自首頁搬到 about（12-23）**：落點＝about `.bc-reviews-section` 正下方；index 刪整段
（含 reviews overlay）＋留白；about 補 `landing.css?v=20260916b`＋`bc-feed-video.js`。
（`verify_reviews_scale.py` 114 PASS）

**首頁全頁雜訊層 `.bc-nbg`＋還原 `.bc-sf` 頁尾（12-23）**：刪掉 `.bc-nf`，改 fixed 全視窗
覆蓋層 `.bc-nbg`（`partials/bc_noise_bg.html`＋`css/js/bc-noise-bg.*`，`?v=20261223e`）：
z-index **-1**、`pointer-events:none`、`contain:strict`；閃爍階梯 2s／3.6s、opacity
**.16/.09**（≤767 .19）；首頁 `.bc-sf` 三檔＋inline `.bc-sf__main{display:none}` 還原。
細節 `docs/noise-bg.md`；`docs/verify/cdp_verify_noise_bg.py` 14/14 PASS。未 push。
（後續：12-29 起 `.bc-nbg` 多了選單內第二顆 `.bc-nbg--menu`，CSS/JS 改由 `base.html` 全站載入
→ `docs/fullmenu-jxl.md`。）
