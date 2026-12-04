---
name: bc-scroll-sticky-module
description: 製作或調整「跟著捲動變化」的 Between Coffee 模組：sticky pin、捲動進度變數、視差、pin 住的畫面換位、clip-path 揭幕、300svh 長捲動、SCROLL 提示。當使用者說「捲到某段才換畫面」「做一個 sticky 區塊」「加視差」「跟著捲動放大／淡出／換位」時使用。
---

# 捲動／sticky 模組開發流程

## 1. 先挑一個最像的現成模組照抄（不要從零寫）
| 需求 | 參考檔 |
|---|---|
| 長捲動＋sticky pin＋元素換位 | `static/js/bc-shop-footer.js`（300svh、`--bc-sf-p`） |
| 多層視差＋定時換圖 | `static/js/bc-mask-hero.js`（`--bmh-p`、7s 換圖） |
| clip-path 膠囊→滿版、逐幀逼近 | `static/js/bc-home-service.js`（註解最完整，含原站數值） |
| hero 背景照片視差（兩層 scrub） | `docs/home-photoarea.md` ＋ `static/js/bc-photoarea.js` |
| 首屏 sticky 影片＋輪播 | `docs/about-sticky-mv.md` |

## 2. 標準結構（本站一律這樣做）
- CSS：外層 `height: 300svh`（或 100svh × N）＋內層 `position: sticky; top: 0; height: 100svh`。
  **不用 GSAP / ScrollTrigger / Lenis pin**（本站沒有也不想為一區塊引入）。
- 進度變數：`--bc-<縮寫>-p`（既有：`--bc-sf-p`、`--bmh-p`、`--bc-cb-p`、`--bc-sc-p`），
  由 JS 寫在宿主元素上，CSS 用 `calc()` 消費；0→1 代表整段捲動進度。
- JS：`requestAnimationFrame` ＋ `getBoundingClientRect()` 算進度；
  **只在捲動中且值還在變時才跑，收斂就停**（省電、手機不卡）。
- 量測一律用 `getBoundingClientRect`，不綁頁面位置 → 換頁掛載不需改邏輯。

## 3. 必測項目
- 手機（≤767）與桌面（≥1200）各捲一次：換位點、黏著高度、100svh 在 iOS 網址列伸縮時不跳動
- `prefers-reduced-motion: reduce` 時只保留靜態版面
- console 無 error；`python3 manage.py check` 0 issue；**升 `?v=YYYYMMDDx`**

## 4. 收尾
- 深知識寫 `docs/<主題>.md`（尺寸變數、格位、地雷、驗收清單）＋ `docs/INDEX.md` 加一行
- `python3 scripts/docs_size_check.py`

## 地雷
- 用 CSS sticky 取代 GSAP pin（避免 JS 高度計算與 resize 抖動）
- sticky 子元素若有 `overflow:hidden` 祖先會失效 → 逐層檢查祖先
- `transform` / `filter` 會建立新的 containing block，造成 `position:fixed` 子元素錯位
