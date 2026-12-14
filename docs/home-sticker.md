# 首頁「可撕貼紙」`.bc-sticker`（2026-12-14）

> 掛在首頁 `#bc-deco-who` 的 `.bc-deco-duo` 內，貼在咖啡液杯子的**右上角**、
> z-index 比杯子低一層。移植來源：<https://www.cravburgers.shop/> 的 `.sticker-container`
> （Next.js chunk 內的 PeelSticker 元件）——**markup／CSS／濾鏡／JS 全部逐字照抄**，
> 貼紙圖也是原站的 `/img/burgerselfie.png`（使用者指示「100% 一模一樣、也要用他們的圖」）。

| 項目 | 值 |
|---|---|
| markup | `templates/betweencoffee_delivery/partials/bc_sticker.html` |
| 樣式 | `static/css/bc-sticker.css`（index.html `?v=20261214b`） |
| 腳本 | `static/js/bc-sticker.js`（同上） |
| 素材 | `static/images/deco_sticker.png`（原站 `burgerselfie.png`：600×900 RGBA、8-bit palette 72KB、alpha 雜訊已清） |
| include | `bc_deco_duo.html` 內 `{% if deco_sticker %}`；首頁 `index.html` 以 `with deco_sticker=1` 傳旗標 ⇒ **about 頁不會出現** |

## 1. 結構（＝原站，逐層對應）

```
.bc-sticker__artboard          ← 我們的定位層（複製 canvas 盒子，artboard 座標系）
└ .bc-sticker[data-bc-sticker] ← 原站 .absolute.w-[15vw]；ScrollTrigger 的 trigger
  ├ svg.bc-sticker__defs        ← 4 個濾鏡：bc-sticker-light / -light-flip / -shadow / -fill
  └ .bc-sticker__container[data-bc-sticker-peel]  ← --peel-amount 寫在這
    ├ .bc-sticker__main          ← clip-path：撕紙線「以下」＝正面
    │ └ .bc-sticker__lighting    ← filter:url(#bc-sticker-light)
    │   └ img.bc-sticker__image
    └ .bc-sticker__flap          ← top:-100%+2*peel-y、scaleY(-1)（紙背往上翻）
      └ .bc-sticker__lighting--flip ← filter:url(#bc-sticker-light-flip)
        └ img.bc-sticker__image--back ← filter:url(#bc-sticker-fill) ⇒ 剪影填 #b3b3b3
```

濾鏡參數（原站值）：pointLight blur 1／specularConstant **0.1**；pointLightFlipped
blur 10／specularConstant **0.7**（＝7×0.1）；dropShadow dx2 dy4 stdDeviation 1.8
opacity .6；expandAndFill flood `rgb(179,179,179)`。
CSS 變數：`--sticker-p:20%`、`--sticker-rotate:30deg`、`--peel-direction:0deg`。

## 2. 行為

1. **撕紙（scroll scrub）**：`--peel-amount` 1 → 0。peel=1 整張看不見（正面與 flap
   都在盒外）；peel 下降＝撕紙線往上掃，**正面（線以下）從下方長出來、紙背（線以上）
   由 flap 鏡射呈現**——就是原站「由下往上貼上去」的效果。
2. **游標打光**：`mousemove` 改 `<fePointLight>` 的 x/y（flip 那組 `y = 高 − y`），
   用 `feSpecularLighting` 做亮面。
3. **降級**：`(pointer:coarse)` 或 Safari ⇒ 根元素加 `.bc-sticker--flat`（＝原站
   `simple-effects`：關掉 3 組 SVG 濾鏡、背面改成鏡射的正面圖、只留 CSS drop-shadow），
   且不掛 mousemove。`prefers-reduced-motion: reduce` ⇒ peel 固定 0。

## 3. 觸發公式（原站 ScrollTrigger `start:'-120% 50%'`、`end:'30% 50%'`、`scrub:1`）

```
h      = .bc-sticker 自身盒高（＝貼紙圖高，原站 w-[15vw] 那層；不是 artboard）
start  = triggerTop − 1.2h − vh/2
end    = triggerTop + 0.3h − vh/2
peel   = 1 − clamp((scrollY − start) / (end − start))
```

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

## 5. 常改的地方

| 想改 | 改哪 |
|---|---|
| 貼紙圖 | `static/images/deco_sticker.png`（markup 兩個 `<img>` 指向它） |
| 大小／位置 | `bc-sticker.css` 的 `.bc-sticker` 的 `--bc-sticker-x/y/w` |
| 歪斜／撕紙行程 | `--sticker-rotate`（30deg）、`--sticker-p`（20%） |
| 黏貼距離 | `bc-sticker.js` 的 `START_RATIO` / `END_RATIO` |
| 追趕手感 | `bc-sticker.js` 的 `SCRUB_TAU`（450ms） |

## 6. 地雷

- **不要改 flap 的幾何**（曾改成「線以上填灰」的擦除式 ⇒ 與原站不同）。原站就是
  `top:-100% + 2*peel-y` ＋ `scaleY(-1)` ＋ clip 線以上；在深底上看起來偏灰是正常的。
- `.bc-sticker__defs` 必須 `display:block`（原站靠 Tailwind preflight 的 `svg{display:block}`；
  少了它 inline svg 會撐出 line box，外層高度多 ~25px ⇒ trigger h 也錯）。
- **打光監聽掛在 `.bc-deco-duo__half`**：貼紙在 canvas（z1）下面，canvas 蓋住整個
  artboard ⇒ `.sticker-container` 自己收不到 mousemove；座標仍換算成 container 盒子。
- z-index：`.bc-sticker__artboard` 0、`canvas`／`fallback img` 1（規則在 `bc-sticker.css` 最後）。
- `.bc-deco-duo__half` 是 `overflow:hidden` ⇒ 貼紙往上推會被裁。
- 改這三支檔（css/js/html）與圖檔要同步升 `?v=`（WhiteNoise 快取 1 年）。
- 濾鏡 id 一律 `bc-sticker-` 前綴（避免與 `bc-deco-liquid-key` 撞名）。
