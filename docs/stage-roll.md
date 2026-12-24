# 首頁品牌舞台跑馬燈 `.bc-roll`（純 CSS 走馬燈）

> 2026-12-24（使用者指示）：「跑馬燈改為簡單的走馬燈動畫」，位置／文字樣式／裁切視窗沿用舊值，
> 文字 `BETWEEN` → `COFFEE & ROASTERY`。**範圍只有首頁 hero**。

## 一、現況（只有 3 個檔）

| 檔案 | 內容 |
|---|---|
| `templates/betweencoffee_delivery/partials/bc_brand_stage_hero.html` | markup：`#bc-stage-marquee` 內的 `.bc-roll`（2 個相同字串的 `span`） |
| `static/css/bc-brand-stage.css`（檔尾 `.bc-roll` 段） | 樣式＋`@keyframes bcRoll`（位移 `-50%`） |
| `templates/betweencoffee_delivery/{index,about}.html` | `bc-brand-stage.css?v=20261224a` |

```html
<div class="bc-roll" aria-hidden="true">
  <div class="bc-roll__track">
    <span class="bc-roll__item">COFFEE &amp; ROASTERY&nbsp;×4（含尾端 &nbsp;）</span>
    <span class="bc-roll__item">（同上，第二段）</span>
  </div>
</div>
```

CSS 重點：`.bc-roll{overflow:hidden;width:100%;padding-block:2rem;font:22px/1 Mogra;letter-spacing:-.5px;color:#fff;white-space:nowrap}`
`__track{display:flex;width:max-content;animation:bcRoll 21s linear infinite}`、
`__item{padding-block:.1rem}`；≤767.98px 縮成 `14px` / `.75rem` / `.05rem`；`prefers-reduced-motion` 停動畫。

## 二、為什麼「簡單」而且無縫

- 舊版：`.scroller-box > .scroller > ul.tag-list.scroller__inner`＋2 個 **1108px 定寬** `li`（各塞 12 次
  `BETWEEN`）→ `main.js` 再複製成 4 個 `li` → CSS `scroll` 60s 位移 `calc(-50% - .1rem)`（`-0.1rem` 是
  為了吃掉 1px gap）。
- 新版：track 內**兩段內容完全相同** ⇒ 位移 `-50%`（＝一段寬）時畫面與起點一模一樣 → 無縫、不需要 `ul>li`、
  不需要 JS、不需要定寬。
- 一段 = 4 個字串（4×196.22 = **784.88px**）：`COFFEE & ROASTERY` 190.73px ＋ 空格/`&nbsp;` 5.49px
  （Mogra 22px、letter-spacing -0.5px 實測）。這寬度要 ≥ 視窗（≤1905 時最寬 445px），改字時要重算。

## 三、與舊版等價的數值（改動前實測，勿隨意改）

| 項目 | 值 | 說明 |
|---|---|---|
| 裁切視窗 | 336.25×89.19 @1440；173.16×37.44 @390 | `.bc-roll` 盒＝舊 `.scroller-box` 逐值相同（x/y 也相同） |
| 高度組成 | `padding-block 2rem`＋item `padding-block .1rem`＋22px | 32+1.6+22+1.6+32 = 89.2 ≈ 舊 89.19（舊 `.tag-list li` 也是 `.1rem`） |
| 字 | Mogra 22px／line-height 1／letter-spacing -.5px／#fff | 舊 `.scroller-box`＋`.tag-list li` 的值 |
| 速度 | 21s 走 784.88px ≈ 37px/s | 舊 60s 走 2217.5px ≈ 37px/s（@390 兩者皆 ≈23px/s） |
| 位置 | `#bc-stage-marquee` 的 `grid-area:5/3/6/5`（≤991px `5/1/6/4`） | 未動 `.bc-stage-marquee` |

## 四、怎麼改（3 步）

1. **換文字**：改 partial 內兩個 `span` 的字串（兩段必須一模一樣，`&nbsp;` 保留、尾端要有一個 `&nbsp;`）。
2. **改速度**：`#bc-brand-stage .bc-roll__track` 的 `21s` ＝ 一段寬 ÷ 目標 px/s；換字後重算。
3. **改密度**：一段的字串數（現 4）；條件＝一段寬 ≥ 視窗寬（視窗 ＝ grid 2 欄，≈23.3vw）。

## 五、踩雷

- **reset**：`bc-brand-stage.css` L112 `#bc-brand-stage div,span,…{margin:0;padding:0}`（1,0,1）會蓋掉
  `.bc-roll*` 的 padding（0,1,0）⇒ 一律寫 `#bc-brand-stage .bc-roll…`（比照舊 `.scroller__inner`）。
- **span 尾端空白會被吃掉**（flex item ＝ block container）⇒ 接縫少一格字距；用 `&nbsp;`。
- 兩段字串**必須等寬**，否則 `-50%` 會錯位（跳格）。
- `aria-hidden="true"`：字串在畫面上重複 8 次，對讀屏器只是雜訊。

## 六、範圍／未動

- **about 頁真頁尾**（`partials/bc_brand_stage.html`）與 **`base.html` ftco 頁尾**仍是舊 `.scroller-box`
  ＋`BETWEEN`（共用 `style-utilities.css`／`main.js`）；`bc-brand-stage.css` 內舊的
  `#bc-brand-stage .scroller*` 補償規則保留給 about 用，不要刪。
- 首頁已無 `.scroller-box`／`.scroller`（`main.js` 的 scroller 初始化在首頁成為 no-op）。

## 七、驗證

- `docs/verify/cdp_verify_footer_scroller.py`：**J1–J10 已改寫**（存在 `.bc-roll` 且無舊 `.scroller-box`／
  `bcRoll 21s linear`／2 個 item 且 track＝2×item／padding-block・overflow・字級・font・item padding・
  flex-wrap 與 ftco 基準同值／文字 `COFFEE & ROASTERY` 每段 4 次且無 `BETWEEN`）；H（/coffee_menu/）、
  J19（/about/）為舊結構守門，不受影響。
- 實測（CDP 1440／390）：盒座標與舊值完全相同、動畫 `currentTime` 前進、transform 由 -274.749 →
  -330.819（56px/1.5s）、`documentElement.scrollWidth` 無橫向溢出、console 0 error。
