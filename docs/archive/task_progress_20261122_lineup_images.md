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

## 2026-11-23｜第三度「再放大 30%」＋維持與文字水平對齊

- 指示：「修改 index.html，`takeaway_cup.png` 和 `search_img03.png` 再放大 30% 和文字水平對齊」
  （markup 實際在 `templates/betweencoffee_delivery/index.html` 的 `[2b]` 模組，樣式在 `bc-lineup.css`）。
- CSS：`height` 手機 `1.404em → 1.8252em`、`≥64rem` `1.2168em → 1.58184em`（皆 ×1.3）。
- **新增 `margin-block` 負值**（手機 `-0.3126em`／pc `-0.19092em` = −(1.2em − 插畫高)/2）：
  插畫已比文字行高（1.2em）高，不抵銷會把 `.bc-lineup-page__title` 撐高 ⇒ 文字被推下移（pc 約 8.8px）；
  負 margin 讓 flex 外框仍等於行高 ⇒ 文字位置不動，插畫只在上下對稱外擴。
- 對齊：`translateY(-0.144em)` 不動（放大後墨線中心偏移只增加 cup 1.31%／bean 2.29% × 0.37em ≈ 0.2~0.4px）。
- 實測（Playwright／Chromium dpr1，本機 `runserver 8082`）：圖高 1440 **82.25**、1024 **58.48**、
  768 **91.11**、390 **46.27**（＝前一版 63.27／44.98／70.08／35.58 × 1.3），寬 62.89／44.72／69.67／35.38。
  標題盒高 62.41／44.39／59.92／30.42＝1.2 × 字級 ⇒ **未長高**；文字-插畫墨線中心殘差
  +0.60／−0.60、+0.45／−0.48、+0.51／−0.09、−0.04／−0.58px（≤0.6px）。
  插畫頂距卡片頂 15.59／11.38／16.61／8.93px、距中央 clip 104.16／74.06／44.95／22.82px
  ⇒ 不裁切、不撞 clip；`overflowX=0`、console 0 error；hover inactive 卡插畫 82.25→**54.78px**（×0.666）。
- 版號：`bc-lineup.css?v=20261122c`→**`20261123a`**；`manage.py check` 0 issue、`docs_size_check.py` 通過。

## 2026-11-23｜`takeaway_cup.png` 放大 80% 並移入膠囊右下角（A 案：只露上緣 30%）

- 指示：「修改 index.html bc-lineup：將 takeaway_cup.png 放大 80%，移至 `bc-lineup-page__clip`
  容器框，位置在右下角顯示裁切效果（從頂部算起佔顯示高度的 30%）」。規格二義（杯子貼角落只露上緣／整杯
  高＝膠囊 30%／右上角往下裁／整杯被邊界裁切），實作前以選項確認 ⇒ 使用者選 **A：貼右下角、只露出
  杯子上緣 30%（杯子 1.8× 放大，下方 70% 被裁掉）**。
- Markup（`templates/betweencoffee_delivery/index.html`）：COFFEE 卡 `.bc-lineup-page__title` 內移除
  `takeaway_cup.png`（只剩 `.bc-lineup-page__title-text`）；`.bc-lineup-page__clip` 內在 APNG 之後加
  `<img class="bc-lineup-page__clip-cup" src="images/takeaway_cup.png">`。**BEANS 卡的 `search_img03.png`
  不動**（`.bc-lineup-page__title-img` 規則保留給它，1.58184em／1.8252em 與負 margin 皆未改）。
- CSS（`static/css/bc-lineup.css`）：
  - `.bc-lineup-page__clip` 新增 `--clip-cup-h`：mobile `85.42 spacing`（＝1.8252em × 標題 26 spacing
    × 1.8）、`≥64rem` `148.06 spacing`（＝1.58184em × 52 spacing × 1.8）。不用 em ⇒ 此處 font-size
    是卡片繼承值，與標題字級無關。
  - `.bc-lineup-page__clip .bc-lineup-page__clip-cup`（特異度 0,2,0，需壓過 `.bc-lineup-page__clip img`
    的 0,1,1，否則寬高被設成 100%）：`height: var(--clip-cup-h)`、`width: auto`（依 351:459）、
    `bottom: calc(var(--clip-cup-h) * -0.7)`、`clip-path: inset(0 0 70% 0)`、`filter: invert(1)`、
    `right: 26.3314%` ＋ `transition: right .8s cubic-bezier(.76,0,.24,1)`；
    `.bc-lineup__link.is-hover-active .bc-lineup-page__clip-cup{right:0}`。
  - 為何不用固定 `right:0`：預設膠囊 clip-path 只露中央 240/507 的 stadium，容器框右緣在可見範圍外
    ⇒ 杯子會完全看不到。改成「黏著可見膠囊右緣（26.3314% ↔ 0）」後 idle／hover 都看得到，且與
    clip-path 同 duration/easing ⇒ 展開時杯子不會相對滑動。
- 實測（Playwright／Chromium dpr1，本機 `runserver 8082 --noreload`）：1440 杯 **113.2×148.05**、
  可見帶 **44.4px（膠囊 166 的 26.8%）**、`right` 0、杯右緣＝膠囊右緣；1024 區間 768 **125.4×164**／
  帶 49.2px（28.8%）；390 **63.7×83.28**／帶 25px。idle 與 hover 截圖皆可見杯子（右下角被膠囊右端
  半圓修掉一角＝裁切效果）；`overflowX=0`、console 0 error、標題盒高與卡片尺寸未變。
- 版號：`bc-lineup.css?v=20261123a` → **`20261123b`**（同檔同日第二次改動換字母）。
  `manage.py check` 0 issue。

## 2026-11-23｜修正：杯子改放 `.bc-lineup-page__bg`（卡框），只露上緣 40%

