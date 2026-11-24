# 2026-11-23 首頁三處微調：yama 主行／who 手繪 SVG 改第二主題色、`Hmmm...` 縮小

> 2026-11-23 從 `task_progress.md` 移出（控制 12K 預算）。三項使用者指示一次完成，都屬「只換顏色／只縮字級」的局部微調，
> 不新增樣式體系、不動 markup 結構。
> 前身：`docs/archive/task_progress_20261122_price_who_spacing_scaleref.md`（②的 11-22 版＝SVG 改品牌金）。

## 一、使用者指示（原文）

1. `bc-yama-deco` 的「按照之前落單?」文字顏色設定為**第二主題色**。
2. `who-content flx` 內全部 SVG 動畫效果顏色改為**第二主題色**。
3. `bc-gtmv__line` 文字「Hmmm...」**縮小**。

## 二、「第二主題色」的定義（單一來源）

`static/css/bc-components.css:612-613`（`:root`；同日再改色見第八節）：

```css
--bc-theme2-rgb: 217 124 18;
--bc-theme2: rgb(217 124 18);   /* #D97C12（2026-11-23 起） */
```

- 註解（`bc-components.css:601-611`）：`--bc-theme2-rgb` 給「需要透明度」時用
  （`rgb(var(--bc-theme2-rgb) / .3)`），`--bc-theme2` 是慣用寫法；2026-10-08 曾用此色、同日被品牌金
  `--bc-gold` 取代，**定義刻意保留** ⇒ 要換回第二主題色直接 `var(--bc-theme2)`，不必重新定義。
- `base.html` 早於頁面 `extra_css` 載入 `bc-components.css` ⇒ 首頁三個模組都吃得到這個變數。

## 三、① yama 圓球主行（`bc-yama-header.css`）

| 項目 | 內容 |
|---|---|
| 選擇器 | `.bc-yama .tax-nav a p > span:first-child`（＝「按照之前落單?」；登入後同一個 span 顯示「登入補充咖啡因!」） |
| 改動 | `color: #ba833a` → `color: var(--bc-theme2)` |
| 位置 | `bc-yama-header.css:216`（≥769 桌機／平板層）、`:337`（≤768 手機層） |
| 為何兩處都要改 | 兩層各自寫死顏色（11-14 桌機球底改近黑 `#131211` 時同步寫入 `#ba833a`），沒有共用變數 |
| 未動 | `.… span:first-child em`（`:234`／`:347` 白字底線）、tagline 白、`-5` 品牌金、圓球底色／deco 尺寸 |

- 其它三處 `.tax-nav a p > span:first-child`（`:470` 平板 744–1199.98、`:522` ≤430）**只覆寫 `font-size`／
  `margin-block`**，顏色由上面兩條繼承 ⇒ 全部斷點都是第二主題色，無需再改。
- 對比：`#FCFF4B` on 球底 `#131211` ≈ **15.6:1**（原金 `#ba833a` 為 7.27:1）⇒ 可讀性提升。
- 歷史（檔頭 `:28-32` 已記錄）：2026-09-06 前近黑 `#131211` → 09-21 第二主題色 → 10-08 品牌金 → 11-14 桌機改回
  `#ba833a` 與手機同值 → **11-23 回到第二主題色**。

## 四、② who 手繪 SVG（`bc-who.css`）

| 項目 | 內容 |
|---|---|
| 選擇器 | `.bc-who-section .who-content .who-circle-svg`／`.wwa-members-svg`／`.who-arrow-svg`（`:391-394`） |
| 改動 | `color: var(--bc-gold)` → `color: var(--bc-theme2)`；範圍由 `.who-content-text` **上移到容器 `.who-content`**（＝指示中的「who-content flx」） |
| markup | 未改。3 支 SVG 的可見 `<path>` 早於 11-22 就是 `fill="currentColor"`（`index.html` 內的 `who-circle-svg` 執著圓圈／`wwa-members-svg` 有溫度緞帶／`who-arrow-svg` 腦力箭頭） |
| 未動 | `mask`／`clipPath` 內的 `black`／`white`、`g opacity .75`、`.capabilities` 區塊仍留原 `#bfff00`（指示只針對 who 區） |

- 為何用 `currentColor` 而不是在 CSS 直接寫 `fill`：8 位 hex／CSS 變數在 presentation attribute 裡吃不到變數，
  `currentColor` 才能由 CSS 統一給色 ⇒ 日後換色只改 `--bc-theme2`（或容器 `color`）。
- 上移到 `.who-content` 後，容器內**日後新增**的手繪 SVG 也會自動吃色，不必再補選擇器。

## 五、③ `Hmmm...` 字級（`bc-gt-mv.css`）

| 項目 | 內容 |
|---|---|
| 變數 | `.bc-gtmv__text` 的 `--gt-fs-scale`（`:148`）：`0.68` → **`0.60`** |
| 字級公式 | `font-size: calc(var(--gt-fs-scale) * clamp(1.25rem, 10.0694444vw, 24.1666667rem))`（原站 `_text-ja-heading-mxl` @1440 = 145px ⇒ 「文字比照片欄窄」的關係靠這一個變數維持） |
| 只改一處的理由 | 其餘 em 值（切片裁切、`translateY` 位移、對齊補正、`line-height 94%`）全部是 em ⇒ 自動等比跟上 |
| 未改 | 字體仍是 Mogra（2026-11-18 換）、`letter-spacing: 0`、照片欄 `293:380` 比例 |

## 六、版號（WhiteNoise 快取 1 年 ⇒ 必須升）

