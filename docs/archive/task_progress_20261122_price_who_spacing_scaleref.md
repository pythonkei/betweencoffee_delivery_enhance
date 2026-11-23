# task_progress 封存 — 2026-11-22（價格字級／who SVG 品牌金／卡間距＋小標／首屏單一比例尺）

> 2026-11-22 由 `task_progress.md` 移出（該檔只留現況）。原文如下。

**/coffee_menu/ 產品卡「價格」字級加大 — 2026-11-22 完成（本地驗證，待部署）**

- 使用者指示「咖啡產品列表價格文字加大」。原值（實測）：桌面 `.price`＝`--bc-fs-lg`（1440→20px、`span 1.1em`→22px；1024→18.2／768→16.9）；
  ≤767.98px 被上方「名稱/價格統一縮小」壓成 **12px**（span 13.2px）＝行動端幾乎讀不到。
- 新值：`bc-components.css` 新增 `.coffee-mix-grid … .price { font-size: calc(var(--bc-fs-lg) * 1.2) }`
  （1440→24／span 26.4、1024→21.9／24.1、768→20.3／22.4）＋`@media ≤767.98px` 15px（span 16.5px）。
  名稱仍 `--bc-fs-xl`（1440→26）⇒ 層級未翻轉（行動端價格 16.5 > 名稱 13，刻意讓價格好讀）。
- 只綁 `.coffee-mix-grid`（僅 `coffee_menu.html` 有這層外框，見該檔 120-124 行）⇒ **`/bean_menu/` 字級不變**（實測 20／18.2／16.9／12）。
  specificity：桌面 (0,6,0)、手機段 (0,7,0) 皆勝過原規則 ⇒ 不需 `!important`。版號 `base.html:49` `?v=20261122a`→**`20261122b`**。
- 實測（CDP 1440／1024／768／390）：8 張卡全數套用、無裁切（clipP/clipSpan false）、`scrollWidth−clientWidth` 0、
  console 僅既有的 `main.js` unload 警告；截圖 `_shot/price_card_after_{1440,390}.png`。`manage.py check` 0 issue。

**首頁 `.who-content-text` 內 3 支手繪 SVG 由萊姆綠 `#BFFF00` 改品牌金 — 2026-11-22 完成（本地驗證，待部署）**

- 使用者指示「修改 index.html `.who-content-text` 內的全部綠色 svg 動畫效果顏色改為主題色」。
- 對象（原站 sukima 的萊姆綠手繪線，`g opacity=.75`）：`.who-circle-svg--cjk`「執著」圓圈、
  `.wwa-members-svg`「有溫度」筆刷緞帶、`.who-arrow-svg`「腦力」箭頭 ⇒ 共 3 處 `fill="#bfff00"／"#BFFF00"`。
- 做法：inline `<path>` 的 fill 改 **`fill="currentColor"`**（presentation attribute 吃不到 `var()`），
  顏色統一由 `bc-who.css` 檔尾新增規則 `.bc-who-section .who-content-text :is(3 支 svg)` → **`color: var(--bc-gold)`**
  ⇒ 日後換色只動 `--bc-gold`。mask／clipPath 內的 black／white 與 `g opacity .75` 全部不動。
- 版號：`bc-who.css` `?v=20261116c` → **`20261122a`**（`index.html:1054`）。
- 實測（CDP 1440／390）：3 支 SVG computed `color`／`path fill` 皆 `rgb(196,155,99)`、members opacity .75 保留、
  `scrollWidth−clientWidth` 0、console 0 error；截圖 `_shot/who_gold_{1440,390}.png`。`manage.py check` 0 issue。
- 未動：`.capabilities`（同頁另一組 `#bfff00` 閃電畫線，使用者只指定 who 區）、`wwa-01.svg`（本來就是白色線稿）。

**/coffee_menu/ ① 產品卡「名稱↔亮點↔價格」間距 ② 小標改「{ Line up : } Featured」— 2026-11-22 完成（本地驗證，待部署）**

- ①（使用者指示「咖啡產品列表，咖啡名稱與 highlight text 縮小間距，然後 highlight text
  與價格增加間距」）：原 `h5` `margin-bottom` 8px ＋ `.bc-menu-highlight` `margin:.1rem auto 0`
  ⇒ 名稱↔亮點 8px、亮點↔價格 **0**（只靠亮點 `line-height:1.6` 撐開 ⇒ 視覺「上寬下窄」）。
  改 `bc-components.css`：`.bean-mix-group .menu-wrap .text h5{margin-bottom:.1rem}` ＋
  `.bc-menu-highlight{margin:0 auto .75rem}` ⇒ 桌機 8→2px、0→12px（rem 隨根字級縮；
  390 為 1.5→11px）。共用元件 ⇒ `/bean_menu/` 同步（同一組 `.bean-mix-*`）。
- ②（使用者指示「修改 .bc-coffee-title__word 文字 '[Line up]: Featured' ->
  '{ Line up : } Featured'」）：只改 partial 小標文字；CSS [I] 已是 `text-transform:none`
  ＋`white-space:nowrap`，花括號直接吃。實測 1440 寬 311px（右緣 804）、390 寬 91px、
  `scrollWidth−clientWidth` 0 ⇒ 不會撞插畫。
- 版號：`bc-components.css` `?v=20261117a` → **`20261122a`**（`base.html:49`，全站共用）；
  `bc-coffee-title.css` 未改、維持 `20261122a`。
- 實測（CDP 1440／1024／390）：大卡與小卡間距一致、`overflow=0`；截圖
  `_shot/menu_gap_{1440,1024,390}.png`、`_shot/hero_{1440,390}.png`。`manage.py check` 0 issue。

**/coffee_menu/ 首屏「插畫 ＋ COFFEE」改單一比例尺（縮視窗不再「只有插畫在縮」）— 2026-11-22 完成（本地驗證，待部署）**

- 症狀（使用者）：「開發者工具縮小視窗時，現在僅縮小 title_bg_img_01.svg，看起來有點怪」。
- 根因：插畫寬＝`min(0.86em, calc(100vw − 2.072em − 2vw))`，第二項是「字用完剩下的寬度」，
  而 COFFEE 佔 78.9vw ⇒ <1340px 插畫恆為 0.38em 寬（字高 0.61 倍：1200→248×321、
  1120→169×220、768→116×151、390→59×76）；1120–1340px 字級已封頂 448 不動、只有
  插畫繼續縮（唯一正常的是 ≥1340px 的 385×499）。字與插畫各用一套公式是主因。
- 修法（方案 A′，兩處）：① `bc-coffee-title.css:147` `--bc-ct-fs: min(40vw,448px)` →
  `min(33vw,448px)`（整組 插畫0.86em＋間距0.1em＋字1.972em＝2.932em ≈ 96.8vw）
  ② `coffee_menu.html` 插畫 `width: 0.86em`（刪掉 calc 那項）⇒ 共用同一比例尺。
- 版號：`bc-coffee-title.css` `?v=20261120b` → `20261122a`（模板 inline 不需版號）。
- 實測（CDP 9222 ×17 寬度 320–1440）：bg/字級 0.859–0.862、插畫高/字框 1.39–1.40 全段固定、
  `scrollWidth−clientWidth` 全 0；≥1358px 字級仍 448（1440 渲染與改前相同）。截圖
  `_shot/ct_resp_{1440,1120,1024,390}.png`。`manage.py check` 0 issue。