- 使用者更正：「將 `takeaway_cup.png` 移至 `bc-lineup-page__bg` 容器框（**不是膠囊**），貼右下角，
  只露出杯子上緣 **40%**，下方 60% 被裁」。⇒ 上一版（放進 `.bc-lineup-page__clip`、30%）作廢，
  DOM／CSS 全部改以卡片背景框為基準；尺寸沿用「放大 80%」的定案值，不重算。
- HTML（`templates/betweencoffee_delivery/index.html`）：`<img class="bc-lineup-page__bg-cup">` 由
  `__clip` 移到 `__bg` 內（放在 `<video class="bc-lineup-page__bg-video">` 之後，才疊在影片上）；
  `__clip` 回到只有 APNG。`?v=` → **`20261123c`**，檔頭與 CSS 連結註解同步更新。
- CSS（`static/css/bc-lineup.css`）：
  - `--clip-cup-h` → **`--bg-cup-h`**，改定義在 `.bc-lineup-page__bg`（mobile `85.42 spacing`；
    ≥64rem 另立 `.bc-lineup-page__bg{--bg-cup-h:148.06 spacing}` 覆寫）。
  - 新增 `.bc-lineup-page__bg .bc-lineup-page__bg-cup`（0,2,0，需壓過 `.bc-lineup-page__bg img` 的 0,1,1）：
    `position:absolute; right:0; bottom: calc(var(--bg-cup-h) * -0.6); z-index:1; width:auto;
    height: var(--bg-cup-h); clip-path: inset(0 0 60% 0); filter: invert(1)`。
  - **移除** hover 期間 `right: 26.3314% → 0` 的追隨動畫（卡框不動，杯子不需跟著滑）。
  - ★ 副作用修正：`.bc-lineup-page__bg` 原本以容器做 `opacity:0`／`scale(1.2)`（hover 才淡入），
    杯子放進去會**平常完全看不到、hover 還會跟著放大**。故把這組動畫搬到
    `.bc-lineup-page__bg-video`（hover 選擇器同步改為 `... .bc-lineup-page__bg-video`），
    容器固定 `opacity:1`；`:hover` 的影片淡入＋`2s` zoom→1 與 `::after` 40% 黑遮罩動畫完全保留。
    杯子 `z-index:1` 疊在 `::after` 之上，hover 時線稿不會被壓暗（整層 `__bg` 仍是 `z-index:-1`，
    所以在標題／膠囊／底部標籤之下）。
- 實測（Playwright，`runserver 8082`，dpr1）：
  | 寬度 | 卡片 | 杯子 | 可見帶（40%） | 帶／卡高 | 右緣差 |
  |---|---|---|---|---|---|
  | 1440 | 690×540 | 113.2×148 | 59.2px | 11% | 0 |
  | 768 | 706.6×460.8 | 125.4×164 | 65.6px | 14.2% | 0 |
  | 390 | 358.8×234 | 63.7×83.3 | 33.3px | 14.2% | 0 |
  底部同樣貼齊（`bottom` 負值把 40% 帶推回卡框底邊）。idle：`bg` opacity 1／`video` opacity 0＋
  `scale(1.2)`、杯子 opacity 1 可見；hover：`video` 淡入、膠囊展開、底部文字右移（≥64rem）但杯子不動。
  `coffeeTitleImgs=0`／`beansTitleImgs=1`、`overflowX=0`、console 0 error。
- 已知取捨：≥64rem hover 時底部標籤文字右移，會與右下角杯子線稿在極右端略為重疊（文字在上、仍可讀）；
  若要避開可改 `--bg-cup-h` 或改貼 `right` 偏移。
- 排查備註：驗證時 768 截圖標題呈金色，是滑鼠停在卡片上觸發 Bootstrap `a:hover`（0,1,1）勝過
  `.bc-lineup__link{color:inherit}`（0,1,0）的既有行為，非本次改動造成。

## 2026-11-23｜第四度：杯子「再放大 80%」＋橫向只露左側 70%

- 使用者指示：「`takeaway_cup.png` 並再次放大 80%，採用相同方式裁切顯示，露出杯子上緣 40%，
  露出左側 70%」。⇒ 位置（`.bc-lineup-page__bg` 右下角）、垂直露 40% 的邏輯不動，只放大＋多一道水平裁切。
- CSS（`static/css/bc-lineup.css`）：
  - `--bg-cup-h`：mobile `85.42 → **153.756**`、pc `148.06 → **266.508**` spacing（＝再 ×1.8）。
    **宣告位置由 `.bc-lineup-page__bg` 上移到 `.bc-lineup__link`**（≥64rem 覆寫同樣改指 `.bc-lineup__link`），
    因為底部標籤（`._label`）是卡片的另一個子元素，要一起吃同一條變數。
  - `.bc-lineup-page__bg .bc-lineup-page__bg-cup`：`right: calc(var(--bg-cup-h) * -0.229412)`（新）、
    `clip-path: inset(0 30% 60% 0)`（原 `inset(0 0 60% 0)`）。
    橫向公式與垂直同一套思路：保留的左 70% 要**貼齊卡片右緣** ⇒ 右移 0.3×杯寬；
    杯寬 = 杯高 × 351/459 ⇒ 0.3 × 0.764706 = **0.229412**。右邊那 30% 同時落在卡框外，
    再由卡片 `overflow:hidden` 兜一層（兩者結果一致）。
  - 新增 `.bc-lineup__link--cup .bc-lineup-page__label { padding-right:
    calc(var(--bg-cup-h) * 0.535294 + var(--spacing) * 12) }`（僅 ≥64rem）。
    係數 0.535294 = 0.7 × 351/459 = 杯子可見寬度。
- HTML：COFFEE 卡 `<a>` 加修飾類別 `bc-lineup__link--cup`（BEANS 卡不加 ⇒ 標籤 padding 仍為 0）；
  `?v=` → **`20261123d`**（檔頭版號歷程、CSS 連結註解同步）。
