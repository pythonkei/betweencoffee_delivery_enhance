# 首頁裝飾線稿輪播（`.bc-deco-carousel`）

> 2026-12-10 建立（使用者指示）。位置＝首頁 `#bc-deco-who`（單杯 Rive ＋ who 文字）**正下方**。
> 需求原文：「① 位置在 bc-deco-who 下方 ② 正方形，尺寸 640px ③ 每 3 秒切換一次
> ④ 每個 svg 切換時，使用現有的 Follow Your Rhythm 的效果」。
> 2026-12-10 第二輪（同日追加）：「① 尺寸 640 → **400** ② 用現成的 `bc-bracket-frame noise-img`
> 括號動畫置於 svg 中央，看起來像 `{ svg }`」。
> 只有 4 個檔：`static/css/bc-deco-carousel.css`、`static/js/bc-deco-carousel.js`、
> `templates/betweencoffee_delivery/partials/bc_deco_carousel.html`、
> 掛載點 `templates/betweencoffee_delivery/index.html`（`#bc-deco-who` 的 `</section>` 之後）。
> 素材：`static/images/deco_template-01.svg` ～ `-10.svg`（各 600×650 viewBox、單層路徑、**無 fill／stroke 屬性**）。

## 一、行為

- 10 張線稿疊在同一個方形舞台（`position:absolute; inset:0`），一次只有 `.is-active` 那張 opacity 1。
- 每 **3000ms** 換一張（一輪 30s）；換圖＝舊的移除 `.is-active`（CSS `.3s` 淡出）
  ＋ 新的加 `.is-active` 並呼叫 `window.BC_MEDIA_REVEAL(img, 0)`。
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

- 舞台＝`--dc-stage: min(400px, calc((100vw - 40px) / 1.9))`＋`aspect-ratio:1/1`
  ⇒ 桌面 **400×400**（視窗 ≥ 800 都還是 400）；窄螢幕為了讓括號完整入鏡整組等比縮
  （768 ⇒ 383.2／728；430 ⇒ 205.3／390；390 ⇒ 184.2／350；320 ⇒ 147.4／280）。
- 圖是 600×650（略高於寬）⇒ `object-fit:contain` 置中，不變形。
- `.bc-deco-carousel-section` 上緣留白 `calc(var(--dc-stage) * 0.275)`（400 ⇒ 110px）
  ＝括號溢出舞台的 0.26×舞台 ＋ 墨跡中心修正上移的 0.94%×括號高；實測括號框上緣落在
  who 區下緣再往下 0.3px（390 ⇒ 0.1px），不會壓到 `#bc-deco-who` 的文字；
  下緣 `clamp(72px,10vw,144px)` 當頁尾前收尾（該區塊之後是 hidden 的 capabilities／gunte hero，不佔高度）。

### 括號框（`{ svg }`）尺寸怎麼來的

- markup 沿用現成素材與 class：`.bc-bracket-frame.noise-img > img.noise_animation`
  （素材 **`static/images/ani_border.svg`**，2026-12-10 使用者指定、取代第一輪的
  `coffee_border_02.svg`；白 fill＋`desktop_noise_animation` 1s 抖動）。
- 那支 SVG 的 viewBox 是 **600×480**，實測墨跡 bbox（`getBBox`）＝ x 18.6–581.4、y 83–406
  ⇒ **內緣淨空 405.5 × 323 ＝ 0.6758W × 0.5383W**（W＝括號寬）。左右留白天生比上下寬。
- 所以「包住 400 方框」的下限是 `W ≥ 400 / 0.5383 ≈ 743`（垂直是綁死條件）；
  取 **W = 760（＝舞台的 1.9 倍，CSS `width:190%`）**：
  上下各 4.5px（括號尖幾乎貼齊方框上下緣）、左右各 56.8px。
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

## 五、驗收（2026-12-10 實測）

| 項目 | 1440×900 | 390×844 |
|---|---|---|
| 舞台尺寸／正方 | 400×400 ✓ | 184.2×184.2 ✓ |
| 括號框寬（＝1.9×舞台） | 760 ✓ | 350 ✓ |
| 括號完整入鏡（未裁切） | ✓ | ✓ |
| 括號 noise 動畫 | `desktop_noise_animation` 1s ✓ | 同 |
| 與 `#bc-deco-who` 的間距 | 110（括號框上緣在 who 區外 0.3px） | 50.7（0.1px） |
| 換圖節奏 | 3.0s／張，10 張一輪 | 同 |
| `invert(1)`／goo inline filter | ✓（換圖後 1.2s 內清除） | ✓ |
| console error | 0 | 0 |
| 橫向溢出 | 無 | 無 |

`/about/` 不含本模組（`aboutHasCarousel=false`），不受影響。

## 六、要改什麼去哪裡

- **增減張數／換素材**：`bc_deco_carousel.html` 增刪一個 `.bc-deco-carousel__item`（JS 自動適應該輪長度）。
- **節拍**：`bc-deco-carousel.js` 的 `INTERVAL`。
- **尺寸／留白**：`bc-deco-carousel.css`。
- 改任何 `static/` 檔都要同步升 `index.html` 的 `?v=`（本輪：CSS `20261210c`、JS `20261210a`）。
