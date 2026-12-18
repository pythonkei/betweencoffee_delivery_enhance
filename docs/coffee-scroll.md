# `.bc-coffee-scroll` — `/coffee/<id>/` 頁尾「推薦其他咖啡」橫向跑馬列

> 2026-12-15 建立。**只給 `/coffee/<id>/` 用**，位置＝`ftco-footer.ftco-section.img` 正上方。
> 樣式 `static/css/bc-coffee-scroll.css`、標記 `templates/.../partials/bc_coffee_scroll.html`、
> 行為 `static/js/bc-coffee-scroll.js`、資料 `betweencoffee_delivery/views.py`（`Coffee.get`）。

## 1. 來源與需求

- 使用者指定移植 https://iwatetown-sdgs.jp/ 的 `.c-text-scroll-area u-lh-1 u-ls-20 u-fs-66-md u-fs-56 u-relative`
  （原站為 4 列橫向跑馬文字列，每列＝名稱＋圓角小圖＋第二段字＋箭頭，hover 整列換底色）。
- 本站需求：**文字改咖啡名稱（白）＋亮點標語（主題色）**、圖片依品項指定、**每次載入隨機**
  （推薦其他咖啡，排除本頁）。

## 2. 原站機制（2026-12-15 抓 HTML／style-top.css／preload.js → `Ws()`）

| 原站 | 行為 | 本檔 |
|---|---|---|
| `.c-text-scroll-area` | fs `3.5rem`（≤767）／`4.125rem`（≥768）、`line-height:1`、`letter-spacing:.02em` | `--bc-cs-fs: 56px / 66px` |
| `.c-text-scroll-area__item` | 高 `5.4rem` / `6.625rem`、1px 下框線、首列加 1px 上框線 | `__row`（`86.4px / 106px`、`--bc-border`） |
| `.js-text-scroll` | `absolute` 於列左上、`z-index:1`、flex 置中 | `__track` |
| `.js-text-scroll__item` | `content-box`、`flex-shrink:0`、`padding-right 24/30px` | `__item` |
| `__item-link` | 內距 `13px 0 12px` / `18px 0 17px`，flex 置中、不換行 | `__link` |
| `__img`（3 種圓角） | `120×70` / `102×60`、`margin 0 22/20px`；`99em`／`50%`／`14px` | `__media--pill`／`--round` 兩型輪替 |
| `__icon` | `align-self:flex-end`、`margin-left:10px`、`margin-bottom:1px`（20×19 SVG） | `__icon`（icomoon `icon-arrow-right`，`0.3em`≈20px） |
| `__overlay`（`u-bg-black` `#3a3e33`） | `scaleY(0)`；hover 時 `scaleY(1)`，`.8s cubic-bezier(.16,1,.3,1)`；**從對側長出**（上→由下往上、下→由上往下）；同時字轉 `#fbfff3` | `__overlay`（本站深底 → **填品牌金**、字轉 `--bc-bg`） |
| JS `Ws()` | 內容複製到 ≥ 視窗寬 ×2；WAAPI 無限平移 `0 → -單筆寬`（`.is-reverse` 反向：`marginLeft:-單筆寬` ＋ `0 → +單筆寬`）、`duration = 單筆寬/0.04`（40px/s）、`linear`、`delay = 列序×50ms`、`fill:backwards`；hover 暫停／移出續播；IntersectionObserver 進出視窗 play/pause；複本 `aria-hidden`＋`tabindex:-1` | `bc-coffee-scroll.js` 同一套 |

## 3. 本站實作差異（2026-12-15 使用者指示）

- **資料**：`views.Coffee.get` → `coffee_recommends`：`series`（同 `/coffee_menu/` 排序）排除本頁 →
  `random.shuffle` → 取前 `COFFEE_SCROLL_ROWS = 4` 筆 → `{name, highlight, image, url}`。
  候選 0 筆 → partial 整段不輸出。
- **圖片**：`views.COFFEE_SCROLL_IMAGES`（品名 → `static/images/...`），查無對應退回 `get_index_image()`：
  `Butter King→02_1080.webp`、`Black Blend→01_1080.webp`、`果香浅煎→03_1080.webp`、`抹茉→04_600.jpg`、
  `Flat White→05_630.webp`、`Sunshine→pexels-freestocks-1002778.jpg`、`Nice Step→06_1265.jpg`、
  `WakeMeup→lineup_01.webp`（key 已對齊 DB 名稱；2026-12-15 由 `01_sp_510x680.webp` 更換；使用者給的 `01_1080 (1).jpg`／`05_630.jpg` ＝站上同名 webp）。
- **配色反轉**：原站淺底 → hover 填深色底＋淺字；本站深底 → hover 填 `--bc-cs-hover-bg`（`--bc-gold`）
  ＋深字 `--bc-cs-hover-fg`（`--bc-bg`）。要換成白底只需改這兩個變數。