- 為什麼需要 padding：卡片在 ≥64rem hover 會從 1/2 變 2/3 寬（690 → 920），底部標籤的
  `.__label-spacer` `flex-grow:1` 把文字推到右側。改動前（杯 148 高）文字尾巴只壓到杯緣一點；
  放大到 266.5 高後實測文字右緣 903 vs 杯子可見左緣 861.5（**重疊 41.5px**）⇒ 預留 154.66px
  後文字右緣 724.3、杯左緣 837.5，間距 **113px**。
- 實測（Playwright，`runserver 8082`，dpr1；杯子與可見帶皆已排除卡框外被裁部分）：
  | 寬度 | 卡片 | 杯子（實體） | 可見帶（上 40% × 左 70%） | 帶／卡高 | 右緣差 | 下緣差 |
  |---|---|---|---|---|---|---|
  | 1440 | 690×540（hover 920） | 203.8×266.5 | 106.6 × 142.6 | 19.7% | 0 | 0 |
  | 768 | 706.6×460.8 | 225.7×295.2 | 118.1 × 158.0 | 25.6% | 0 | 0 |
  | 390 | 358.8×234 | 114.6×149.9 | 60.0 × 80.2 | 25.6% | 0 | 0 |
  idle／hover 杯子都在（`cup` opacity 1、不隨 hover 縮放）；`overflowX=0`、console 0 error；
  `coffeeBgCup=1`／`beansBgCup=0`、BEANS 標籤 `padding-right: 0px`；`manage.py check` 0 issue；
  `docs_size_check.py` 152.2K（預算內）。
- 截圖：`/home/kei/.playwright-mcp/bgcup3_{pc,tab,mobile}_idle.png`、`bgcup3_pc_hover.png`
  （前一版 `bgcup*` 系列保留對照）。
- 教訓：`clip-path: inset()` 保留的是**元素盒的邊**，不是「內容」——所以垂直/水平都要用
  負 `bottom`／負 `right` 把保留下來的那條帶「推回」卡框邊緣，否則會出現一杯懸空的缺角。

## 2026-11-23｜第五度：再放大 40%（縱向改露上緣 45%）

- 使用者指示：「`takeaway_cup.png` 並再次放大 40%，露出杯子上緣 45%」。⇒ 位置（卡框右下角）、
  橫向「只露左側 70%」皆不變，只把尺寸 ×1.4、縱向露出的比例 40% → **45%**。
- CSS（`static/css/bc-lineup.css`）：
  - `--bg-cup-h`：mobile `153.756 → **215.2584**`、pc `266.508 → **373.1112**` spacing（＝×1.4）。
    註解改記「×1.8 → ×1.8 → ×1.4」的完整倍率鏈。
  - 杯子規則：`bottom: calc(var(--bg-cup-h) * **-0.55**)`（原 −0.6）、
    `clip-path: inset(0 30% **55%** 0)`（原 60%）；`right: -0.229412 × 杯高` 不變
    （水平公式與 45% 無關）。
  - 標籤 `padding-right` 公式不變（`0.535294 × 杯高 + 12 spacing`）——係數是「可見寬度比」，
    杯高變大時 padding 自動跟著長（1440 由 154.66 → **211.72px**）。
- HTML：只改版號 `?v= 20261123d → **20261123e**` 與兩處註解（檔頭指示紀錄、CSS 連結註解）；
  DOM／class 不動（仍是 `.bc-lineup__link--cup` ＋ `.bc-lineup-page__bg-cup`），素材未換。
- 實測（Playwright，`runserver 8082`，dpr1）：
  | 寬度 | 卡片 | 杯子（實體） | 可見帶（上 45% × 左 70%） | 帶／卡高 | 右緣差 | 下緣差 |
  |---|---|---|---|---|---|---|
  | 1440 | 690×540（hover 920） | 285.3×373.1 | 199.7 × 167.9 | 31.1% | 0 | 0 |
  | 1024 | 488.9×384（hover 651.9） | 202.9×265.3 | 142.0 × 119.4 | 31.1% | 0 | 0 |
  | 768 | 706.6×460.8 | 316.0×413.3 | 221.2 × 186.0 | 40.4% | 0 | 0 |
  | 390 | 358.8×234 | 160.5×209.9 | 112.3 × 94.4 | 40.4% | 0 | 0 |
  | 360 | 331.2×216 | 148.1×193.7 | 103.7 × 87.2 | 40.4% | 0 | 0 |
  - hover：1440 文字右緣 691.3 vs 杯子可見左緣 828.9（間距 **137.6px**、標籤仍單行 25.6px 高）；
    1024 間距 97.8、768 間距 278.4、390 間距 140.5 ⇒ 全斷點無重疊。
  - `cup opacity 1`（idle／hover 都在、不隨 hover 縮放）、`overflowX=0`、console 0 error。
  - BEANS 卡回歸：`bg-cup=0`、`label padding-right: 0px`、標題插畫仍在（`title-img=1`）。
- 取捨：<64rem 的 `--spacing` 是 `100vw/400`（pc 為 `100vw/1440`），所以同一組 spacing 在小螢幕
  會放大 3.6 倍 ⇒ 768／390 的可見帶佔卡高 **40.4%**（pc 31.1%）。若之後覺得小螢幕太大，
  只需在 `@media (max-width:63.99rem)` 另給一條較小的 `--bg-cup-h`，公式不必重推。

## 2026-11-23｜第六度：BEANS 卡 `search_img03.png` 比照杯子（同尺寸／同裁切）

- 使用者指示：「將 Bean card 內的 `search_img03.png` 採用 `takeaway_cup.png` 相同顯示及裁切方式」。
  ⇒ 兩張卡頭像都離開標題、改放 `.bc-lineup-page__bg` 右下角，共用同一條 `.bc-lineup-page__bg-cup` 規則：
  同高度（`--bg-cup-h` 215.2584／373.1112 spacing）、`right: -0.229412×h`、`bottom: -0.55×h`、
  `clip-path: inset(0 30% 55% 0)`（露上緣 45%、左側 70%）、`filter: invert(1)`。
