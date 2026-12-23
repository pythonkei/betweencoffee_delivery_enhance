# 首頁「可撕貼紙」`.bc-sticker`（2026-12-14）

> 移植來源：<https://www.cravburgers.shop/> 的 `.sticker-container`
> （Next.js chunk 內的 PeelSticker 元件）——**markup／CSS／濾鏡／JS 全部逐字照抄**，
> 貼紙圖也是原站的圖（使用者指示「100% 一模一樣、也要用他們的圖」）。
> **唯一例外**：12-23 起亮面濾鏡（游標打光）整組移除 ⇒ 貼紙＝原圖本身（見 §2-2）。
> 首頁 `#bc-deco-who` 內共 **3 張**（第三版 12-14 同日加第 2、3 張）：

| key | class | 原站圖 | 我們的位置 | triggers |
|---|---|---|---|---|
| `duo` | `.bc-sticker--duo` | `/img/burgerselfie.png` | `.bc-deco-duo__half` 內、杯子右上角、z-index 低杯子一層 | 預設 −120%／30% |
| `text` | `.bc-sticker--text` | `/img-webp/burger.webp` | `.bc-deco-who__text` 內、文字塊左下角、**疊在文字上層**（文字 z-index 低一層） | 預設 −120%／30% |
| `boy` | `.bc-sticker--boy` | `/img/burger-boy.png` | `.bc-deco-who__text` 下方（`.bc-deco-who__boy`） | 原站 `['-0% 50%','50% 50%']` |

| 項目 | 值 |
|---|---|
| markup | `templates/betweencoffee_delivery/partials/bc_sticker.html`（可參數化：sticker_key／sticker_img／sticker_img_v／sticker_class／sticker_start／sticker_end） |
| 樣式 | `static/css/bc-sticker.css`（index.html `?v=20261223b`） |
| 腳本 | `static/js/bc-sticker.js`（同上） |
| 素材 | `deco_sticker.png`（原站 `burgerselfie.png`：600×900、palette 72KB）、`deco_sticker_burger.webp`（原站 `burger.webp` 原檔 376×293、34KB）、`deco_sticker_boy.png`（原站 `burger-boy.png`：600×619、palette 94KB） |
| include | 杯子那張：`bc_deco_duo.html` 內 `{% if deco_sticker %}`（首頁 `with deco_sticker=1` ⇒ **about 頁不會出現**）；另兩張直接寫在 `index.html` 的 `#bc-deco-who` |

## 1. 結構（＝原站，逐層對應）

```
.bc-sticker__artboard          ← 只有 duo 那張有：我們的定位層（複製 canvas 盒子，artboard 座標系）
└ .bc-sticker[data-bc-sticker] ← 原站 .absolute.w-[15vw]；ScrollTrigger 的 trigger
  ├ svg.bc-sticker__defs        ← 2 個濾鏡：bc-sticker-{shadow,fill}-<key>
  │                               （原站 4 個；12-23 起 light／light-flip 亮面已移除）
  └ .bc-sticker__container[data-bc-sticker-peel]  ← --peel-amount 寫在這
    ├ .bc-sticker__main          ← clip-path：撕紙線「以下」＝正面
    │ └ .bc-sticker__lighting    ← filter:none（原站 pointLight；12-23 起不打光）
    │   └ img.bc-sticker__image
    └ .bc-sticker__flap          ← top:-100%+2*peel-y、scaleY(-1)（紙背往上翻）
      └ .bc-sticker__lighting--flip ← filter:none（同上）
        └ img.bc-sticker__image--back ← filter:var(--bc-sticker-f-fill) ⇒ 剪影填 #b3b3b3
```

**濾鏡 id 逐實例唯一**：同頁 3 份 `<filter>` 必須各自一組 id，否則全部指到第一份。
partial 在根元素 inline style 寫 `--bc-sticker-f-{shadow,fill}: url(#bc-sticker-*-<key>)`，
CSS 用 `filter: var(--bc-sticker-f-*)` 取用（`.bc-sticker--flat` 的 `!important` 仍可覆蓋）。

濾鏡參數（原站值，12-23 起兩個 pointLight 已移除、僅列存查）：pointLight blur 1／specularConstant **0.1**；pointLightFlipped
blur 10／specularConstant **0.7**（＝7×0.1）；dropShadow dx2 dy4 stdDeviation 1.8
opacity .6；expandAndFill flood `rgb(179,179,179)`。
CSS 變數：`--sticker-p:20%`、`--sticker-rotate:30deg`、`--peel-direction:0deg`。

