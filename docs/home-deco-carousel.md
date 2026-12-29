# 首頁裝飾線稿輪播（`.bc-deco-carousel`）

> 2026-12-10 建立（使用者指示）。位置＝首頁 `#bc-deco-who`（單杯 Rive ＋ who 文字）**正下方**。
> 需求原文：「① 位置在 bc-deco-who 下方 ② 正方形，尺寸 640px ③ 每 3 秒切換一次
> ④ 每個 svg 切換時，使用現有的 Follow Your Rhythm 的效果」。
> 2026-12-10 第二輪（同日追加）：「① 尺寸 640 → **400** ② 用現成的 `bc-bracket-frame noise-img`
> 括號動畫置於 svg 中央，看起來像 `{ svg }`」。
> **2026-12-22（使用者指示，現況）**：「把 bc-deco-carousel-section 調整回原本的位置」⇒ 模組搬回
> `index.html` 的 `#bc-deco-who` **正下方**：`<section class="bc-deco-carousel-section
> bc-deco-carousel-section--block" id="bc-deco-carousel">`；舞台維持 **320**／括號 **608**
> （`--block` 修飾子把頁尾版的 `position:absolute`／`inset:0`／`--bmh-e` 位移抵銷成靜態流，
> padding 回到 2026-12-10 初版）。`.bc-mh__meta` 內那份同步移除（`.bc-mh` 頁尾 12-21 起休眠；
> 12-22 起首頁頁尾改回 `.bc-sf`）。版號 `bc-deco-carousel.css/js?v=20261222a`。
> 實測 1440：section 緊貼 `#bc-deco-who`（gap 0）、`position:relative`／`transform:none`、
> 舞台 320×320、括號 608、10 張、`#bc-deco-carousel` ×1、3s 自動換圖；390：舞台 184／括號 350、無橫向溢出。
> **2026-12-29（使用者的全頁 MENU 改版）**：這支輪播多了**第二個掛載點** ——
> `partials/bc_menu.html` 的 `.bc-menu__deco`（取代 jxl 的 Filter 區塊；舞台由
> `.bc-menu__deco` 的 `--dc-stage` 給：桌機 `min(280px,34vw)`、≤1023 `min(200px, calc((100vw - 32px)/1.9))`）。
> 因此 `bc-deco-carousel.css/js` 的 `<link>`／`<script>` 由 `index.html` 移到 `base.html`（全站）。
> 詳見 `docs/fullmenu-jxl.md`。
> **2026-12-16（歷史）**：「套用 https://tanukie.jp/ 的 `.pDark__image` 向下捲動效果，
> 整合到 `.bc-mh-footer` 內，使用現有的 `.bc-deco-carousel-section` 當捲動效果元素」
> ＋「縮小 20%」＋「移除 `.bc-mh__mark`／`.bc-mh__eyebrow`」⇒
> 模組**整組搬進頁尾** `partials/bc_mask_hero.html` 的 `.bc-mh__meta`（＝`position:sticky;top:0`
> 那層），`index.html` 不再輸出；舞台 400 → **320**（括號 760 → 608）。
> 只有 4 個檔：`static/css/bc-deco-carousel.css`、`static/js/bc-deco-carousel.js`、
> `templates/betweencoffee_delivery/partials/bc_deco_carousel.html`、
> 掛載點 `templates/betweencoffee_delivery/partials/bc_mask_hero.html`（`.bc-mh__meta` 內）。
> 素材：`static/images/deco_template-01.svg` ～ `-10.svg`（各 600×650 viewBox、單層路徑、**無 fill／stroke 屬性**）。

## 零、2026-12-16 的 tanukie `.pDark__image` 移植

tanukie.jp 原始實作（2026-12-16 追 `tan-home.min.css` / `tan-home.js` 實測）：

| tanukie | 本站對應 |
|---|---|
| `.pDark__image { position:sticky; top:0; padding-top:30vh }` 釘在視窗上，隔壁 `.pNews` 清單往上捲過去 | `.bc-mh__meta` **本來就是** `position:sticky;top:0`（不需新增） |
| 元素隨著區塊捲進視窗、由下往上到位後釘住 | `bc-mask-hero.js` 多寫 `--bmh-e`（`1 + rect.top/innerHeight`，0＝上緣貼視窗底、1＝已 sticky）；CSS 用它把整組 `translateY((1 - e) × 24vh)` ⇒ 到位即 0 |
| `.pDark__image_item`：`.is-prev` 保持 opacity 1 墊底、`.is-active` 以 `1.2s ease-out-expo` 淡入 | ⚠ **只取淡入**：新圖 `.is-active` `1.2s cubic-bezier(.16,1,.3,1)` 淡入；舊圖不吃 `.is-prev`、改 `.25s` 快收淡出（線稿是透明底白線 SVG，墊底會兩張疊在一起，見「一、行為」） |
| 只有 group 在視口內才跑 3s 計時器（ScrollTrigger start/stop） | `IntersectionObserver`＋`visibilitychange`（原本就有，未改） |

