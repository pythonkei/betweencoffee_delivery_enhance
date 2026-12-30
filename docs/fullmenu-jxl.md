# 全頁 MENU（`#bc-menu`）— jxl.co.jp 版

2026-12-29 依使用者指示改版：**「參考 jxl.co.jp 的全頁選單設計與互動」**、
**「不需要網站上的開啟與關閉按鈕，沿用現有的」**、**「只留英文」**。
舊的 gekkan 版（`bc_fullmenu.html`／`bc-fullmenu.css`／`bc-fullmenu.js`，白紙框＋
`mix-blend-mode:difference` 標籤）已整組刪除。

## 一、檔案

| 檔案 | 內容 |
|---|---|
| `templates/betweencoffee_delivery/partials/bc_menu.html` | `#bc-menu.bc-menu[hidden][role=dialog][aria-modal]` → `.bc-nbg.bc-nbg--menu`（include `bc_noise_bg.html`）→ `.bc-menu__inner` → `.bc-menu__body`（`h2.bc-menu__title` ＋ `ul.bc-menu__list` 5 項 ＋ `.bc-menu__deco`（include `bc_deco_carousel.html`）） |
| `static/css/bc-menu.css` | 版面＋透明度覆寫＋（搬來的）MENU⇄CLOSE 與 `body.bc-menu-open` 讓位規則 |
| `static/js/bc-menu.js` | `class BCMenu`（`window.bcMenu`）：開關／Esc／點擊關閉／焦點圈／滾動鎖／與購物車互斥 |
| `docs/verify/cdp_verify_menu.py` | CDP 驗證（3 頁 × 2 視窗） |

`base.html` 另把 `bc-deco-carousel.css/js`、`bc-noise-bg.css/js` 從 index.html 移到全站
（選單每頁都有 ⇒ 相依檔不能只在首頁）。

## 二、jxl 對照（2026-12-29 Chrome 實測值）

| jxl | 值 | BC |
|---|---|---|
| `.menu` | `fixed 100%×100%; overflow:hidden; opacity/visibility .04s linear` | 相同（`z-index:99995`） |
| `.inner` | `absolute inset:0; overflow-y:auto; overscroll-behavior:contain` | `.bc-menu__inner` |
| 內容 padding | `12.5rem .75rem 4.125rem` | `clamp(56px,8.5vh,120px) clamp(20px,4vw,64px) clamp(48px,7vh,128px)`（12-30 第四輪上 16vh→15vh、下 9vh→7vh；**第五輪上 15vh→8.5vh＝整個文字按鈕區塊往上移**，1440×900 上移 ≈58px；≤767 手機上緣再收成 `clamp(44px,7vh,96px)`） |
| `h2.menuTitleMenu` | `1.25rem`／`mb .75rem`／`letter-spacing −.02em` | `.bc-menu__title`：**12-30 第五輪加大** `clamp(1.6rem,2.2vw,2.25rem)`（1440 ⇒ 31.7px）＋ `mb 1rem` |
| `li`／label | 列高 `3.5rem`、label `4rem`（`line-height .875em`）、`top:50%;translateY(-50%)` | `.bc-menu__link` flex column（列高由內容決定；12-30 起英文下方多中文小字）；英文 `line-height`：≤767 `.92`、**≥768 第六輪 `.96`**（列距放開） |
| label 字級 | `4rem` | 桌機／平板 **第六輪縮小** `clamp(3.2rem, min(9.2vw,11.7vh), 6.8rem)`（1440×900 ⇒ 105.3px／1366×768 ⇒ 89.9px／1280×600 ⇒ 70.2px；`vh` 上限避免矮視窗撐出捲軸）；**≤767 第五輪加大** `clamp(4rem, min(17vw,10vh), 6.5rem)`（390×844 ⇒ 66.3px） |
| 中文小字 | —（原站沒有） | `.bc-menu__sub`：`(咖啡)`／`(咖啡豆)`／`(會員)`／`(訂單)`／`(購物車)`，Noto Sans TC、`clamp(.95rem, min(1.6vw,2.6vh), 1.35rem)`（`2.6vh` ⇒ 高度 <830 時跟著縮，矮視窗不長捲軸），`margin-top`（英↔中間距）：`-0.05 × label`（≤767 仍此值；12-30 第四輪由 −0.06 放寬）／**≥768 第六輪 `-0.03 × label`**（1440×900 墨水間距 5.8→8.9px，列距 8.8→9.8px）|
| hover | `a:hover + label{color:#ccc}`、`.04s linear` | `var(--bc-text-muted)`、`.04s linear`；**hover 範圍＝文字本身**：`.bc-menu__link{width:fit-content}`（12-30 第四輪；原本 block-level flex ⇒ `a` 寬＝整欄，滑鼠在標籤右側空白也會變色） |
| 右側 Filter | `absolute right/bottom .75rem; padding-left:54%`、手機 `margin-top:5rem` | `.bc-menu__deco` → 換成 `bc-deco-carousel`；`--dc-stage: min(280px,34vw)`，≤1023 靜態流置中 `min(200px, calc((100vw - 32px)/1.9))`；桌機再 `transform: translateX(-5vw)`（整組左移 5% 視窗寬，原 −10vw）；≤1023 改 `body` flex column ＋ `margin: auto auto 0` ⇒ 貼面板底部（`.bc-menu__nav` margin-bottom 12-30 第五輪 `2.5rem→1.5rem`） |
| 背景 | `#a5a5a5` ＋ noise（`--noise-bg-position` 10fps 隨機） | 品牌黑 `var(--bc-bg)` ＋ `.bc-nbg`（見下） |
| 開關 | 漢堡鈕／`closeButton`／GSAP 進場 | **不移植**：沿用 `.bc-attract-buy`（`MENU ⇄ CLOSE`）；選單開啟時邊框 `#fff`；無 stagger、無 GSAP |

