# 首頁「可撕貼紙」`.bc-sticker`（2026-12-14）

> 掛在首頁 `#bc-deco-who` 的 `.bc-deco-duo` 內，貼在咖啡液杯子的**右上角**、
> z-index 比杯子低一層。移植來源：<https://www.cravburgers.shop/> 的 `.sticker-container`
> （Next.js bundle 內的 PeelSticker 元件）。

| 項目 | 值 |
|---|---|
| markup | `templates/betweencoffee_delivery/partials/bc_sticker.html` |
| 樣式 | `static/css/bc-sticker.css`（`?v=20261214a`） |
| 腳本 | `static/js/bc-sticker.js`（`?v=20261214a`） |
| 素材 | `static/images/sticker_v1.png`（詳情頁 `.sticker .bg` 同一顆白色齒邊貼紙底） |
| include | `bc_deco_duo.html` 內 `{% if deco_sticker %}`；首頁 `index.html` 以 `with deco_sticker=1` 傳旗標 ⇒ **about 頁不會出現** |

## 1. 行為

1. **撕紙（scroll scrub）**：`--peel-amount` 1 → 0。
   1＝整張只剩背面（紙背灰）、0＝完全貼平。線以上＝背面、線以下＝正面，兩者互補。
2. **游標打光**：`mousemove` 改 `<fePointLight>` 的 `x/y`（背面那組 `y = 高度 − y`），
   用 `feSpecularLighting` 做亮面；光源座標＝**貼紙容器自身盒子**的座標。
3. **降級**：(pointer: coarse) 或 Safari ⇒ 加 `.bc-sticker--flat`（關掉 SVG 濾鏡，
   只留 CSS `drop-shadow`、背面改 `grayscale+brightness`），且不掛 mousemove。
   `prefers-reduced-motion: reduce` ⇒ 直接 `peel=0`（靜態貼平、不監聽 scroll）。

## 2. 觸發公式（＝原站 ScrollTrigger `start:'-120% 50%'`、`end:'30% 50%'`、`scrub:1`）

```
h      = 貼紙根元素（＝artboard 正方形）高度
docTop = 元素文件頂端
start  = docTop − 1.2h − vh/2
end    = docTop + 0.3h − vh/2
peel   = 1 − clamp((scrollY − start) / (end − start))
```

`scrub` 的追趕感：每幀 `cur += (target − cur) × 0.16`，`|diff| < 0.002` 就停 rAF。
`measure()` **每幀重算**：首頁圖片／字型載入會讓版面位移（實測 DOMContentLoaded →
load 差 ~190px，只量一次會讓 peel 永遠差 0.3）。

## 3. 座標系（跨斷點不歪的關鍵）

`.bc-sticker` 自己是「複製 canvas 的盒子」：`left/top 50%`、`height 84%`、
`aspect-ratio 1/1`、`transform: translate(-50%,-50%) var(--bc-deco-xform)`
⇒ 它與 Rive artboard 同一個正方形座標系，貼紙位置／尺寸都用 **該正方形的 %**。

- 杯子 alpha 外框（`_deco_cheio_static.png` 1024² 量測）：x 277–674、y 398–948
  ⇒ 右上角 (65.8%, 38.9%)。
- 目前 `--bc-sticker-anchor-x/y: 62% / 35%`（中心略收進杯子 ⇒ 一半藏在杯後）。
- `--bc-sticker-size: 38%`（@1440 ≈ 187px、@390 ≈ 69px，杯高約 artboard 的 54%）。

## 4. 常改的地方

| 想改 | 改哪 |
|---|---|
| 貼紙圖 | `bc_sticker.html` 兩處 `sticker_v1.png`（正面 SVG `<image>` ＋背面 `<img>`） |
| 貼紙文字 | `bc_sticker.html` 的兩個 `<text>`（viewBox 單位，字級 `30`） |
| 字級／字色 | `bc-sticker.css` 的 `.bc-sticker__face-text`（`--bc-gold`） |
| 大小 | `--bc-sticker-size` |
| 位置 | `--bc-sticker-anchor-x/y`（artboard 正方形 %） |
| 歪斜手感 | `--bc-sticker-tilt`（目前 `-8deg`） |
| 黏貼距離 | `bc-sticker.js` 的 `START_RATIO` / `END_RATIO` |

## 5. 地雷

- **與原站 flap 幾何不同（刻意）**：原站 `.flap` 用 `top:-100% + 2*peel-y` ＋ `scaleY(-1)`，
  可見帶落在撕紙線**下方**又壓在正面之上；在淺底彩色貼紙上沒問題，但本頁是深底＋白貼紙，
  照搬會變成一大塊白（正面被背面蓋住）。本檔改成「線以上＝背面、線以下＝正面」的擦除式。
- **z-index**：`.bc-sticker` = 0、`canvas`／`fallback img` = 1（規則在 `bc-sticker.css` 最後）。
  **不要**把貼紙放到 `.bc-deco-duo__half` 外面：座標系會變成 duo／section，跨斷點必歪。
- `.bc-deco-duo__half` 是 `overflow:hidden` ⇒ 貼紙若往格子外推會被裁掉。
- 新增／改這三支檔一定要升 `?v=`（WhiteNoise 快取 1 年）。
- SVG 濾鏡 id 全部 `bc-sticker-` 前綴（避免與 `bc-deco-liquid-key` 等撞名）。
- 貼紙根元素是 `pointer-events:none`（純裝飾），打光監聽掛在父層 `.bc-deco-duo__half`。
