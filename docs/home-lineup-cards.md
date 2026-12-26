# 首頁推薦雙卡 `.bc-lineup__link`（標題下方手繪墨線）

> 2026-12-26 建立。位置＝`<aside class="bc-lineup">` 內 `.bc-lineup__list` 的兩張卡
> （COFFEE／BEANS）。本頁只記 **`.bc-lineup-page__title` 下方的手繪墨線**；
> 卡片其餘（背景影片、`--bg-cup-*`、clip、label）見 `bc-lineup.css` 註解。

## 一、來源

- 參考站：beevrac.fr 導覽列的 `svg.menu-highlight-svg`（手繪麥克筆 wobbly 筆觸）。
  原站：`<span style="position:relative">文字<svg class="menu-highlight-svg" style="position:absolute;
  left:0;top:2px;width:100%;height:100%;pointer-events:none;z-index:-1">`，`viewBox` 寬度由 JS
  量到的文字寬度寫入 ⇒ 墨線寬度跟著文字長度（2026-12-26 使用者選「A：照抄該 path 的筆觸」）。
- 本專案 **純 CSS 移植**：path `d` 原文照抄、`viewBox="0 0 160.875 18"` 固定，不量測、無 JS。

## 二、檔案

| 用途 | 檔案 |
|---|---|
| markup | `templates/betweencoffee_delivery/partials/bc_lineup_card_ink.html`（兩卡各 `{% include %}` 一次） |
| 帶入點 | `index.html`：`.bc-lineup-page__title > .bc-lineup-page__title-stack >（`__title-text`＋include） |
| 樣式 | `static/css/bc-lineup.css` 的 `.bc-lineup-page__title-stack`／`.bc-lineup-page__title-ink` |
| 版號 | `bc-lineup.css?v=20261226b`（只動 CSS ⇒ `bc-lineup.js?v=` 不變） |

## 三、關鍵數值

| 項目 | 值 | 備註 |
|---|---|---|
| svg | `viewBox 0 0 160.875 18`、`preserveAspectRatio="none"`、`aria-hidden`、`focusable="false"` | `none` 才會水平拉伸；預設 `xMidYMid meet` 會置中不跟字 |
| path | `stroke="currentColor"`、`stroke-width=5`、`linecap/linejoin=round`、`fill=none` | 墨跡只佔 viewBox 下方（含筆頭約 5.7~18.3／18） |
| 父層 `.bc-lineup-page__title-stack` | `position:relative; display:inline-block` | 寬度收縮到文字寬（svg 絕對定位、不撐開父層） |
| `.bc-lineup-page__title-ink` | `position:absolute; left:0; top:calc(100% - 0.25em); width:100%; height:0.2em; overflow:visible; pointer-events:none` | 不佔流內高度 ⇒ 標題／clip／label 位置不變 |
| 垂直定位 | League Gothic、`line-height:1.2` ⇒ baseline 距行盒底 **0.24em**（@68px 16.6px） | `top` 因此為 `100% - 0.25em` ⇒ 字底到墨線視覺上緣 **0.06em** |
| 粗細 | `stroke-width 5` × 垂直縮放（@1440 sy .755 ⇒ ~3.8px；@390 ~2.2px） | 要更粗：`height` 0.2em → 0.26em（等比，記得同步調 `top`） |
| 顏色 | `currentColor` ⇒ 隨標題（平常白、PC hover `#fff`） | 要品牌金：`.bc-lineup-page__title-ink{color:var(--bc-gold)}` |

## 四、驗證（2026-12-26 Playwright @localhost:8081）

| 檢查 | @1440×900 | @390×844 |
|---|---|---|
| 墨線寬＝文字寬（Coffee／Beans） | 134.1／123.4 px（差 0） | 76.9／70.8 px（差 0） |
| 字底→墨線上緣 | 3.9px（0.057em） | 2.5px（0.065em） |
| 標題盒 `titleBottom`／`clip` top | 109.8／171.8（未重疊） | 67.3／78（**餘裕僅 10.7px**，未重疊） |
| 標題盒高／label top | 81.6／399.5（改動前後相同） | 46.8／191.3（相同） |
| hover `is-hover-active` | 墨線轉白、寬仍等於文字寬 | — |
| hover `is-hover-inactive` | 父層 `scale(.666)` ⇒ 墨線同步縮小（寬比 1.000） | — |
| 橫向溢出／console error | 0／0 | 0／0 |

## 五、地雷

- **不可**把 `preserveAspectRatio` 留預設，也不可改回流內元素：流內會把手機的 10.7px 餘裕吃光、壓到 clip。
- 量 baseline 的探針要插在 `.bc-lineup-page__title-stack` 內；插在 `.bc-lineup-page__title` 直屬層會被
  flex 置中，量到盒中心（差 0.35em）。換字型／改 `line-height` 要重量這個 0.24em。
- `.bc-lineup-page__title-ink` 的高度用 `em`（隨標題字級：40／80 spacing），別寫 px。
- 改完 `bc-lineup.css` 必升 `index.html` 的 `?v=`（WhiteNoise 快取 1 年）。