- 為什麼可以完全共用：兩張素材**尺寸相同**（`takeaway_cup.png`／`search_img03.png` 皆 351×459、
  透明底黑線稿），位置係數（`0.3 × 351/459`、`0.7 × 351/459`）只跟長寬比有關 ⇒ 不需為豆子另寫分支。
- HTML（`templates/betweencoffee_delivery/index.html`）：
  - BEANS 卡 `<a>` 加 `.bc-lineup__link--cup`（hover 標籤需要預留插畫寬度）。
  - `<img class="bc-lineup-page__title-img" src=search_img03.png>` 移除（標題只剩 `Beans` 文字）；
    改在 `.bc-lineup-page__bg` 內 `<video>` 之後放 `<img class="bc-lineup-page__bg-cup" src=search_img03.png
    width="351" height="459" decoding="async" loading="lazy">`（`alt=""`、父層 `aria-hidden`）。
  - 版號 `?v= 20261123e → 20261123f`；檔頭／CSS 連結註解補上第五項指示。
- CSS（`static/css/bc-lineup.css`）：
  - 刪除 `.bc-lineup-page__title-img` 主規則＋`≥64rem` 高度覆寫（已無使用者，避免死碼），
    原註解改寫為歷史紀錄；`--cup` 修飾類別註解改為「兩卡都掛」。
  - 杯子段落標題改「卡片右下角的插畫」、註解補上兩張素材與第五項指示；數值**未變**。
- 實測（Playwright，`runserver 8082`，dpr1；兩卡量測值相同）：
  | 寬度 | 卡片 | 插畫（實體） | 可見帶（上 45% × 左 70%） | 帶／卡高 | 右緣差 | 下緣差 | 標籤 padding-right | hover 文字↔插畫間距 |
  |---|---|---|---|---|---|---|---|---|
  | 1440 | 690×540（hover 920） | 285.3×373.1 | 199.7 × 167.9 | 31.1% | 0 | 0 | 211.72px | 137.6px（兩卡同） |
  | 1024 | 488.9×384（hover 651.9） | 202.9×265.3 | 142.0 × 119.4 | 31.1% | 0 | 0 | 150.56px | 97.8px（兩卡同） |
  | 768 | 706.6×460.8 | 316.0×413.3 | 221.2 × 186.0 | 40.4% | 0 | 0 | 0 | 278.4 / 184.4px |
  | 390 | 358.8×234 | 160.5×209.9 | 112.3 × 94.4 | 40.4% | 0 | 0 | 0 | 140.5 / 92.8px |
  - `title-img` 計數兩卡皆 0、插畫 `opacity 1`（idle／hover 都在）、`overflowX=0`、console 0 error、
    標題只剩 Mogra 文字（`COFFEE`／`BEANS` 位置不變，`Beans` 未因移除插畫而位移）。
- 註：豆子素材的墨線集中在上半（墨線 bbox 起點 y=34/459），露出上緣 45% 時看到的是豆袋上緣＋斜線紋理，
  與杯子的杯蓋上緣視覺份量相近；若之後要改露更多，只需調 `bottom`／`clip-path` 的百分比常數。

## 2026-11-23｜第七度：BEANS 卡 `search_img03.png` 再放大 15%、露上緣 55%／左側 85%

- 使用者指示：「`search_img03.png` 並再次放大 15%，露出上緣 55%，露出左側 85%」。
  **只點名豆子素材** ⇒ COFFEE 卡（`takeaway_cup.png`）數值完全不動，改成「共用一條公式、參數分卡」。
- CSS 重構（`static/css/bc-lineup.css`）：把第六度寫死的三個常數抽成卡片層級變數——
  - `--bg-cup-h`：插畫顯示高度（不動，COFFEE 基準）。
  - `--bg-cup-visible-x`：橫向露出比例（＝左側留多少），COFFEE `0.7`。
  - `--bg-cup-visible-y`：縱向露出比例（＝上緣留多少），COFFEE `0.45`。
  `.bc-lineup-page__bg-cup` 的位置／裁切改由這三個變數推導（一次寫好，兩卡共用）：
  - `right: calc(h * (x - 1) * 0.764706)`（`0.764706 = 351/459`）⇒ COFFEE `-0.229412×h`（原值）、
    BEANS `-0.114706×h`。
  - `bottom: calc(h * (y - 1))` ⇒ COFFEE `-0.55×h`（原值）、BEANS `-0.45×h`。
  - `clip-path: inset(0 calc((1-x)*100%) calc((1-y)*100%) 0)` ⇒ COFFEE `inset(0 30% 55% 0)`（原值）、
    BEANS `inset(0 15% 45% 0)`。
  - 標籤 `padding-right` 同步改吃變數：`h * x * 0.764706 + 12 spacing`
    （COFFEE `0.535294×h` 原值；BEANS `0.65×h`，因為可見寬度變大 ⇒ 預留也要變寬）。
- BEANS 覆寫（新修飾類別）：
  - `templates/betweencoffee_delivery/index.html` 的 BEANS `<a>` 加 `.bc-lineup__link--bean`
    （與 `.bc-lineup__link--cup` 並存：前者管插畫參數、後者管標籤預留）。
  - Mobile（<64rem）：`--bg-cup-h: 215.2584 × 1.15 = 247.54716`、`x 0.85`、`y 0.55`。
  - ≥64rem：`373.1112 × 1.15 = 429.07788`（寫在媒體查詢內 `.bc-lineup__link` 那條**之後**，
    同特異度靠順序覆寫）。
  - 版號 `?v= 20261123f → 20261123g`；模板檔頭＋CSS 檔頭補第七項指示，CSS 段落註解改寫成
    「用變數推導」的說明（不再寫死 0.229412／0.55）。
