# task_progress 封存：`.bc-lineup` 影片自動播放（2026-12-07）＋插畫縮小 10%（2026-12-08）

> 由 `task_progress.md` 移出（僅為控制檔案大小）。現況摘要留在 `task_progress.md`。
> 上線 commit：`05a46db6`（自動播放）、`f4133a19`（插畫縮小）；部署 `dep-dcbcknbtqb8s73947rrg`、`dep-dcbqm1m7bikc738jsle0`。

## 手機／平板插畫縮小 10%（2026-12-08，✅ 已上線 `f4133a19`）

- 指示：「在手機與平板 breakpoint 版面，search_img03.png 和 takeaway_cup.png 縮減一點」。
- 這兩張是卡片右下角插畫 `.bc-lineup-page__bg-cup`（同一條規則、只覆寫 `--bg-cup-h`）⇒
  只改 **<64rem 的高度基準 ×0.9**：COFFEE `194.270706 → 174.8436354`、
  BEANS `200.562216 → 180.5059944` spacing；露出比例（0.7/0.45、0.85/0.6）與位置公式不動，
  寬度、`--label-reserve` 自動跟著縮。**≥64rem 完全不動**（336.732858／347.638043）。
- 版號 `bc-lineup.css?v=20261207d → 20261207e`（js 維持 `20261207d`）。
- 實測（live）：插畫高 390 189→**170**（BEANS 196→176）、768 373→**336**（385→347）、
  1023 497→**447**（513→462）、1440 維持 286／295；標籤不換行、橫向溢出 0、console 0 error、
  `manage.py check` 0 issue。部署 `dep-dcbqm1m7bikc738jsle0`（自動觸發，07:03 live）。

## 影片改手機／平板自動播放（2026-12-07，✅ 已上線 `05a46db6`）

- 指示：卡片背景影片在手機（平板）版面也要播放，不能只有桌機 hover 才播。
- 做法（`static/js/bc-lineup.js`）：新增 `DESKTOP_QUERY`(64rem)＋沿用 `CAN_HOVER`；
  `shouldAutoplay()`＝**無 hover 或 <64rem** ⇒ root 標記 `data-lineup-autoplay="1"`，改用
  `IntersectionObserver`（`rootMargin:'600px 0px'`）進視口才 `preload=auto`＋`play()`、離場 `pause()`；
  桌機維持 `enter()`／`clear()` hover 行為（自動模式下 `clear()` 不再 pause）。斷點／滑鼠有無切換走 `sync()`。
- CSS：`.bc-lineup[data-lineup-autoplay="1"] .bc-lineup-page__bg-video{opacity:1;transform:scale(1);
  transition:none}`＋`::after` 遮罩 `opacity:1`（版號 `bc-lineup.css/js?v=20261207d`）。
- 驗證（本機＋live）：390／768 與 1366 觸控機（`hover:none`）attr=1、兩支影片 opacity 1 播放中；
  1440 attr 無、opacity 0 暫停、hover 僅第一支播；1440↔390 縮放即時切換；捲出視口暫停、捲回續播；
  橫向溢出 0、console 0 error、`manage.py check` 0 issue。部署 `dep-dcbcknbtqb8s73947rrg`（自動觸發）。
