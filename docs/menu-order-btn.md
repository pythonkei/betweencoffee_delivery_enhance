# `.bc-order-btn` — `/coffee_menu/`、`/bean_menu/`「落單」按鈕 hover 動畫

> 2026-12-15 建立、同日改版（v2）。**只給 `/coffee_menu/` 與 `/bean_menu/` 的商品卡「落單」按鈕用**。
> **2026-12-19：常態／hover 外觀互換**（見 §5b）——兩頁共用同一份 CSS，一起生效。
> 樣式 `static/css/bc-order-btn.css`、標記 `templates/betweencoffee_delivery/partials/bc_order_btn.html`、**無 JS**（純 CSS）。

## 1. 來源與需求

- **v1**（已取代）：使用者原貼 yucca.co.za `.Button_icon__DFNxD`，該站查無此 class → 改用站上 `.btn` hover。
- **v2（現行）**：使用者改貼 https://shop.vermicular.jp/ 的 `.Button_icon__DFNxD`（＝下圖圓形箭頭，位於
  `.Button_button__MHSjK` 內）→ 要求「按鈕懸停相同動畫」，並指定**寬度 +20%、高度 +5%**。

## 2. 原站動畫（2026-12-15 瀏覽器實測）

| 原站 | 行為（hover 保持終態、移開可逆） | 本檔 |
|---|---|---|
| `.Button_text` 逐字 `div` | `translateY(0 → -300%)`＋`opacity 1→0`；逐字約 **8ms/字** 錯開 | `.bc-order-btn__char`（`--bc-ob-i` 序號；`transition-delay: calc(i*8ms + 40ms)`） |
| `.Button_text.Button__after` | `translateY(300%)`＋`opacity 0` → `0`／`1`（同字第二層） | `.bc-order-btn__text-hover .bc-order-btn__char` |
| `.Button_bg` | `absolute inset:0`、`border-radius:100% 100% 0 0`、`translateY(110%)` → `0`／radius `0`（穹頂液面升起攤平） | `.bc-order-btn__fill` |
| `.Button_icon` | `fill` 轉白（另兩層箭頭 +120%／-120% 左右換位） | `.bc-order-btn:hover svg{fill:#fff}`（落單按鈕**沒有圖示**，只留備用規則） |
| 時間 | 延遲約 40–50ms、全程約 0.7s（前快後長尾） | `0.65s cubic-bezier(.55,0,.05,1)` ＋ `40ms` delay；實測中段進度 ≈ 原站（0.05／0.38／0.87／1.0 @約 0.1／0.2／0.35／0.6s） |

原站 markup：`<a.Button_button><span.Button_text><div><div>字</div>…</div></span><span.Button_bg></span><span.Button_text.Button__after>…</span></a>`
→ partial：`__text` 內含 `__text-normal`（+`__char`×2 落／單）與 `__text-hover`（同）；`__fill` 在其後（`z-index:0`，文字 `z-index:1`）。
`__text` **不設 overflow:hidden**（裁切交給外框 `.bc-order-btn`）；char span 之間**不可換行留白**（inline-block 會出空隙）。
`__text-hover` 與 `__fill` 帶 `aria-hidden="true"`。

## 3. 必須覆蓋的既有 hover（地雷）

`style-bootstrap.css:3696` `.btn.btn-primary.btn-outline-primary:hover{border:1px solid transparent;background:var(--brand-primary);color:#fff}`
→ 以更高 specificity `.btn.btn-primary.btn-outline-primary.bc-order-btn:hover`（`:active` 同）還原：
`background:transparent; border-color:var(--brand-primary); color:var(--brand-primary)`；hover 字層固定 `#fff`。

## 4. 尺寸：寬 +20%、高 +5%（推導＋實測）

**桌機（>767.98）** 原 `.btn`（`style-bootstrap.css:719`）：`padding:.6rem 2rem; font-size:1rem; line-height:1.5; border:1px`。
- 寬 = `2em`（兩 CJK 字）＋`2·padX`＋`2px` ⇒ 要 ×1.2：`padX' = .2em + 2.4rem + .2px`
- 高 = `1.5em`＋`2·padY`＋`2px` ⇒ 要 ×1.05：`padY' = .0375em + .63rem + .05px`
- 寫成 `padding: calc(.0375em + .63rem + .05px) calc(.2em + 2.4rem + .2px)`（用 `em/rem` ⇒ 各斷點自動跟隨）。