- 實測（Playwright dpr1，`runserver 8082`；BEANS 卡）：
  | 寬度 | 卡片 | 插畫（實體） | 可見帶（上 55% × 左 85%） | 帶／卡高 | 右緣差 | 下緣差 | 標籤 padding-right | hover 文字↔插畫間距 |
  |---|---|---|---|---|---|---|---|---|
  | 1440 | 690×540（hover 920） | 328.1×429.1 | 278.9 × 236.0 | 43.7% | 0 | 0 | 290.90px | 52.0px |
  | 1024 | 488.9×384（hover 651.9） | 233.3×305.1 | 198.3 × 167.8 | 43.7% | 0 | 0 | 206.86px | 37.0px |
  | 768 | 706.6×460.8 | 363.4×475.3 | 308.9 × 261.4 | 56.7% | 0 | 0 | 0 | 1.9px |
  | 390 | 358.8×234 | 184.5×241.3 | 156.9 × 132.7 | 56.7% | 0 | 0 | 0 | 0.1px |
  | 360 | 331.2×216 | 170.4×222.8 | 144.8 × 122.5 | 56.7% | 0 | 0 | 0 | -0.1px |
  - 比例驗算：236.0 / 429.1 ＝ **55.0%**、278.9 / 328.1 ＝ **85.0%**（與指示一致）。
  - 右／下緣差 0 是「對 padding box」計；對 border box 恆為 1px（虛線框寬），兩卡相同。
  - COFFEE 回歸：1440 插畫 285.3×373.1／帶 199.7×167.9（31.1%）／padding 211.72、
    1024 202.9×265.3／142×119.4、768 316×413.3／221.2×186、390 160.5×209.9／112.3×94.4
    ⇒ **與第六度逐項相同，零回歸**。
  - 兩卡 `opacity 1`（idle／hover 都在，不隨 hover 縮放）、`overflowX=0`、`naturalWidth 351`、console 0 error。
- 已知取捨：≤767 標籤沒有 `padding-right` 預留（沿用第六度做法，避免文字換行），豆子變寬後
  label 盒右緣與插畫可見左緣僅剩 0.1~1.9px（390：0.12px、360：−0.12px、768：1.92px）；
  但文字高度帶（圖內 y≈176~212）的實際墨線最左在 **x=43/351**，
  ⇒ 真實間隙 390 **22.7px**／360 **20.8px**／768 **46.4px**，截圖確認不撞字。
  若日後要留更大呼吸空間，只需把 `--bg-cup-visible-x` 調回 0.8（或在小螢幕另給較小的 `--bg-cup-h`）。


## 2026-11-23｜第八度：BEANS 卡 `search_img03.png` 縮小 8%、露上緣 50%／左側 80%

- 使用者指示：「`search_img03.png` 縮小 8%，露出上緣 50%，露出左側 80%」。
  仍**只點名豆子素材** ⇒ COFFEE 卡（`takeaway_cup.png`）與共用公式完全不動。
  （CSS／模板註解沿用該檔既有計數，記為「第七項指示」。）
- 改動範圍：**只改 `.bc-lineup__link--bean` 的三個變數值**（`static/css/bc-lineup.css`）——
  - `--bg-cup-h`：mobile `215.2584 × 1.15 × 0.92 ＝ 227.74339` spacing；
    ≥64rem `373.1112 × 1.15 × 0.92 ＝ 394.75165` spacing（`@media` 內那條覆寫）。
  - `--bg-cup-visible-x`：`0.85 → 0.8`。
  - `--bg-cup-visible-y`：`0.55 → 0.5`。
  推導值（同一組公式自動算出，未新增規則）：`right: −0.152941×h`（＝(1−0.8)×0.764706）、
  `bottom: −0.5×h`、`clip-path: inset(0 20% 50% 0)`、標籤 `padding-right: 0.611765×h + 12 spacing`。
- 版號：`bc-lineup.css?v= 20261123g → 20261123h`；模板檔頭＋CSS 檔頭／段落註解同步補上本次指示。
- 實測（Playwright dpr1，`runserver 8082`；BEANS 卡）：
  | 寬度 | 卡片 | 插畫（實體） | 可見帶（上 50% × 左 80%） | 帶／卡高 | 右緣差 | 下緣差 | 標籤 padding-right | 文字右緣↔可見帶左緣 |
  |---|---|---|---|---|---|---|---|---|
  | 1440 | 690×540（hover 920） | 301.9×394.8 | 241.5 × 197.4 | 36.6% | 0 | 0 | 253.50px | 112.4px |
  | 1024 | 488.9×384（hover 651.9） | 214.6×280.7 | 171.7 × 140.4 | 36.6% | 0 | 0 | 180.26px | 79.9px |
  | 768 | 706.6×460.8 | 334.4×437.3 | 267.5 × 218.6 | 47.4% | 0 | 0 | 0 | 110.2px |
  | 390 | 358.8×234 | 169.8×222.1 | 135.8 × 111.0 | 47.4% | 0 | 0 | 0 | 55.1px |
  | 360 | 331.2×216 | 156.7×205.0 | 125.4 × 102.5 | 47.4% | 0 | 0 | 0 | 50.6px |
  - 比例驗算：197.4 / 394.8 ＝ **50.0%**、241.5 / 301.9 ＝ **80.0%**（與指示一致）。
  - 尺寸驗算：301.9 / 328.1 ＝ 394.8 / 429.1 ＝ **0.92**（前一版 ×1.15 的結果再縮小 8%）。
  - 右／下緣差 0 是「對 padding box」計（溢出的 20%／50% 正好被 `clip-path` 裁掉）；
    對 border box 恆為 1px（虛線框寬），兩卡相同。
- COFFEE 回歸：1440 插畫 285.3×373.1／帶 199.7×167.9（31.1%）／padding 211.72、
  1024 202.9×265.3、768 316×413.3、390 160.5×209.9 ⇒ **與前一版逐項相同，零回歸**。
