# 首頁「推薦雙卡」改名 `bc-lineup` ＋ 標題右側插畫（2026-11-22 完成）

> 2026-11-22 自 `task_progress.md` 封存（僅為控制該檔大小）。內容為當初完整記錄。

**首頁「推薦雙卡」改名 `bc-lineup` ＋ 標題右側插畫 — 2026-11-22 完成（本地驗證，待部署）**

- 使用者指示：「修改 index.html, .bc-recommended-pages ① 重新命名 .bc-recommended-pages css，名稱改為 `bc-lineup`
  ② 新增 `static/images/takeaway_cup.png`，位於 `.recommended-page__title-text` 'COFFEE' 文字右側
  ③ 新增 `static/images/search_img03.png`，位於 'BEANS' 文字右側」。
- ① 改名（`git mv` ＋ 一對一 sed，數值／動畫／斷點全未動）：
  檔案 `bc-recommended-pages.css/js` → **`bc-lineup.css/js`**；`.bc-recommended-pages` → **`.bc-lineup`**、
  `.bc-recommended-pages__list` → `.bc-lineup__list`、`.recommended-pages__link` → `.bc-lineup__link`、
  `.recommended-page__*` → **`.bc-lineup-page__*`**；data `data-bc-recommended-pages` → `data-bc-lineup`、
  `data-rp-ready` → `data-lineup-ready`；CSS 變數 `--rp-ease-*` → `--lineup-ease-*`。
  JS 的 `ROOT_SELECTOR/LINK_SELECTOR/VIDEO_SELECTOR` 同步改（hover 實測仍切 `is-hover-active/inactive`）。
- ②③ 插畫：在 `.bc-lineup-page__title`（flex + gap .22em）內、`.bc-lineup-page__title-text` 之後新增
  `<img class="bc-lineup-page__title-img" src="{% static 'images/takeaway_cup.png' %}" …>`／`search_img03.png`。
  兩張素材同為 351×459（透明底＋黑墨線），卡片是深色 ⇒ CSS `filter: invert(1)` 反相成白線稿（與中央 clip
  白線稿一致）。高度寫 em 隨標題字級：**手機 0.9em**（390→22.8px）、**≥64rem 0.78em**（1440→40.6px）；
  寬度 auto、`flex-shrink:0`、`alt=""`、`loading="lazy"`。插畫在 `<p>` 內 ⇒ hover inactive 的 scale(.666)
  會連插畫一起縮（實測 40.55→27.0px）。
- 版號：`index.html` `bc-lineup.css?v=20261114b`→**`20261122a`**、`bc-lineup.js?v=20261025a`→**`20261122a`**。
- **同日追加（使用者指示「takeaway_cup.png / search_img03.png 放大 30%」）**：`.bc-lineup-page__title-img`
  高度 ×1.3 —— 手機 `0.9em`→**`1.17em`**、≥64rem `0.78em`→**`1.014em`**；`index.html` 版號再升
  **`20261122b`**。實測（CDP）：1440 40.55→**52.72**、1024 28.83→**37.48**、768 44.92→**58.41**、
  390 22.81→**29.66**（正好 ×1.3）；標題高度（62.39／44.38／59.91／30.41）與卡片尺寸全部未變
  ⇒ 沒撐高卡片、沒推歪 label；`img_vs_clip` 仍 111／79／54／27px，未撞中央 clip；0 溢位、0 console error。
  截圖覆蓋 `_shot/lineup_view_{1440,1024,768,390}.png`。
- **同日晚間再追加（指示「再放大 20%」＋「和文字水平對齊」）**：高度 `1.17em`→**`1.404em`**、
  `1.014em`→**`1.2168em`**（×1.2）；並加 `transform: translateY(-0.144em)` 讓「插畫墨線中心」
  對上「文字墨線中心」（flex 置中會偏低 2~5px，因原圖上下留白不對稱：杯墨線自 3.3%、豆子自 7.4% 起）。
  量測方式：canvas `TextMetrics` 取文字墨線＋zero-size inline-block 取基線、`<img>` 畫到 offscreen
  canvas 掃 alpha 取墨線上下緣。實測（`/tmp/cdp_align.py`）：圖高 1440 **63.27**、1024 **44.98**、
  768 **70.08**、390 **35.58**（殘差 diff ≤**1.03px**，八筆中六筆 <0.4px）；標題盒高＝圖高但
  `clip_top_in_link`（202／143.92／152.67／78.02）與卡片高（540／384／460.8／234）**完全未變**
  ⇒ clip 為獨立定位、放大不會推動版面；`img_vs_clip` 113.22／80.51／50.39／25.59 仍無碰撞；
  0 溢位、7 筆 `loadingFailed` 全為既有背景影片 `Media ERR_ABORTED`、hover 時 inactive 卡插畫
  同步縮為 42.13px。**版號：`bc-lineup.css?v=20261122b`→`20261122c`。**
- 實測（CDP 1440／1024／768／390）：`.bc-lineup` 存在、舊 class 節點 0、`data-lineup-ready=1`、2 張卡
  img 載入成功且落在卡內、`scrollWidth−innerWidth ≤ 0`、標題高度與卡片尺寸（1440 682.5×540）未變、
  console／404 0（僅 `Media ERR_ABORTED`＝背景影片的既有中止）。截圖 `_shot/lineup_view_{1440,1024,768,390}.png`、
  卡片高度 hover 態 `_shot/lineup_view_hover_1440.png`。`manage.py check` 0 issue、`docs_size_check.py` 通過。
- 其他同步更新的註解／文件：`index.html` 模組說明、`about.html`（僅註解提及位置）、`bc-hero-description.css`
  ／`bc-who.css`／`bc-gt-mv.css` 註解、`.clinerules/project-core.md` 檔案表、本檔與 memory bank 04／05。
