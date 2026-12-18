# 首頁「可撕貼紙」`.bc-sticker`（`#bc-deco-who`，2026-12-14）— 封存 2026-12-17


需求：「使用 cravburgers.shop 內 `.sticker-container` 相同設計動畫效果」→「100% 一模一樣、也要用他們的圖」
→ 第三版再移植原站另兩張（burger.webp 文字左下角、burger-boy 文字下方）。
- **v2（`adacc6fe`）**：原站逐字移植（flap 幾何 `top:-100%+2*peel-y`＋`scaleY(-1)`、4 個濾鏡、
  scrub1＝`1−exp(−dt/450ms)`），唯一自加 `.bc-sticker__artboard` 座標系；舊版自創擦除式已丟棄。
- **v3（本次）**：`bc_sticker.html` 參數化（sticker_key／img／class／start／end）＋三張併存
  （濾鏡 id `-duo/-text/-boy`、CSS 取 `--bc-sticker-f-*`）；`?v=` → `20261214c`；
  細節／地雷都在 `docs/home-sticker.md`（`__defs` 要 `display:block`、打光監聽掛父層）。
- 複驗：本機 1440／390 三張皆出現、filter url 各自正確、打光座標各自更新、reduced-motion peel=0、
  `/about/` 0 sticker、0 console error；live `632e010d` 同步。

