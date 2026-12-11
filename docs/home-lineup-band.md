# 首頁字帶 `.bc-lineup-band`（LINE UP ＋ 膠囊照片跑馬燈）

> 2026-12-11 建立。位置＝`<aside class="bc-lineup">`（`#bc-lineup`）內、`.bc-lineup__list`
> **之前**（推薦雙卡正上方）。改這個區塊前先讀本頁。

## 一、來源與命名

- 參考站：`tochigi-nakamura.com` 首頁 `.t-recruit-contents__detail-textSlide`（招募字帶）。
- **本專案禁用 `recruit` 字樣** ⇒ 根節點 `.bc-lineup-band`／`data-bc-lineup-band`、
  文字改 **「LINE UP」**、圖片 `static/images/lineup_01~05.webp`。
- 2026-12-11 使用者指示：字型 **Josefin Sans**（參考站是 Syne）、**純裝飾**（不可點、`aria-hidden`）。

## 二、檔案

| 用途 | 檔案 |
|---|---|
| markup | `templates/betweencoffee_delivery/partials/bc_lineup_band.html`（`{% include %}` 於 index.html 的 aside 內） |
| 樣式 | `static/css/bc-lineup.css` 尾端 `.bc-lineup-band` 區塊（共用模組的 `--spacing`） |
| 腳本 | `static/js/bc-lineup.js`（`setupBand()`，切 `.is-running`） |
| 素材 | `static/images/lineup_01~04.webp`、`lineup_05.webp`（由 `lineup_05.jpg` 轉檔，原 jpg 已 gitignore） |

## 三、DOM

```html
<div class="bc-lineup-band" data-bc-lineup-band aria-hidden="true">
  <div class="bc-lineup-band__item">      <!-- ×10 ＝ 5 張圖 ×2 輪 -->
    <div class="bc-lineup-band__text">
      <span class="bc-lineup-band__word is-front">LINE UP</span>
      <span class="bc-lineup-band__word is-back">LINE UP</span>
    </div>
    <div class="bc-lineup-band__img"><img …></div>
  </div>
</div>
```

partial 用 `{% get_static_prefix %}` ＋巢狀 `{% for %}`（外層 `"12"`＝2 輪、內層 `"12345"`＝5 張）
產生 10 個 item，不貼 10 段重複 markup。

## 四、尺寸（全部吃 `.bc-lineup` 的 `--spacing`）

`--spacing`：`<64rem`＝`100vw/400`、`≥64rem`＝`100vw/1440`。

| 變數 | `<64rem`（@390 實測） | `≥64rem`（@1440 實測） |
|---|---|---|
| `--band-font`（字級） | `×55`（53.6px） | `×100`（100px） |
| `--band-h`（文字裁切盒高） | `×66`（64.4px） | `×120`（120px） |
| `--band-gap`（column-gap＋padding-right） | `×16`（15.6px） | `×28`（28px） |
| `--band-pill-w / -h`（膠囊） | `×70 / ×50`（68×48.75） | `×110 / ×80`（110×80） |
| `--band-bleed`（左右全出血） | `×16` | `×64` |
| 與下方卡片間距（`margin-bottom`） | `×48` | `×96` |

- 字：`Josefin Sans` 700、`line-height:1`、`letter-spacing:-.05em`、`text-transform:uppercase`、白字。
- **光學置中（`--word` 的 `position:relative` ＋ `top:.12em`）**：`line-height:1` 時，字墨跡中心
  比行盒中心高約 **0.12em**（實測 1440 `-11.5px`／390 `-6.5px`；Josefin Sans 的 ascender
  遠高於 cap-height），而膠囊是盒對盒置中 ⇒ 不補就會「圖片比字低」。補完各斷點殘差 ≤ 0.7px。
  用 `position/top`（不用 `translate`：roll 動畫佔用；也不用 `margin`：會改變置中算式）。