字型：英文沿用 `.bc-lineup-page__title-text` 那支（`bc-lineup.css:369-380` →
trade-gothic 窄體／weight 400／uppercase／`letter-spacing:normal`）。
清單：`Coffee`／`Beans`／`Member`／`Orders`／`Cart`（`Cart` 帶 `data-bc-cart-open`，
由 `bc-slideout-cart.js` 攔成開抽屜，`bc-menu.js` 先關選單）。

## 三、選單內雜訊 = `.bc-nbg` 第二個實例

- `partials/bc_noise_bg.html` 新增兩個 include 參數（**都不傳 ⇒ 輸出與原本完全相同**）：
  `nbg_suffix`（filter id 後綴；選單傳 `'-menu'`）／`nbg_class`（根元素 class；傳 `'bc-nbg--menu'`）。
  不後綴會與首頁那顆撞 `#bc-nbg-grain-fine/soft` ⇒ 兩顆都吃同一個 filter。
- `bc-noise-bg.js` 由 `querySelector` 改 `querySelectorAll`（否則 DOM 較前面的選單那顆
  會「偷走」`is-live`，首頁那顆永遠 paused）。
- 透明度只覆寫選單那顆（`bc-menu.css`）：細 `.16→.24`／柔 `.09→.14`；≤767 細 `.28`（柔層本就隱藏）。
- 選單是 `position:fixed`（自成 stacking context）⇒ 內層 `.bc-nbg` 的 `z-index:-1`
  會畫在面板底色之上、內容之下。

## 四、層級與注意事項

- `#bc-menu` 99995 ＜ `.bc-attract-buy` 99999（永遠可點＝關閉鈕）＜ `#bc-floating-cart`
  100000、`.bc-attract-profile` 99999 ⇒ 後兩者靠 `body.bc-menu-open` 隱藏。
- 舊檔的 `.bc-fm.is-entering` 入場 delay 機制**已不需要**（jxl 是瞬淡）；`hidden` 於關閉後 80ms 補上。
- `.bc-menu__deco` 有 `pointer-events:none`：右側輪播不吃點擊，點面板任處仍可關閉。
- 手機：`overflow-x` 由 `.bc-menu__inner` 裁切 ⇒ 舞台尺寸必須用括號（1.9×舞台）反推，
  否則括號左右會被切掉（390 ⇒ 舞台 188）。
- 其他頁沒有 `window.BC_MEDIA_REVEAL`（只有載 `bc-brand-stage.js` 的頁面有）⇒ 那些頁的
  選單輪播退回 `bc-deco-carousel.js` 的 0.3s CSS 淡入（可接受）。
