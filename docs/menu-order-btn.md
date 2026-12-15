# `.bc-order-btn` — `/coffee_menu/`、`/bean_menu/`「落單」按鈕 hover 動畫

> 2026-12-15 建立。**只給 `/coffee_menu/` 與 `/bean_menu/` 的商品卡「落單」按鈕用**（首頁 `asymmetric-btn-v1`、詳情頁按鈕未套）。
> 樣式 `static/css/bc-order-btn.css`、標記 `templates/betweencoffee_delivery/partials/bc_order_btn.html`、**無 JS**（純 CSS）。

## 1. 來源與需求

- 使用者：「使用 yucca.co.za 內 `.Button_icon__DFNxD` 內按鈕懸停相同動畫效果，整合到 `/coffee_menu/`、`/bean_menu/` 的『落單』按鈕，**尺寸不變**」。
- 查證：yucca.co.za 現行版本（首頁、`/shop/`、商品頁、`/cart/`、`/waitlist/`、theme `dist/style.css`／`main.js`／`common.js`）**沒有任何 `Button_*__*` CSS-Module class**（該站主題用普通 class）。
  逐項詢問後使用者選定：**站上主要 `.btn` 的 hover**（底色 fill 由下往上滑入＋文字上滑換字＋icon scale 1.2）。

## 2. 原站 CSS → 本檔對照

| 原站（yucca `style.css`） | 本檔 |
|---|---|
| `.btn{position:relative;overflow:hidden;white-space:nowrap}` | 外層沿用本站 `.btn.btn-primary.btn-outline-primary`，只補 `position:relative;overflow:hidden` |
| `.btn .btn-fill{position:absolute;width:102%;height:102%;top:-1%;left:-1%;transform:translateY(104%);transition:transform .5s var(--ease)}` | `.bc-order-btn__fill`（同數值；底色＝`var(--brand-primary)` #c49b63） |
| `.btn .btn-text-wrapper{position:relative;overflow:hidden}` | `.bc-order-btn__text`（另加 `z-index:1`） |
| `.btn .btn-text / .btn-text-hover{display:block;line-height:120%;transition:.5s var(--ease);transition-property:opacity,transform}` | `.bc-order-btn__text-normal／-hover`（**line-height 不照抄 120%**，改繼承 `.btn` 的 1.5 → 尺寸不變） |
| `.btn-text-hover{position:absolute;top:0;left:0;opacity:0;transform:scale(.9) translateY(100%)}` | 同；另加 `width:100%`、`color:#fff`（本站原 hover 字色） |
| `.btn:hover .btn-fill{transform:translateY(-1%)}` | `.bc-order-btn:hover .bc-order-btn__fill` |
| `.btn:hover .btn-text{opacity:0;transform:scale(.9) translateY(-100%)}` | `.bc-order-btn:hover .bc-order-btn__text-normal` |
| `.btn:hover .btn-text-hover{opacity:1;transform:scale(1) translateY(0)}` | `.bc-order-btn:hover .bc-order-btn__text-hover` |
| `.btn:hover svg{transform:scale(1.2)}`（`.btn svg` 有 `.5s` transition） | `.bc-order-btn:hover svg`（目前落單無 svg，備用） |
| `.btn:active …`（同 :hover 四條） | `.bc-order-btn:active …` 同四條 |
| `--ease: cubic-bezier(0.22, 1, 0.36, 1)` | 直接寫進 transition（值相同） |

原站 markup：`<a class="btn …"><span class="btn-fill"></span><span class="btn-text-wrapper"><span class="btn-text">…</span><span class="btn-text-hover">…</span></span></a>`
→ partial `bc_order_btn.html` 同結構，class 改 `.bc-order-btn__fill／__text／__text-normal／__text-hover`。
`__text-hover` 與 `__fill` 帶 `aria-hidden="true"`（螢幕閱讀器只讀一次「落單」）。

## 3. 必須覆蓋的既有 hover（地雷）

`style-bootstrap.css:3696` `.btn.btn-primary.btn-outline-primary:hover{border:1px solid transparent;background:var(--brand-primary);color:#fff}`
→ hover **瞬間鋪滿底色**，fill 上滑就看不見。本檔以更高 specificity
`.btn.btn-primary.btn-outline-primary.bc-order-btn:hover`（`:active` 同）還原：
`background:transparent; border-color:var(--brand-primary); color:var(--brand-primary)`。
- 金色邊框**留在原地**（絕對定位子元素以 padding box 為基準、`overflow:hidden` 只裁 padding box 圓角）
  → fill 滑入後與金邊同色無縫，不會露黑。
- 文字顏色：常態字維持金色（滑出中），hover 字層固定 `#fff`。

## 4. 尺寸不變（實測）

不動 `.btn` 的 padding／font-size／line-height／border／width；hover 字 `position:absolute` 不佔寬高，
常態字 block 高度＝繼承的 line-height。對照法：同一顆按鈕 clone 成純文字 `.btn`（原始 markup）比較 bounding box：

| 視窗 | 本模組 | 原始 `.btn` |
|---|---|---|
| 1440 | 98.016 × 45.188 | 98.016 × 45.188 |
| 1280 | 97.438 × 44.766 | 97.438 × 44.766（改前基線同值） |
| 390 | 96 × 32 | 96 × 32（行動端 `bc-components.css:4496` 的 96px／12px 規則） |

## 5. hover 狀態實測（1280，第一顆咖啡）

- 靜止：`fill` translateY **+45.354px**（104%，藏在下方被裁掉）、`__text-normal` opacity 1、`__text-hover` opacity 0 + `scale(.9) translateY(100%)`（矩陣 `0.9,0,0,0.9,0,21.22`）。
- 中段（120ms）：fill +7.25、normal 0.168 ↑、hover 0.832 ↓（動畫確實在中間）。
- hover 終態：fill **-0.436px**（-1%）、normal opacity 0 + `scale(.9) translateY(-100%)`、hover opacity 1 identity、anchor 底色透明、邊框金字金色。
- 移開滑鼠 → 全部回到靜止值（可逆）。`/bean_menu/` 相同（6 顆）；兩頁 console 0 error。
- `prefers-reduced-motion: reduce`：只 `transition:none`（終態保留）。

## 6. 檔案與版號

- `static/css/bc-order-btn.css`（新）｜`templates/.../partials/bc_order_btn.html`（新）
- `coffee_menu.html`：`extra_css` 加 `<link … bc-order-btn.css?v=20261215a>`；`{% url 'coffee' coffee.id as order_href %}` ＋ include
- `bean_menu.html`：同上（`url 'bean'`）
- **改 CSS 要升 `?v=`**（WhiteNoise 快取一年），目前 `20261215a`；新檔必須與兩個模板同一次 commit。
- ⚠ partial 檔頭註解用 `{% comment %}`（`{# #}` 不支援跨行，會把內文印到頁面並造成 TemplateSyntaxError）。