- **方向**：第 2、4 列帶 `.is-reverse`（往右跑），與原站交替方向一致。
- **不用 rem 用 px**：本站 `html{font-size:clamp(14px,.3vw+13.5px,16px)}` 會縮（390px→14.67px），
  用 rem 會讓列高壓到 79.2px、px 圖（60px）＋padding（25px）＝85px 被 `overflow:hidden` 裁掉。
- `__overlay` 的 scale 由 CSS `:hover`／`:focus-within` 驅動（無 JS 也有填色）；JS 只負責在最靠近
  滑鼠的那一半切 `.is-fill-top`（改 `transform-origin`）。
  觸控 hover 包在 `@media (hover:hover)` 避免 tap 後殘留。
- **2026-12-15 第二版（使用者指示）**：
  ① 「與 `.ftco-subpage-section` 增加間距」→ `.bc-coffee-scroll` 加 `padding-top: var(--bc-cs-space-top)`
  （56px／≥768 96px）。頁面原有空白只有 `.flexable-vh-20`＋`.ftco-section-blank-small`
  （1440＝28＋90＝118px、390＝168＋56＝224px），加完 1440＝214、390＝280。
  ② 「highlight 文字減輕字重」→ `__tag` `font-weight: 400 → 300`（`base.html` 已載 Noto Sans TC 300）。
  ③ 「咖啡名稱修改為大寫」→ `__name` 加 `text-transform: uppercase`（中文無影響；JS 量測用
  `getBoundingClientRect`，已含轉換後寬度，不需改 JS）。
  版號 `bc-coffee-scroll.css?v=20261215b → 20261215c → 20261215d`。
- **2026-12-15 第三版（使用者指示「增加間距後這個間距顯示黑色」）**：拿掉 `.bc-coffee-scroll` 的
  `background-color: var(--bc-bg)`。body 是 `background-attachment: fixed` 的 `bg_4.jpg` 底圖，
  本段寫死 `#0e0e0e` 等於在底圖上蓋一條黑長方形，加了 `padding-top` 後整塊空白都變黑。
  改透明 → padding 與四列都透出 body 底圖，與上方 `.ftco-section-blank-small` 連續。
  版號 `bc-coffee-scroll.css?v=20261215d → 20261215e`。
- **2026-12-15 第四版（使用者指示「咖啡名稱字型更換為目前 .coffee-title 使用中字型」）**：
  `__name` 的 `font-family` 由 `var(--bc-font-akzidenz, …)`（Akzidenz Grotesk Pro）改成
  `"Josefin Sans", "Noto Sans TC", Arial, sans-serif` —— 即 `h3.coffee-title` 實測到的堆疊
  （來自 `style-bootstrap.css` 的 `h1,h2,h3,h4,h5` 規則）；字重 500／uppercase 不變。
  版號 `bc-coffee-scroll.css?v=20261215e → 20261215f`。
- **2026-12-15 第五版（使用者指示）**：
  ① 「更換字型後文字沒有水平對齊，文字偏高了」→ `.bc-coffee-scroll__name, .bc-coffee-scroll__tag`
  加 `align-self: baseline`。原因：Josefin Sans 的 ascent+descent＝1em（`line-height:1` 下 half-leading 0）、
  Noto Sans TC＝1.446em（half-leading −0.22em，基線被推低），兩個 `<p>` 都用 `align-items:center`
  置中盒 → 基線差 10.5px@56（1440 約 12px）；改 baseline 後實測差 0.5px，縮圖仍居中。
  ② 「highlight 文字再減輕字重」→ `__tag` `font-weight: 300 → 200`；`base.html` 的 Google Fonts
  URL 補 `Noto Sans TC …wght@200;300;400;500;700;900`（只有本模組用到 200）。
  版號 `bc-coffee-scroll.css?v=20261215f → 20261215g`。
- **2026-12-15 第六版（使用者指示）**：
  ① 「每個 bc-coffee-scroll__row 增加高度」→ `--bc-cs-row-h` 86.4 → **104px**（≤767）、
  106 → **128px**（≥768），約 +20%；文字盒（56／66）＋連結上下 padding（25／35）仍小於列高，不用改其他值。
  ② 「bc-coffee-scroll__row 更換他樣式箭頭圖示」→ partial 的 `__icon` class 由
  `icon-arrow-right`（fa 實心箭頭）改 `icon-long-arrow-right`（icomoon 長箭頭），
  尺寸仍 `font-size: 0.3em`（19.8／16.8px）、位置仍貼列底。
  版號 `bc-coffee-scroll.css?v=20261215g → 20261215h`。
- **2026-12-15 第七版（使用者指示）**：列高再增一次 → `--bc-cs-row-h` 104 → **124px**（≤767）、
  128 → **152px**（≥768）；文字盒＋連結 padding（81／101px）仍小於列高，未改其他值。
  版號 `bc-coffee-scroll.css?v=20261215h → 20261215i`。