**行動端（≤767.98）** 原規則 `bc-components.css:4496`（`.bean-mix-main/.bean-mix-sub .menu-wrap .text .btn`）：
`width:96px; margin:0 auto; font-size:12px; padding:6px 12px`（高 32）⇒ 覆寫 `width:115.2px; padding:6.8px 12px`（高 33.6）；`margin:0 auto` 沿用。

| 視窗 | 改前（base `.btn`） | 改後實測 | 比值 |
|---|---|---|---|
| 1440 | 98.016 × 45.188 | 117.625 × 47.438 | 1.200 / 1.050 |
| 1280 | 97.438 × 44.766 | 116.906 × 47.016 | 1.200 / 1.050 |
| 768 | 92.5 × 41.438 | 111.031 × 43.531 | 1.200 / 1.050 |
| 390 | 96 × 32 | 115.188 × 33.594 | 1.200 / 1.050 |

## 5. hover 實測（1280，第一顆）

- 靜止：fill `translateY +49.52px`（110%）＋radius `100%` → 被外框裁掉；`__text-hover` 字 `opacity 0`、`translateY +70.73px`（300%，＝3×字高 23.578）。
- 中段：fill `+15.12px`／radius `30.5%`；常態字 `-49.13px`／opacity `.305`；hover 字 `+21.6px`／opacity `.695`；第 2 字比第 1 字略慢（錯開生效）。
- 終態：fill `0`／radius `0`；常態字 `opacity 0`、`-70.73px`（-300%）；hover 字 `opacity 1`、`translateY 0`；anchor 底色透明、金邊金字。
- 移開 → 全數回靜止（可逆）；`/coffee_menu/`（8 顆）與 `/bean_menu/`（6 顆）0 console error。
- `prefers-reduced-motion: reduce`：只 `transition:none`（終態保留）。
- **文字垂直置中**（2026-12-15 使用者「文字稍微偏低」）：外框／文字盒本身上下對稱
  （實測 `btn.cy = text.cy = 1444.55`），偏低的是字面 ink —— Noto Sans TC 的 ink 中心比
  字體盒中心低 0.5px（15.72px：canvas `measureText` ink asc 14／desc 2、字體盒 asc 18／desc 5）；
  `.bc-order-btn__text` 加 `transform: translate3d(0,-0.5px,0)` 整層（含 hover 字層）上移，
  不動版面、按鈕高度不變（47.016）。hover 字層同樣受益。

## 5b. 狀態互換（2026-12-19 使用者「正常狀態反過來 hover、hover 反過來正常，動畫不要更動」）

| 元素 | 常態（靜止） | hover ／ active |
|---|---|---|
| `__fill` | `translate3d(0,0,0)`＋`border-radius:0`（滿版金底） | `translate3d(0,110%,0)`＋`border-radius:100% 100% 0 0`（退回穹頂下方） |
| `__text-hover` 字（`#fff`） | `opacity:1`／`translate 0` | `opacity:0`／`translate3d(0,300%,0)` |
| `__text-normal` 字（inherit） | `opacity:0`／`translate3d(0,-300%,0)` | `opacity:1`／`translate 0` |
| 外框 `.btn` | 既有的透明底＋金邊（底色由 `__fill` 提供） | 透明底＋金邊＋金字（規則同上，用來覆蓋 bootstrap hover） |

- **動畫完全沒改**：`0.65s cubic-bezier(.55,0,.05,1)`、`40ms` 延遲、`8ms/字` 錯開、位移量（±300%／110%）都照舊 ⇒
  只是把原本「常態值 ↔ hover 終態」對調：現在去 hover 時金底往下降、白字往下出場、金字從上方入場，移開可逆。
- 本檔只動樣式；partial 沒改（仍兩層字 `__text-normal`／`__text-hover`）。`/bean_menu/` 共用同一份 CSS ⇒ 一起互換。

## 6. 檔案與版號

- `static/css/bc-order-btn.css`｜`templates/.../partials/bc_order_btn.html`
- `coffee_menu.html`（L91）、`bean_menu.html`（L51）：`extra_css` 載入 `bc-order-btn.css?v=20261219a`
  （2026-12-19 狀態互換，`20261215c → 20261219a`）
- **改 CSS 要升 `?v=`**（WhiteNoise 快取一年）；新檔／模板必須同一次 commit。
- ⚠ partial 檔頭用 `{% comment %}`（`{# #}` 不支援跨行）。
- ⚠ 模板內跨行註解一律 `{% comment %}`／`<!-- -->`；`{# #}` 只支援單行，寫成跨行會把內文印在頁面上
  （2026-12-19 踩過：`coffee_menu.html`／`bean_menu.html` 的 js 版號註解外漏到頁尾）。