## 2. 行為

1. **撕紙（scroll scrub）**：`--peel-amount` 1 → 0。peel=1 整張看不見（正面與 flap
   都在盒外）；peel 下降＝撕紙線往上掃，**正面（線以下）從下方長出來、紙背（線以上）
   由 flap 鏡射呈現**——就是原站「由下往上貼上去」的效果。
2. ~~**游標打光**~~ **整組移除（2026-12-23 使用者指示）**：先依「index.html 移除 3 個
   `.bc-sticker__main` 滑鼠懸停效果」拿掉 `mousemove`，再依「**正常狀態無需打光**」把亮面
   濾鏡整組拿掉（partial 的兩個 `feSpecularLighting` ＋ CSS `.bc-sticker__lighting`／`--flip`
   改 `filter:none`）——因為固定座標 `(100,100)` 的光源會在貼紙上留一塊白亮面、與原照片
   不同。現在貼紙＝原圖本身，只留落影＋紙背灰；`.bc-sticker` 為 `pointer-events:none`。
3. **降級**：`(pointer:coarse)` 或 Safari ⇒ 根元素加 `.bc-sticker--flat`（＝原站
   `simple-effects`：關掉 SVG 濾鏡、背面改成鏡射的正面圖、只留 CSS drop-shadow）。
   `prefers-reduced-motion: reduce` ⇒ peel 固定 0。

## 3. 觸發公式（原站 ScrollTrigger `start:'-120% 50%'`、`end:'30% 50%'`、`scrub:1`）

```
h      = .bc-sticker 自身盒高（＝貼紙圖高，原站 w-[15vw] 那層；不是 artboard）
start  = triggerTop + START_RATIO × h − vh/2      START_RATIO 預設 −1.2
end    = triggerTop + END_RATIO   × h − vh/2      END_RATIO   預設  0.3
peel   = 1 − clamp((scrollY − start) / (end − start))
```

`START_RATIO／END_RATIO` 可由根元素 `data-bc-sticker-start`／`-end` 覆寫（**數字字串＝百分比**，
JS 讀進來 ÷100）：只有 boy 那張原站另給 `['-0% 50%','50% 50%']` ⇒ `sticker_start='0' sticker_end='50'`。

`scrub:1` 的追趕感＝一階落後濾波（`1 − exp(−dt/450ms)`，與 frame rate 無關），
`|diff| < 0.0015` 就停 rAF。`measure()` **每幀重算**（首頁圖片／字型載入會讓版面位移
~190px，只量一次 peel 會永遠差 0.3）。

## 4. 座標系／尺寸（我們唯一自己加的部分）

`.bc-sticker__artboard` 複製 canvas 的盒子（`left/top 50%`、`height 84%`、`aspect-ratio 1/1`、
`translate(-50%,-50%) var(--bc-deco-xform)`）⇒ 與 Rive artboard 同一個正方形座標系。
`.bc-sticker` 用 **artboard 的 %** 定位（`--bc-sticker-x/y/w`）：

- 杯子 alpha 外框（`_deco_cheio_static.png` 1024²）：x 277–674、y 398–948
  ⇒ 右上角 (65.8%, 38.9%)；目前 **x 68% / y 32% / w 40%**（@1440 = 174×261px）。
- 圖片 alpha 內容在 2:3 盒內只佔 y 16.4–79.7%，旋轉 30° 後內容頂端約在盒頂 +10%H
  ⇒ 距 `.bc-deco-duo__half` 上緣（artboard y 6.4% 被 overflow:hidden 裁掉）還有 ~2% 餘裕，
  **再往上或加大就會被裁到手機天線**。

## 4b. 第 2、3 張（12-14 第三版）

**`.bc-sticker--text`（burger.webp）** — `.bc-deco-who__text` 內、文字塊左下角、疊在文字上層
- `.bc-deco-who__text { position: relative }`；`.who-content { z-index: 1 }`、貼紙 `z-index: 2`。
- 文字塊 `.who-content-text` 由 flex 置中、寬度＝`min(max-width, 容器寬)`
  ⇒ 左緣 `left: calc(50% - min(var(--bc-text-w), 100%) / 2)`，
  `--bc-text-w` 在 4 個斷點鏡射 bc-who.css 的 `max-width`（460／≥704 506／≥834 736／≥1920 986）。
  錨點＝文字塊左下角，`transform: translate(-22%, 24%)` 讓它往左下探出去一點。
