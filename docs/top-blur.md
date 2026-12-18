# 全站頂部漸進式模糊帶 `.bc-top-blur`

> 2026-12-16 建立。來源＝使用者指示「使用 https://singlefin.nc/, 內容捲動至頂部時會出現模糊效果」。
> 改這個模組前先讀本頁。使用者選定：**全站（base.html）＋忠實移植**（5 層、最大 16px、帶高 112／144）。

## 一、原站拆解（singlefin.nc，Astro + Tailwind v4）

`<header>`（fixed z-50，透明）之後放一個常駐 fixed 的帶子（z-40）：

```html
<div class="pointer-events-none fixed inset-x-0 top-0 z-40 h-28 md:h-36" aria-hidden="true">
  <div class="absolute inset-0 backdrop-blur-lg     mask-[linear-gradient(to_bottom,black 0%,black 12.5%,transparent 25%)]"></div>
  <div class="absolute inset-0 backdrop-blur-sm     mask-[linear-gradient(to_bottom,transparent 0%,black 12.5%,black 25%,transparent 37.5%)]"></div>
  <div class="absolute inset-0 backdrop-blur-xs     mask-[linear-gradient(to_bottom,transparent 12.5%,black 25%,black 37.5%,transparent 50%)]"></div>
  <div class="absolute inset-0 backdrop-blur-[2px]  mask-[linear-gradient(to_bottom,transparent 25%,black 37.5%,black 50%,transparent 62.5%)]"></div>
  <div class="absolute inset-0 backdrop-blur-[1px]  mask-[linear-gradient(to_bottom,transparent 37.5%,black 50%,black 62.5%,transparent 75%)]"></div>
</div>
```

- **純 CSS、無 JS、無 scroll listener**：不是「滾到頂才出現」——帶子一直在，
  只有內容捲到視口頂端、穿過它時才看得到效果（越靠上越糊，75% 高度處淡回 0）。
- 模糊值（Tailwind v4 預設）：`blur-lg` 16px、`blur-sm` 8px、`blur-xs` 4px，另兩層字面 2px／1px。
- 帶高：`h-28` = 112px、`md:h-36` = 144px（md＝768px）。
- 每層的 `mask-image` 只讓自己在某段高度生效（黑色＝顯示、transparent＝淡出），
  相鄰兩層重疊 12.5% ⇒ 階梯過渡無硬邊；5 層 backdrop-filter 疊起來＝漸進式模糊。

## 二、本專案檔案

| 用途 | 檔案 |
|---|---|
| 樣式 | `static/css/bc-top-blur.css`（全新、純 CSS；`?v=20261216a`） |
| markup | `templates/betweencoffee_delivery/partials/bc_top_blur.html`（5 個 `<i class="bc-top-blur__layer">`，`aria-hidden`） |
| 連結 | `templates/betweencoffee_delivery/base.html` `<head>`（`bc-components.css` 之後） |
| 掛載 | `base.html` body 內 `{% include 'layouts/nav.html' %}` 之後：`{% block top_blur %}` 包 include（**單頁覆寫成空即可關閉**） |

## 三、關鍵數值與地雷

- **z-index 90**：> 頁面內容（最高 z3：`#bc-brand-stage` 照片、`.bc-scroll-cue`）
  ／< navbar `.ftco-navbar-light` **100**（所以選單文字不會被模糊）／< `.tax-nav` 200
  ／< 購物車 9998+／< `#bc-fullmenu` 99995／< 浮動購物車 100000。
  調高到 ≥100 會把 navbar 文字一起糊掉；調低到 <3 會被品牌舞台照片／SCROLL 提示蓋掉。
- `pointer-events: none`：不吃點擊（`elementFromPoint` 仍取得 navbar 的 `.container`）。
- **Safari／iOS**：`-webkit-backdrop-filter` 與 `-webkit-mask-image` 都必須寫（本檔已寫）。
- **`@supports ((-webkit-backdrop-filter: blur(1px)) or (backdrop-filter: blur(1px)))`** 整組包住：
  不支援的舊瀏覽器＝完全不畫、也不佔位（fixed、無背景）。
- `linear-gradient` 只當**透明度遮罩**，畫面上不產生任何顏色漸變 ⇒ 不違反 uiux「禁用漸變色」。
- **不得**把 `{% block top_blur %}` 這類 template tag 寫進 HTML 註解（Django 仍會解析 → 同名 block 重複）。
- base.html 註解內提到區塊時寫「top_blur 區塊」，不要寫 tag 語法。
- 效能：5 層滿版 backdrop blur（112／144px 高）與原站同量；低階手機若卡可減層數或降帶高（改 CSS 即可）。

## 四、驗證（2026-12-16，localhost:8081）

- `manage.py check` 0 issue；`/`、`/about/`、`/coffee_menu/` 各 1 個 `.bc-top-blur`、5 層。
- 1280×720：`position:fixed`、`top:0`、高 **144**、寬＝視口、`z-index 90`、navbar z-index **100**。
- 390×844：高 **112**；捲到 600px 後 `rect.top` 仍 0。
- 5 層 `backdrop-filter`＝`blur(16px) / blur(8px) / blur(4px) / blur(2px) / blur(1px)`，
  `mask-image` 皆為對應 `linear-gradient(...)`。
- `docOverflowX` 0（兩種尺寸）；`/`、`/coffee_menu/` console error 0。
  （`/about/` 的 4 個 404 是既有缺圖 `static/images/staff01~04.png`，與本模組無關。）

## 五、效能實測（2026-12-17，headless Chromium／SwiftShader 軟體渲染）

> 環境刻意是「最壞情況」：Playwright 無 GPU（`WEBGL_debug_renderer_info`
> = `ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero)))`），
> backdrop 取樣全由 CPU 做。實機有 GPU 合成會明顯低於下表。

| 量測（每 30px 撥一格、24 格平均 frame 間隔 ms） | 1280×720（帶高 144） | 390×844（帶高 112） |
|---|---|---|
| 無帶（基準） | 22.3 | 16.5 |
| 5 層（現況） | 79.6 | 17.3 |
| 只留第 1 層 | 37.9 | 16.7 |
| 帶容器在但 0 層 | 17.8 | — |

- 成本隨「層數」近似線性（每層 +10~14ms），與 blur 半徑（16px vs 1px）幾乎無關。
- **靜止時＝免費**：`/coffee_menu/` 停在靜態區間（y=1400／2200）on／off 皆約 16ms
  → 下方沒東西變動時瀏覽器直接跳過 backdrop 重算；只有在「捲動」或
  「帶子下方有動畫（影片／跑馬／字輪）」時才付出成本（y=600 該段 on 70.9 vs off 17.2）。
- 手機（390）在純軟體渲染下也量不出掉幀 → 帶面積小（390×112 vs 1280×144＝約 1/4.2）。
- 【可選降載，非必要】① 減層數（只留 1~2 層：成本約砍半以上，過渡較粗）；
  ② 降帶高；③ 用 `@media (prefers-reduced-transparency: reduce)` 或
  `@media (max-width: 767px)` 直接 `display:none`；④ 低階偵測
  `navigator.hardwareConcurrency <= 4` 時關。要動就得同步升 `?v=`。
- 注意：`mask-image` 只裁「顯示範圍」，`backdrop-filter` 仍作用在整層盒子
  （寬×112/144）→ 想省成本不能靠縮 mask，只能減層或縮容器。

## 六、版號

- `bc-top-blur.css?v=20261216a`（新檔）。改動本檔 CSS 必升 `?v=`（WhiteNoise 快取 1 年）。