沒有 GSAP、也不為此引入；`--bmh-e` 預設 1（JS 未執行時停在置中位置，靜態呈現不變）。
同步移除 `.bc-mh__mark`／`.bc-mh__eyebrow`（markup＋`bc-mask-hero.css` 規則）。

## 一、行為

- 10 張線稿疊在同一個方形舞台（`position:absolute; inset:0`）。
- 每 **3000ms** 換一張（一輪 30s）；2026-12-16 換圖＝**舊圖移除 `.is-active`（CSS `.25s` 快收淡出）
  ＋新圖加 `.is-active`（CSS `1.2s ease-out-expo` 淡入）**，並呼叫 `window.BC_MEDIA_REVEAL(img, 0)`。
  只用 `.is-active` 一個狀態類別，已無 `.is-prev`。
  ⚠ 不做 tanukie 的「舊圖 `.is-prev` 維持 opacity 1 墊底」：tanukie 的圖是不透明照片，墊底看不到；
  本模組的線稿是**透明底白線 SVG**，舊圖留在下面會從新圖透明處整張透出來（兩張疊一起，2026-12-16 使用者回報已修）。
  `transition` 由目標狀態決定（舊圖吃到 `.bc-deco-carousel__item` 的 `.25s`、新圖吃到 `.is-active` 的 `1.2s`）。
- `BC_MEDIA_REVEAL` 就是品牌舞台「Follow Your Rhythm」那支引擎（`bc-brand-stage.js` 定義，
  與 `bc-hand-ring.js` 環形第一張照片同一支）：goo 濾鏡 `STD 50 / AMP 20 / OFF -8`、
  `ease 'Out'`、1.2s、最後 `0.35×duration` 把 alpha 對比收掉 ⇒ 模糊團塊 → 收斂成形。
  **延遲傳 0**（預設 0.2s 會讓換圖當下停在最大模糊，看起來像漏拍）。
- 第一次顯示（初始化）不跑揭示；區塊**第一次進入視口**跑一次進場揭示，之後每次切換各跑一次。
- 省電：`IntersectionObserver`（threshold .1）＋ `visibilitychange` ⇒ 捲離視口／切到別的分頁就清掉
  `setInterval`，回來重新起 3s（不會補跑）。實測：捲離 7s 索引不變；回視口 3.4s 後前進 1 張。
- `prefers-reduced-motion: reduce` ⇒ 跳過 goo（CSS 也關掉淡入淡出），只做硬切。
- 降級：`window.BC_MEDIA_REVEAL` 不存在（GSAP／CDN 掛掉）⇒ 只做 CSS 淡入淡出，輪播照常。

## 二、為什麼 filter 要拆兩層（地雷）

1. `deco_template-*.svg` **沒有任何 fill／stroke** ⇒ 預設填色是黑，放上 `#0e0e0e` 等於看不見
   ⇒ 需要 `invert(1)` 轉白。
2. 但 `BC_MEDIA_REVEAL` 會把 `filter: url(#goo-xxx)` **直接寫進被揭示元素的 inline style**
   （播完清成空字串）⇒ 同一元素上的 `invert(1)` 會被整個蓋掉。

因此：`.bc-deco-carousel__item` 常駐 `filter: invert(1)`（只負責變白），
goo 只掛內層 `<img>`（同一時間只有這層有 inline filter）。改樣式時不要把兩者合併。

## 三、尺寸與留白

- 舞台＝`--dc-stage: min(320px, calc((100vw - 40px) / 1.9))`＋`aspect-ratio:1/1`
  ⇒ 桌面 **320×320**（2026-12-16 縮 20%：400 → 320）；窄螢幕為了讓括號完整入鏡整組等比縮
  （768 ⇒ 320／608；430 ⇒ 205.3／390；390 ⇒ 184.2／350；320 ⇒ 147.4／280）。
- 圖是 600×650（略高於寬）⇒ `object-fit:contain` 置中，不變形。
- `.bc-deco-carousel-section` 2026-12-16 起是 `position:absolute; inset:0`（填滿
  `.bc-mh__meta` 那層 sticky）＋ `display:flex` 置中，上下 padding
  `calc(var(--dc-stage) * 0.275)`（320 ⇒ 88px）＝括號溢出舞台的 0.26×舞台 ＋ 墨跡中心修正
  上移的 0.94%×括號高 ⇒ 舞台仍落在視窗正中央、括號上緣不被視窗上緣裁掉
  （舊版是靜態 flow ＋ 上緣 padding，2026-12-16 前的數值：400 ⇒ 110px、下緣
  `clamp(72px,10vw,144px)`，已移除）。

### 括號框（`{ svg }`）尺寸怎麼來的