- 尺寸 `clamp(116px, 14vw, 210px)`（原站 18vw；本頁文字塊最寬 736px，18vw 會蓋掉半個文字塊）。

**`.bc-sticker--boy`（burger-boy.png）** — `.bc-deco-who__text` 下方
- `index.html` 在 section 內多一個 `<div class="bc-deco-who__boy">`（第 3 個 flex 子項）。
- 原站 `w-[35vw]`＋`-rotate-45`＋`--sticker-width 35vw`；我們寬度 `--bc-boy-w: clamp(190px, 26vw, 380px)`，
  `transform: rotate(-45deg)`（轉的是整個撕紙軸），圖片本身照原站 `--sticker-rotate: 30deg`。
- **旋轉不佔版面** ⇒ wrapper `padding: calc(var(--bc-boy-w) * 0.22) 0` 補回轉 45° 後上下各多出的
  ~0.2×寬（1056/1024 的圖：bbox 高 1.436w vs 版面高 1.031w），否則會壓到文字塊與下方 carousel。
- `triggers` 用原站的 0% → 50%（見上方公式）。

## 5. 常改的地方

| 想改 | 改哪 |
|---|---|
| 貼紙圖 | `static/images/deco_sticker{,_burger.webp,_boy.png}`（include 的 `sticker_img`＋`sticker_img_v`） |
| duo 大小／位置 | `bc-sticker.css` 的 `.bc-sticker__artboard > .bc-sticker`（`--bc-sticker-x/y/w`） |
| text 大小／位置 | 同上 `.bc-deco-who__text > .bc-sticker--text`（`width`／`translate`／`--bc-text-w` 4 斷點） |
| boy 大小／位置 | 同上 `.bc-deco-who__boy`（`--bc-boy-w`、`padding` 倍率） |
| 歪斜／撕紙行程 | `--sticker-rotate`（30deg）、`--sticker-p`（20%） |
| 黏貼距離 | `data-bc-sticker-start`／`-end`（%）或 `bc-sticker.js` 的 `START_RATIO` / `END_RATIO` |
| 追趕手感 | `bc-sticker.js` 的 `SCRUB_TAU`（450ms） |

## 6. 地雷

- **不要改 flap 的幾何**（曾改成「線以上填灰」的擦除式 ⇒ 與原站不同）。原站就是
  `top:-100% + 2*peel-y` ＋ `scaleY(-1)` ＋ clip 線以上；在深底上看起來偏灰是正常的。
- `.bc-sticker__defs` 必須 `display:block`（原站靠 Tailwind preflight 的 `svg{display:block}`；
  少了它 inline svg 會撐出 line box，外層高度多 ~25px ⇒ trigger h 也錯）。
- ~~**打光監聽掛在 `.bc-deco-duo__half`**~~：2026-12-23 起整段游標打光已移除（不再綁
  mousemove、`.bc-sticker` 改 `pointer-events:none`）；當時是因為貼紙在 canvas（z1）下面、
  canvas 蓋住整個 artboard ⇒ `.sticker-container` 自己收不到 mousemove。
- z-index：`.bc-sticker__artboard` 0、`canvas`／`fallback img` 1（規則在 `bc-sticker.css` 最後）。
- `.bc-deco-duo__half` 是 `overflow:hidden` ⇒ 貼紙往上推會被裁。
- 改這三支檔（css/js/html）與圖檔要同步升 `?v=`（WhiteNoise 快取 1 年）。
- 濾鏡 id 一律 `bc-sticker-` 前綴（避免與 `bc-deco-liquid-key` 撞名）。
- **加第 4 張**：include 時一定要給新的 `sticker_key`（濾鏡 id 後綴）／`sticker_img`／`sticker_class`，
  再在 bc-sticker.css 加該 class 的定位規則；漏 `sticker_key` 會讓新舊兩張共用同一組 `<fePointLight>`。
- **`--bc-text-w` 與 bc-who.css 的 `.who-content-text { max-width }` 是鏡射關係**（4 個斷點），
  改文字塊寬度要兩邊一起改，否則 text 貼紙的「文字左下角」錨點會偏。
- `.bc-deco-who__boy` 的 `padding-block` 是「轉 45° 多出來的空」的補償：改 `--bc-boy-w` 或改旋轉角度
  要一起重算（倍率 ≈ (√2·(1+aspect)/2 − aspect)/2，本圖 aspect≈1.031 ⇒ 0.22）。