- ≤767 標籤（無 `padding-right` 預留，避免換行）：縮小後可見帶左緣右移，文字↔帶緣 50.6~110.2px；
  canvas 掃描標籤高度帶（natural y 146~186）的實際墨線最左在 **x=78/351** ⇒
  文字↔墨線 360 **54.2px**／390 **58.9px**／768 **117.6px**（比前一版 20.8~46.4px 更大，不再有撞字風險）。
- 驗證：兩卡 `clip-path` 計算值 `inset(0px 20% 50% 0px)`／`inset(0px 30% 55% 0px)` 各自正確、
  `opacity 1`（idle／hover 皆在）、`overflowX=0`、console 0 error、`manage.py check` 0 issue、
  `scripts/docs_size_check.py` 通過。


## 2026-11-23｜第九度：BEANS 文案減「出」字 ＋ 標籤 icon 間距縮小 ＋ 未 hover 卡片標籤縮字級固定行數

- 使用者指示（兩段，第二段為補充）：
  1. 「修改文字『用五感烘焙出具立體感咖啡豆』→『用五感烘焙具立體感咖啡豆』」
  2. 「`bc-lineup-page__label-icon` 縮小和文字之間的間距」
  3. 「當 Coffee 卡片（被 hover）時，bean 卡片的『用五感烘焙具立體感咖啡豆』減小成為 **3 行**顯示；
     『擁抱餘韻悠長的咖啡』相同修改，保持為 **1 行**顯示」。
- 改動（`templates/betweencoffee_delivery/index.html`＋`static/css/bc-lineup.css`）：
  - 模板：BEANS 標籤 `<span>` 文案 13 字 → **12 字**（刪「出」）。
  - `gap`（icon↔文字）：mobile `8 → 4`、≥64rem `12 → 6`（皆為 `× spacing`）。
    ⚠ DOM 是 `icon → .bc-lineup-page__label-spacer → 文字`，`gap` 會在兩個間隙各算一次
    ⇒ 實際 icon 到文字距離 ＝ **2 × gap**（1440：24px → 12px）。
  - 未 hover 的卡片（`.bc-lineup__link.is-hover-inactive`）：≥64rem 標籤
    `font-size: 16 → 14 spacing`（1440：16px → 14px），
    並在 `.bc-lineup__link--bean.is-hover-inactive … > span:last-child` 加 `max-width: 4.2em`
    ⇒ 每行 4 字、12 字剛好 **3 行**（不限制的話縮字級後會變 2 行）。
    COFFEE 縮字後在 1/3 寬卡片的可用文字寬（扣插畫預留 `padding-right`＋icon＋gap）內
    ⇒ 保持 **1 行**（原 16px 時會折成 2 行）。hover 中的卡片與 idle 字級仍是 16（未動）。
  - 卡片尺寸、`--bg-cup-*`、clip 圖、`padding-right` 公式**全部未動**。
- 版號：`bc-lineup.css?v= 20261123h → 20261123i`；模板檔頭＋CSS 檔頭／段落註解同步記錄。
- 實測（Playwright dpr1，`runserver 8082`，hover 以 `mouseenter` 觸發 `.is-hover-active`）：
  | 寬度 | Coffee hover ⇒ BEANS（inactive） | Bean hover ⇒ COFFEE（inactive） | idle（兩卡） |
  |---|---|---|---|
  | 2560 | 24.89px／3 行（104.5×119.4） | 24.89px／1 行（228.4×39.8） | 各 1 行 |
  | 1920 | 18.67px／3 行（78.4×89.6） | 18.67px／1 行（171.3×29.9） | 各 1 行 |
  | 1600 | 15.56px／3 行（65.3×74.7） | 15.56px／1 行（142.7×24.9） | 各 1 行 |
  | 1440 | 14px／3 行（58.8×67.2） | 14px／1 行（128.5×22.4） | 各 1 行 |
  | 1366 | 13.28px／3 行（55.8×63.8） | 13.28px／1 行（121.8×21.3） | 各 1 行 |
  | 1280 | 12.44px／3 行（52.3×59.7） | 12.44px／1 行（114.2×19.9） | 各 1 行 |
  | 1024 | 9.96px／3 行（41.8×47.8） | 9.96px／1 行（91.2×15.9） | 各 1 行 |
  - 折行結果（1440 BEANS）：`用五感烘` / `焙具立體` / `感咖啡豆`（4／4／4，由 `max-width` 決定）。
  - 文字右緣皆在標籤的內容框內（`overflowCard` 全為負值）、`overflowX=0`、console 0 error。
  - ≤767（無 hover 版面）：icon↔文字 768 **15.34px**／390 **7.78px**／360 **7.19px**，
    兩卡仍各 1 行、無換行、無撞插畫（768 icon 間距由 30.7 → 15.3px、390 由 15.6 → 7.8px）。
  - `manage.py check` 0 issue、`scripts/docs_size_check.py` 通過。


## 2026-11-23｜第十度：標籤改回「兩卡都 1 行不換行」＋ 兩張插畫各縮小 5%

- 使用者指示（更正第九度第 3 點）：
  1. 「『用五感烘焙具立體感咖啡豆』減小成為 3 行顯示 ← 這樣不對，需要保持為 1 行顯示、不切行；
     『擁抱餘韻悠長的咖啡』相同需要保持為 1 行顯示」。
  2. 「search_img03.png 與 takeaway_cup.png 縮小 5%」。
- 為何不能只刪 `max-width`（量測瓶頸）：1/3 寬的未 hover 卡片在**完整插畫預留**下，文字欄只剩
  1440 **103.5px**、1024 **71.8px**（扣 `padding-right`＋icon＋2×gap），12 字要 1 行需 8.4px／5.9px 字級
  ⇒ 不可能。解法＝該狀態把插畫預留縮成 **60%**（新增 `--label-reserve` 變數，只在 `.is-hover-inactive` 乘 0.6）。
