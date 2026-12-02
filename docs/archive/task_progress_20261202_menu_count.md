# task_progress 封存 — 2026-12-02（COFFEE(8)／Line Up: Selected／三 commit push）

> 由 `task_progress.md` 抽出（該檔只留現況）；追查用。原文照錄。

**`/coffee_menu/` 也顯示「(N)」（COFFEE(8)）＋ `/bean_menu/` 小標改「Line Up: Selected」 — ✅ 2026-12-02 完成（已 push `f82817a8`；待手動部署；無 migration）**

- 使用者指示：① 把 `/bean_menu/` 大字右上角的數量小字套到 `/coffee_menu/`（→ `COFFEE(8)`）；
  ② `/bean_menu/` 小標「Line up: Featured」改成「Line Up: Selected」（僅此頁，`/coffee_menu/` 不動）。
- 資料：`views.CoffeeMenu.get` 新增 `coffee_count = coffee_items.filter(is_published=True).count()`
  （與 11-30 的 `bean_count` 同邏輯＝後台已發布且本頁列表真的會出現的數量）。
- 模板：`coffee_menu.html` 的 include 帶 `ct_count=coffee_count`（partial 未改）；
  `bean_menu.html` 傳 `ct_featured="Line Up: Selected"`（文案一律由呼叫端傳，不在 partial 內判斷頁面）。
- 版面：沿用 `bc-coffee-title.css` [L]（節點是 h1 的兄弟、與大字同列 `justify-self:end` ＋ `translate: 100% <em>`），
  垂直仍走 [C] 的墨跡換算 ⇒ 三種字級（448／128.7／105.6px）都自動對齊，沒有新增斷點覆寫。
- 實測墨跡頂（大字 vs 小字）：1440 293.00 vs 292.97、390 196.50 vs 196.51、320 175 vs 176（差 ≤1px）；
  `/coffee_menu/` 1440 同值 293.0；計數 6／8 正確、各尺寸 `overflowX 0`、console 0 error。
- 捲動同步（先前未確認）：`bc-coffee-title.js` 的 `attached = [kicker, featured, countLabel]`，
  scrollY 500 時 `.__char-inner` 與 `.__count` 同為 `translate3d(0,-0.07px,0)`（出場段開始才寫值，之前為空字串＝正常）；
  小字在 `__pin` 內 ⇒ 托住段由 pin transform 帶著走，不會雙倍。
- 版號：`bc-coffee-title.css?v=20261202a`（兩頁）、`bc-coffee-title.js?v=20261202b`（兩頁；本次只改檔頭註解也照規矩升）。
- ⚠ `--noreload` 的 dev server 讀不到模板變更（會回舊 `?v=`）⇒ 改模板後要重啟再驗。
- ⚠ 量測陷阱：390／320 時小標 x 範圍與大字第一字的欄位重疊，掃「墨跡頂」若 y 窗從小標上方起算會先掃到小標
  （曾誤判小字低了 18px）⇒ y 窗一律從大字字框 `top` 之後起掃。

**三個 commit 已 push（`main` → `origin/main`，origin 前 58 筆待部署）— 2026-12-02**
`e1a41d36` fix(deco)（Rive 軟邊遮罩／末端模糊 0.4／倍率 84%／fallback PNG 重製）、
`f82817a8` feat(menu)（BEAN(6)／COFFEE(8)／[K] 豆線下層／[L] 同列墨跡對齊／Line Up: Selected）、
`34e1fb51` docs(archive)（11-27＋11-30 舊段封存、INDEX 縮回 7.8K）。工作區已乾淨（`task_progress.md` 受 gitignore）。
部署前先在本機 `python3 manage.py runserver 8081` 看重點：兩頁 `(N)` 與大字墨跡頂差 ≤1px、`overflowX 0`、console 0 error。