- **2026-12-15 第八版（使用者指示「縮小內部文字尺寸 and 保持水平對齊」）**：
  `--bc-cs-fs` 56 → **46px**（≤767）、66 → **54px**（≥768），約 −18%；
  基線對齊機制不動（`.bc-coffee-scroll__name, .bc-coffee-scroll__tag { align-self: baseline }`），
  仍是「Josefin Sans 1em vs Noto Sans TC 1.446em」用 baseline 對齊。
  箭頭原 `0.3em`（跟字級縮）→ 改 `font-size: var(--bc-cs-icon-fs)`＝16.8／19.8px，維持改字級前的視覺大小。
  版號 `bc-coffee-scroll.css?v=20261215i → 20261215j`。
- **2026-12-15 第九版（使用者指示「再縮小內部文字尺寸 and 保持水平對齊」）**：
  `--bc-cs-fs` 再縮 → 46 → **38px**（≤767）、54 → **44px**（≥768），約 −18%；
  基線對齊機制不動（`align-self: baseline`），箭頭仍固定 `--bc-cs-icon-fs`（16.8／19.8px）不跟著縮。
  版號 `bc-coffee-scroll.css?v=20261215j → 20261215k`。
- **2026-12-15 第十版（使用者指示）**：
  ① 「WakeMeup 圖片使用 lineup_01.webp」→ `views.py` 的 `COFFEE_SCROLL_IMAGES` key 由
  `"WakeMeUp"` 改 **`"WakeMeup"`（DB 實際名稱是小寫 u，舊 key 對不到一直 fallback）**，
  值 `images/01_sp_510x680.webp` → **`images/lineup_01.webp`**。
  ② 「再更換他樣式箭頭圖示」→ partial 的 `__icon` 由 `icon-long-arrow-right` 改
  **`icon-angle-right`**（icomoon 細角括；尺寸仍 `--bc-cs-icon-fs` 16.8／19.8px）。
  版號 `bc-coffee-scroll.css?v=20261215k → 20261215l`。
- **2026-12-15 第十一版（使用者指示「文字與圖片保持水平對齊，文字偏高了」）**：
  flex 的 baseline 群組以「盒頂→基線最大者」對齊（Noto 標語 0.935em ＞ 名稱 Josefin 0.75em），
  整組文字的墨跡中心比縮圖中心高 **9px@390／10.5px@1440**。
  → 新增 `--bc-cs-text-drop`（9／10.5px），`.bc-coffee-scroll__name, .bc-coffee-scroll__tag`
  加 `transform: translateY(var(--bc-cs-text-drop))`；兩字一起移 → 相對基線差仍 0，
  版面尺寸不變（JS 量寬用 getBoundingClientRect，translate 不影響）。
  版號 `bc-coffee-scroll.css?v=20261215l → 20261215m`。

## 4. 實測（本機 8081，2026-12-15）

| 視窗 | fs | 列高 | 複本 | 動畫 | 覆蓋 | 水平溢出 |
|---|---|---|---|---|---|---|
| 1440 | 66px | 106 | 3 | running ×4 | 全 true | 0 |
| 768 | 66px | 106 | 2 | running ×4 | 全 true | 0 |
| 390 | 56px | 86.4 | 2 | running ×4 | 全 true | 0 |

- 位移速率實測 40px/s（非反向列左移、`.is-reverse` 右移）；`duration = 單筆寬/0.04`（例 1085px→27125ms）。
- hover：下半 → `.is-fill-top`＋`transform-origin:50% 0`、`scaleY(1)`、字轉 `rgb(14,14,14)`、動畫 `paused`；
  上半 → 原點 `50% 100%`、仍 `scaleY(1)`；移出 → `scaleY(0)`、`running`。
- 圖片 `naturalWidth` 正常（1080／540／1920／…）；`loading="lazy"` 會等圖片水平進入視窗才載入（正常）。
- `/coffee/<id>/` 只在詳情頁出現（`/bean/<id>/`、`/coffee_menu/`、`/about/` 皆 0 筆）；0 console error。
- **兩個踩過的雷**：① `.is-reverse` 的位移量要用**單筆寬**（用總寬 → 軌道起點落到 `[-總寬,0]`、整列空白）；
  ② 複本條件是「總寬 ≥ 視窗寬 ＋ 單筆寬」（原站寫 2×視窗寬，手機單筆 861px > 780px 時只複製 1 份 → 反向列露空）。

## 5. 檔案與版號

- 新增：`static/css/bc-coffee-scroll.css`、`static/js/bc-coffee-scroll.js`、
  `templates/betweencoffee_delivery/partials/bc_coffee_scroll.html`、本文件。
- 修改：`betweencoffee_delivery/views.py`（`COFFEE_SCROLL_IMAGES`／`COFFEE_SCROLL_ROWS`／context）、
  `templates/betweencoffee_delivery/coffee.html`（`extra_css`＋`extra_scripts`＋`bcc_footer` 的 include）。
- 版號：`bc-coffee-scroll.css?v=20261215m`、`bc-coffee-scroll.js?v=20261215c`（WhiteNoise 快取一年，改檔必升）。
- ⚠ partial 檔頭用 `{% comment %}`（`{# #}` 不支援跨行）；cycle 標籤各自 `as … silent` 才不會互相干擾。