- 改動（`static/css/bc-lineup.css`＋模板版號）：
  - 移除 `.bc-lineup__link--bean.is-hover-inactive … > span:last-child { max-width: 4.2em }`（3 行規則），
    改 `white-space: nowrap`；未 hover 卡片標籤維持 `14 spacing`。
  - `.bc-lineup__link--cup` 新增 `--label-reserve: calc(插畫可見寬 + 12 spacing)`，
    標籤 `padding-right: var(--label-reserve)`；`.is-hover-inactive` 覆寫
    `padding-right: calc(var(--label-reserve, 0px) * 0.6)`（hover 中與 idle 仍是 100%）。
  - `--bg-cup-h` × 0.95：mobile `215.2584 → 204.49548`、`227.74339 → 216.35622`；
    ≥64rem `373.1112 → 354.45564`、`394.75165 → 375.01407`。露出比例（x 0.7／0.8、y 0.45／0.5）不變，
    寬度與 `--label-reserve` 都吃同一個變數 ⇒ 自動同步縮放。
- 版號：`bc-lineup.css?v= 20261123i → 20261123j`（模板檔頭＋CSS 檔頭／段落註解同步）。
- 實測（Playwright dpr1，`runserver 8082`）：
  | 寬度 | idle | Coffee hover ⇒ BEANS（inactive） | Bean hover ⇒ COFFEE（inactive） |
  |---|---|---|---|
  | 2560 | 各 1 行 | 24.89px／**1 行**（可用 368.2／文字 304.7） | 24.89px／1 行 |
  | 1920 | 各 1 行 | 18.67px／**1 行** | 18.67px／1 行 |
  | 1440 | 各 1 行 | 14px／**1 行**（可用 212.1／文字 171.4） | 14px／1 行 |
  | 1280 | 各 1 行 | 12.44px／**1 行**（可用 188.3／文字 152.4） | 12.44px／1 行 |
  | 1024 | 各 1 行 | 9.96px／**1 行**（可用 149.0／文字 121.9） | 9.96px／1 行 |
- 插畫（×0.95）：1440 COFFEE **271.0×354.5**／帶 189.7×159.5（卡高 29.5%）、BEANS **286.8×375.0**／帶 229.4×187.5（34.7%）；
  1024 192.7×252.0／134.9×113.4、BEANS 203.9×266.7／163.1×133.4；
  768 300.2×392.6、BEANS 317.6×415.4；390 152.5×199.4、BEANS 161.3×210.9（右／下緣仍貼齊卡框）。
- 文字與插畫：inactive 文字右緣落在插畫 bbox **內側 2.6~4.2px**（bbox 左緣本身是透明留白），
  與實際墨線（bbox 左側 ~22% 起）仍相距 **36~51px** ⇒ 視覺上不壓線稿。
- 全部寬度 `overflowX` 為負（無溢出）、`insideCard` true、console 0 error；
  `manage.py check` 0 issue、`scripts/docs_size_check.py` 通過。截圖：`/tmp/lineup_{1440,1024}_10th_coffeehover.png`、`/tmp/lineup_390_10th_mobile.png`。

## 2026-11-23｜第十一度：`search_img03.png` 再縮小 10%

- 使用者指示：「search_img03.png 縮小10%」。
- 改動（只動 BEANS 卡的插畫高度變數，`static/css/bc-lineup.css`）：
  - `.bc-lineup__link--bean` `--bg-cup-h`：mobile `216.35622 → 194.720598`
    （`calc(var(--spacing) * 194.720598)`）。
  - ≥64rem 的 BEANS 覆寫：`375.01407 → 337.512663`
    （＝`373.1112 × 1.15 × 0.92 × 0.95 × 0.9`）。
  - 露出比例 `--bg-cup-visible-x: 0.8`／`--bg-cup-visible-y: 0.5` **完全不變**；
    `clip-path: inset(0 20% 50% 0)`、右下貼齊公式（right/bottom 負值吃寬／高比例）皆不動
    ⇒ 只有尺寸變小，位置與裁切方式一致。COFFEE（`takeaway_cup.png`）完全沒動。
  - `--label-reserve` 吃 `--bg-cup-h` ⇒ 標籤插畫預留同步縮小（閒置不必手動改）。
- 版號：`bc-lineup.css?v= 20261123j → 20261123k`（模板檔頭＋CSS 檔頭／段落註解同步）。
- 實測（Playwright dpr1，`runserver 8082`）：
  | 寬度 | BEANS bbox（改前 → 後） | 可見帶 | 佔卡高 | idle 預留 / inactive 預留 |
  |---|---|---|---|---|
  | 2560 | 458.8×600.0（509.8×666.7） | 367.0×300.0 | — | 388.4／233.0 |
  | 1920 | 344.1×450.0（382.3×500.0） | 275.3×225.0 | — | 291.3／174.8 |
  | 1440 | **258.1×337.5**（286.8×375.0） | 206.5×168.8 | 31.3%（34.7%） | 218.5（241.4）／131.1 |
  | 1280 | 229.4×300.0（254.9×333.3） | 183.5×150.0 | — | 194.2／116.5 |
  | 1024 | 183.5×240.0（203.9×266.7） | 146.8×120.0 | — | 155.4（171.7）／93.2 |
  | 768 | 285.9×373.9（317.6×415.4） | 228.7×187.0 | — | 0（≤767 不預留） |
  | 390 | 145.2×189.8（161.3×210.9） | 116.2×94.9 | — | 0 |
  寬：高維持原圖 `351:459`；右／下緣差 **1.0px**（＝虛線框 `padding box`，與改前相同）。
- 標籤：390／768／991／1024／1280／1440／1920／2560，idle＋兩種 hover **全部 1 行**；
  預留變小後 inactive 可用寬反而變多（BEANS 1024 `158.9` vs 墨線 `121.6`、1440 `225.9` vs `171.4`），不會壓到白線稿。