- markup 沿用現成素材與 class：`.bc-bracket-frame.noise-img > img.noise_animation`
  （素材 **`static/images/ani_border.svg`**，2026-12-10 使用者指定、取代第一輪的
  `coffee_border_02.svg`；白 fill＋`desktop_noise_animation` 1s 抖動）。
- 那支 SVG 的 viewBox 是 **600×480**，實測墨跡 bbox（`getBBox`）＝ x 18.6–581.4、y 83–406
  ⇒ **內緣淨空 405.5 × 323 ＝ 0.6758W × 0.5383W**（W＝括號寬）。左右留白天生比上下寬。
- 所以「包住 320 方框」的下限是 `W ≥ 320 / 0.5383 ≈ 594`（垂直是綁死條件）；
  取 **W = 608（＝舞台的 1.9 倍，CSS `width:190%`）**：
  上下各 3.6px（括號尖幾乎貼齊方框上下緣）、左右各 45.4px。
  （2026-12-16 前舞台 400 ⇒ W 760、上下 4.5／左右 56.8。）
- 墨跡中心 (300, 244.5) 比框中心 (300, 240) 偏 0 / +4.5 ⇒ `transform: translate(-50%, -50.94%)`，
  讓「視覺中心」對齊舞台中心（純 `-50%/-50%` 會看起來偏下）。
- 括號 `z-index:1`（墊在線稿下）、`pointer-events:none`；`.bc-deco-carousel__item` 是 `z-index:2`。
- 兩個選擇器都寫成 `.bc-deco-carousel .bc-deco-carousel__bracket...`（兩層 class）：
  `style-utilities.css` 在 ≤767.98 對 `.noise-img` 下了 `width:32vw / display:flex`，
  單層 class 會同分並被它蓋掉。

## 四、載入順序（地雷）

`bc-brand-stage.js` 開頭是 `var root = document.getElementById('bc-brand-stage'); if (!root) return;`
⇒ **頁面沒有 `#bc-brand-stage` 時整支不執行、`BC_MEDIA_REVEAL` 不會存在**。首頁有品牌舞台 hero，OK。
`index.html` 的載入順序：`bc-brand-stage.js`（defer）→ `bc-deco-carousel.js`（defer），
defer 依文件順序執行；本檔另外在「切換當下」才讀 API，順序被改動也接得上。

## 五、驗收（2026-12-10 實測；2026-12-16 搬進頁尾後重測）

| 項目 | 1440×900 | 390×844 |
|---|---|---|
| 舞台尺寸／正方 | 320×320 ✓ | 184.2×184.2 ✓ |
| 括號框寬（＝1.9×舞台） | 608 ✓ | 350 ✓ |
| 括號完整入鏡（未裁切） | ✓ | ✓ |
| 括號 noise 動畫 | `desktop_noise_animation` 1s ✓ | 同 |
| 換圖節奏 | 3.0s／張，10 張一輪 | 同 |
| `invert(1)`／goo inline filter | ✓（換圖後 1.2s 內清除） | ✓ |
| console error | 0 | 0 |
| 橫向溢出 | 無 | 無 |

2026-12-16（搬進 `.bc-mh-footer` 的 `.bc-mh__meta` 後）：

| 項目 | 實測 |
|---|---|
| `#bc-deco-who` 下方不再有本區塊 | ✓（`index.html` 已無 include） |
| `.bc-mh__mark`／`.bc-mh__eyebrow` | 已移除（DOM 0 個、CSS 0 條規則） |
| 頁尾頂端（已 sticky）舞台位置 | 視窗正中央（1440×900：舞台 top 290 / 中心 450） |
| 進場位移 `--bmh-e` | 頁尾上緣未到前 `--bmh-e`≈0 → `translateY(24vh)`；捲到 sticky 後 1 → 0 |
| 進場期間括號未被視窗上緣裁切 | ✓（padding 88px） |
| 換圖不會兩張疊在一起 | ✓ 換圖後 0.4s 起只有 `.is-active` 那張 opacity > 0（其餘 0）、無 `.is-prev` |

`/about/` 不含本模組（`aboutHasCarousel=false`），不受影響。

## 六、要改什麼去哪裡

- **增減張數／換素材**：`bc_deco_carousel.html` 增刪一個 `.bc-deco-carousel__item`（JS 自動適應該輪長度）。
- **節拍**：`bc-deco-carousel.js` 的 `INTERVAL`。
- **尺寸／留白**：`bc-deco-carousel.css`（2026-12-16 起是 `--dc-stage` 與絕對置中，不再有下緣收尾 padding）。
- 改任何 `static/` 檔都要同步升 `index.html` 的 `?v=`（本輪 2026-12-16：`bc-deco-carousel.css`／`.js` 與 `bc-mask-hero.css`／`.js` 皆 `20261216a`）。