| 檔案 | 舊 → 新 | 引用位置 |
|---|---|---|
| `static/css/bc-yama-header.css` | `20261114b` → `20261123a` | `index.html:1146` |
| `static/css/bc-who.css` | `20261122a` → `20261123a` | `index.html:1127` |
| `static/css/bc-gt-mv.css` | `20261118a` → `20261123a` | `partials/bc_gt_mv.html:38` |

## 七、實測（本機 `runserver 8082`，Playwright／CDP）

| 斷點 | yama 主行 `color` | 3 支 SVG `color`／`fill` | `.bc-gtmv__line` 字級 | 行數 | `.bc-gtmv` 高 | `overflowX` |
|---|---|---|---|---|---|---|
| 1440 | `rgb(252, 255, 75)` | `rgb(252, 255, 75)` ×3 | **87px**（382×82） | 1 | 360 | 0 |
| 1024 | `rgb(252, 255, 75)` | `rgb(252, 255, 75)` ×3 | **61.8667px**（272×58） | 1 | 251 | 0 |
| 390 | `rgb(252, 255, 75)` | `rgb(252, 255, 75)` ×3 | **23.5625px**（350×22） | 1 | 280 | 0 |

- 「字縮小但版面不動」的驗證：在 1440 把 `--gt-fs-scale` 依序改成 `0.68`／`0.80` 再量，`.bc-gtmv` 與
  `.bc-gtmv__row` 高度**都是 360**（照片欄 `293:380` 才是高度來源）⇒ 只縮字、照片位置與模組總高不變；
  改回 `0.60` 後 `.bc-gtmv__line` 回到 87px。
- `.who-content` 內 SVG 總數＝3（與 `.who-content-text` 內相同），皆吃到第二主題色；遮罩內的 `none` fill 不受影響。
- console：0 error（整頁載入）。`documentElement.scrollWidth − innerWidth = 0`。
- `python3 manage.py check` → 0 issue（本輪只改 CSS／模板註解，無 migration）。

## 八、同日追加：色值改 `#D97C12`（使用者指示「將第二主題色改為 #d97c12」）

- 只改**單一來源** `static/css/bc-components.css:612-613`（`:root`）：
  `--bc-theme2-rgb: 252 255 75` → `217 124 18`、`--bc-theme2: rgb(252 255 75)` → `rgb(217 124 18)`
  （＝`#D97C12`）。`bc-yama-header.css`／`bc-who.css` **一行都不用改**（兩支都 `var()` 取用）。
- 版號：`bc-components.css` `?v=20261122b` → **`20261123a`**（`base.html:50`，註解同步補一行）；
  另三支模組 CSS 沿用同日 `20261123a`，不必再升。
- 對比（WCAG 相對亮度實算）：`#D97C12` 對 yama 球底 `#131211` ＝ **6.10:1**（AA 內文 4.5:1 通過）、
  對頁面底 `#0e0e0e` ＝ 6.29:1；對白底僅 3.07:1 ⇒ 不可當白底上的文字色（目前無此用法）。
  舊值 `#FCFF4B` 對 `#131211` 實算為 17.41:1（本文前面寫「約 15.6:1」是估值，以實算為準）。
- 影響範圍：全站只有這兩處 `var(--bc-theme2)` 引用；`static/` 內除 `test_login_page.html`（獨立測試頁、
  硬編碼 `#fcff4b`，未動）外沒有其他寫死值或 fallback。
- 實測（CDP，登入後狀態）：1440／1024／390 三端 `.bc-yama .tax-nav a p > span:first-child` 與 3 支 who SVG 的
  `color`、可見 `<path>` 的 computed `fill` **全部 `rgb(217, 124, 18)`**；yama 球底仍 `rgb(19, 18, 17)`（#131211）；
  `overflowX 0`、console 0 error、`python3 manage.py check` 0 issue。
- 截圖：本輪以 CDP computed style 數值作準（截圖只落在 MCP 暫存目錄，未寫入 `_shot/`，故不留檔名）。

---

## 2026-11-23 三處微調（自 task_progress.md 移入）

- ① `bc-yama-header.css` `.bc-yama .tax-nav a p > span:first-child`（「按照之前落單?」；登入後同一個 span）
  `#ba833a` → `var(--bc-theme2)`，**≥769（`:216`）與 ≤768（`:337`）兩條都改**（其它斷點只覆寫字級，顏色繼承）。
  ② `bc-who.css` 手繪 SVG 上色選擇器由 `.who-content-text` **上移到 `.who-content`**、色改 `var(--bc-theme2)`
  （3 支：`who-circle-svg`／`wwa-members-svg`／`who-arrow-svg`，markup 本來就是 `fill="currentColor"`）。
  ③ `bc-gt-mv.css` `--gt-fs-scale` 0.68 → **0.60**（`Hmmm...` @1440 98.6→87px；只改這一個變數，其餘 em 值自動等比）。
- 版號：`bc-yama-header.css` `20261114b`→`20261123a`、`bc-who.css` `20261122a`→`20261123a`、
  `bc-gt-mv.css` `20261118a`→`20261123a`、`bc-components.css` `20261122b`→`20261123a`
  （`index.html:1146`／`index.html:1127`／`partials/bc_gt_mv.html:38`／`base.html:50`）。
- 實測（1440／1024／390）：三處色值皆 `rgb(217, 124, 18)`（改色後複驗；yama 球底仍 #131211）；
  `Hmmm...` 87／61.8667／23.5625px 皆 1 行；`.bc-gtmv` 高 360／251／280，且在 1440 把 scale 改 0.68／0.80
  高度仍 360 ⇒ 只縮字、照片位置不變；`overflowX 0`、console 0 error、`manage.py check` 0 issue。
