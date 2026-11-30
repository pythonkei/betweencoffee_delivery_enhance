# `/bean_menu/` header 改用 `.bc-coffee-title` 巨型字模組（大字 `BEAN`）— 2026-11-28 完成

> 封存自 `task_progress.md`（2026-11-30 移至本檔，釋放現況檔篇幅）。

- 使用者指示：「/bean_menu/ header 區塊與 /coffee_menu/ 內的 `.bc-coffee-title` 相同設計一致，
  包含動畫效果和響應式；a 大文字 COFFEE → BEAN、其他文字無需更動；b svg 動畫內容使用 `title_bg_img_02.svg`」。
- 共用化（不新增樣式體系）：`partials/bc_coffee_title.html` 改成可帶參數 ——
  `ct_word`（預設 `COFFEE`）、`ct_bg`（預設 `images/title_bg_img_01.svg`），其餘標記／class／
  「{ Line up : } Featured」小標完全共用；bean 端 `{% include … with ct_word="BEAN" ct_bg="images/title_bg_img_02.svg" %}`。
- banner 層級版面（插畫 0.86em／aspect-ratio 540-700／上下 -0.1574em 負 margin／opacity 1／z-index 1／
  `≥992px` 高 620px／banner→商品列表留白歸零）從 `bean_menu.html` 的 inline **整段搬進**
  `static/css/bc-coffee-title.css` 新章節 **[J]**（選擇器前綴 `.subpage-banner-h500.bc-banner-bgonly`），
  兩頁吃同一份數字；coffee 端實測 1440×900 前後完全相同（word 883.5×358.4 @493.3/278.8、
  featured @230.5、svg 385.3×499.4 @63.2/208.3、grid y734 padTop 0、docH 5757）。
- bean banner 舊內容（`.svg-bg-2`、`.subheading`「Roasty / Perfectly」、h2「｛烘焙豆｝」、段落、
  hidden 首頁連結與 `.bc-marquee`）整段移除（大字會蓋住它們）；`#section-counter` 空殼保留（main.js waypoint）。
- 版號：`bc-coffee-title.css?v=20261122a → 20261128a`（coffee_menu、bean_menu 兩處）；JS 未改（`?v=20261118c`）。
- 實測：bean `1440×900` word 660.8×358.4（BEAN 4 字比 COFFEE 窄）、featured y230.5、svg 385.3×499.4、
  banner 620、gridPadTop 0、無水平捲軸；`768／390` banner 500／319.8（82vw）、fs 253.4／128.7、overflowX 0；
  捲動 400px ⇒ `__pin` `translate3d(0,400px,0)`、首字與插畫同步 `-333.32px`、字固定在 viewport y192.4（托住正常）。
  `manage.py check` 0 issue；console 0 error。