- 膠囊：`border-radius:100vmax`、`overflow:hidden`、內圖 `object-fit:cover` ＋ `scale(1.8)`；
  底色 `rgba(255,255,255,.08)` 當 lazy 載入前的墊底。
- 全出血寫法＝`margin-inline: calc(var(--band-bleed) * -1)`，剛好打平 `.bc-lineup` 的
  `padding-inline`（64／16 spacing）⇒ 字帶左右到邊。

## 五、動畫（3 組 keyframes）

| keyframes | 內容 | 掛在 |
|---|---|---|
| `bc-lineup-band-slide` | `to { translate: -500% }`、25s linear infinite | `__item` |
| `bc-lineup-band-roll-front` | 0%→33% 由 `0 0` 到 `0 -100%`，66% 後停在盒外 | `__word` |
| `bc-lineup-band-roll-back` | 0%→33% 由 `0 100%` 到 `0 0`，之後不動 | `__word.is-back` |

- 波浪感：`nth-child(5n+1…5n+5)` 依序 `animation-delay: .25/.5/.75/1/1.25s`
  （以 **5 個 item 為一輪** 遞增，與橫移 `-500%` 對齊 ⇒ 循環無縫）。
- 播放控制：預設 `animation-play-state: paused`，root 有 `.is-running` 才 `running`。
- `prefers-reduced-motion: reduce` ⇒ `animation: none`（front 靜止顯示、back 停在盒外＝只看到一行字）。

## 六、腳本（`bc-lineup.js` → `setupBand()`）

- `IntersectionObserver`（`rootMargin:'200px 0px'`）：進視口 `add('is-running')`、離開移除 ⇒
  使用者停在頁面上方時，下方 10 個 item 不會空轉。
- 減少動態偏好 ⇒ 不加 class；沒有 `IntersectionObserver` ⇒ 直接加 class 長跑。
- 字帶在 `[data-bc-lineup]` 內，但**與雙卡的 hover／影片邏輯無關** ⇒ 在 `init()` 獨立呼叫，
  不受 `setup()` 的 `links.length` 早退影響。

## 七、地雷

1. **無縫前提：所有 item 等寬＋總數為 5 的倍數。** 橫移距離是「每個 item 自己寬度的 -500%」；
   只改某一個 item 的文案／膠囊尺寸就會在接縫處跳格。
2. **item 數不能少於 5×2**：要鋪滿視窗又接得回原點（5×單 item 寬恆大於視窗寬）。
3. `pointer-events: none` ＋ `user-select: none`：純裝飾，不要為了「可點」拿掉（使用者指示）。
4. 版號：改 `bc-lineup.css`／`bc-lineup.js` 都要升 `?v=`（WhiteNoise 快取 1 年），
   本模組 2026-12-11＝CSS `?v=20261211b`（補字／膠囊光學置中）＋ JS `?v=20261211a`。
5. `lineup_05.jpg` 已列 `.gitignore`（頁面用的是轉檔後的 `.webp`）；補新圖請一併轉 webp。
6. **垂直對齊不要用「移動膠囊」或 `margin-top` 亂猜**：字形造成的偏移是固定的 `0.12em`，
   已在 `.__word` 用 `position:relative; top:.12em` 補正；換字型／改 `line-height` 要重新量
   （量法：canvas `measureText()` 取 `actualBoundingBoxAscent/Descent` 與 `fontBoundingBox*`
   推算字墨跡中心，比對膠囊中心）。

## 八、驗收

- `python3 manage.py check` 0 issue。
- 1920／1440／1200／1024／768／430／390／320：條帶寬＝視窗寬、無橫向溢出、item 10 個、
  5 張圖載入、字級與膠囊尺寸符合上表、動畫在跑（`translate` 有變化）、離開視口 `paused`、
  console error 0、`/about/` 不受影響。
- 垂直對齊：暫停動畫（注入 `animation:none;translate:none`）後量「字墨跡中心 − 膠囊中心」，
  8 個斷點皆 |Δ| ≤ 1px（補 `top:.12em` 前為 −6.5 ~ −15.5px）。