- 0 console error、`overflowX` 全負；`manage.py check` 0 issue、`scripts/docs_size_check.py` 通過。
  截圖：`/tmp/lineup_1440_11th_idle.png`、`/tmp/lineup_{1440,1024}_11th_beanhover.png`、`/tmp/lineup_390_11th_mobile.png`。

## 2026-11-23｜第十二度：`takeaway_cup.png` 縮小 5%＋`search_img03.png` 放大 3%（露出上緣 60%／左側 85%）

- 使用者指示：「1 takeaway_cup.png縮小5%, 2 search_img03.png放大3%, 露出上緣 60%, 露出左側 85%」。
- 改動（`static/css/bc-lineup.css`，只動插畫高度／露出比例變數，公式不動）：
  - COFFEE（`takeaway_cup.png`）`--bg-cup-h`：mobile `204.49548 → 194.270706`；
    ≥64rem `354.45564 → 336.732858`（各 × 0.95）。`--bg-cup-visible-x/y` 仍是 0.7／0.45。
  - BEANS（`search_img03.png`）`--bg-cup-h`：mobile `194.720598 → 200.562216`；
    ≥64rem `337.512663 → 347.638043`（各 × 1.03）；`--bg-cup-visible-x` 0.8 → **0.85**、
    `--bg-cup-visible-y` 0.5 → **0.6**。
  - 連帶自動改變（同一組公式）：`right` 負值 `−0.114706×插畫高`（原 −0.152941）、
    `bottom` 負值 `−0.4×插畫高`（原 −0.5）、`clip-path` 變 `inset(0 15% 40% 0)`
    （原 `inset(0 20% 50% 0)`）、`--label-reserve` 係數 `0.85 × 351/459 = 0.65`（原 0.611765）。
- 版號：`bc-lineup.css?v= 20261123k → 20261123l`（模板檔頭＋CSS 檔頭／段落註解同步）。
- 實測（Playwright dpr1，`runserver 8082`）：
  | 寬度 | COFFEE bbox（改前 → 後） | BEANS bbox（改前 → 後） | BEANS 可見帶 | 佔卡高 |
  |---|---|---|---|---|
  | 2560 | 481.9×630.1（無改動對照） | 472.6×618.0（458.8×600.0） | 401.7×370.8 | 38.6% |
  | 1920 | 343.3×449.0（361.4×472.6） | 354.5×463.5（344.2×450.0） | 301.3×278.1 | 38.6% |
  | 1440 | **257.5×336.7**（271.0×354.5） | **265.8×347.6**（258.1×337.5） | 226.0×208.6 | 38.6%（31.3%） |
  | 1280 | 228.9×299.3（240.9×315.1） | 236.3×309.0（229.4×300.0） | 200.9×185.4 | 38.6% |
  | 1024 | 183.1×239.5（192.8×252.1） | 189.0×247.2（183.5×240.0） | 160.7×148.3 | 38.6% |
  | 991 | 368.0×481.3（387.4×506.6） | 380.0×496.9（368.9×482.4） | 323.0×298.1 | 50.1% |
  | 768 | 285.2×373.0（300.2×392.6） | 294.5×385.1（285.9×373.9） | 250.3×231.1 | 50.1% |
  | 390 | 144.8×189.4（152.4×199.4） | 149.5×195.5（145.2×189.8） | 127.1×117.3 | 50.1% |
  右／下緣差仍是 **1.0px**（＝虛線框 `padding box`）；`insideCard` 全 true。
- 標籤：390／768／991／1024／1280／1440／1920／2560，idle＋兩種 hover **全部 1 行**；
  `--label-reserve` 自動變大（1440 218.5 → 238.0、1024 155.4 → 169.2；inactive 60%
  為 142.8／101.5）。inactive 文字右緣 vs 插畫 bbox 左緣看似 0 相交，但 bbox 左側
  有 `15/351` 透明留白 ⇒ 與實際墨線仍有 **11px（1440）／9.2px（1280）／6.3px（1024）** 間距。
- 0 console error、`overflowX` 全 0（無溢出）；`manage.py check` 0 issue、`scripts/docs_size_check.py` 通過。
  截圖：`/tmp/lineup_1440_12th_idle.png`、`/tmp/lineup_{1440,1024}_12th_beanInactive.png`、
  `/tmp/lineup_1024_12th_idle.png`、`/tmp/lineup_991_12th_idle.png`、`/tmp/lineup_390_12th_mobile.png`。



---

## 2026-11-23 收尾（第十二度定版，自 task_progress.md 移入）

- 十二輪指示濃縮：兩卡標題的插畫都移到 `.bc-lineup-page__bg` 內（`<img class="bc-lineup-page__bg-cup">`；
  COFFEE `takeaway_cup.png`、BEANS `search_img03.png`），用 `--bg-cup-h`＋`--bg-cup-visible-x/y` 控制大小與露出
  （COFFEE 露左 70%／上 45%、BEANS 露左 85%／上 60%；`right`／`bottom`／`clip-path: inset()` 由同一組公式推導）；
  `__bg` 的淡入＋放大動畫已移到 `__bg-video`，插畫 `z-index: 1` 蓋過 `::after` 黑遮罩。
- 文字端：BEANS 文案「用五感烘焙具立體感咖啡豆」；label 的 icon↔文字間距 8→4（pc 12→6）；
  `.is-hover-inactive` 標籤 16→14 spacing；兩卡標籤一律 `white-space: nowrap` 1 行；≥64rem hover 預留
  `var(--label-reserve)`（inactive 取 60%）。`.bc-lineup-page__title-img` 已無使用者，規則一併刪除。
- 實測（第十二項定版，dpr1）：插畫 COFFEE 1440 **257.5×336.7**／1024 183.1×239.5／390 144.8×189.4；
  BEANS 1440 **265.8×347.6**／1024 189.0×247.2／390 149.5×195.5（右／下緣差 0）；標籤 390–2560 全 1 行、
  兩卡 `opacity 1`、`overflowX 0`、console 0。`bc-lineup.css?v=20261123l`。
