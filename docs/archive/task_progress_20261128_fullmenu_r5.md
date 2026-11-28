# 全頁 MENU 第五輪（2026-11-28）細節封存：紙框 logo 與 nav 一致

> 由 `task_progress.md` 移出（2026-11-28，第六輪完成時）。commit `08eeb476`。

- 使用者指示：「修改全版選單 Logo 文字 { BETWEEN } 與 nav 一致」⇒ 只動 `.bc-fm__mark`（中文標籤、位置、顏色全部不動）。
- 與 `.bc-navbar-brand-fixed`（`bc-components.css:129`）對齊的 4 項：
  ① 補 `text-transform: uppercase`（nav 靠這條顯示 BETWEEN；紙框原本是大小寫混合「Between」，這是畫面上唯一的可見差異）；
  ② 字距 `−0.04167em` → **−2px**（nav 用絕對值，各字級都相同）；
  ③ 字級 `clamp(1.5rem,2.4vw,2.4rem)` → **44／42／32／28px**（＝ nav 的 4 個斷點）；
  ④ 字族補 `Arial` 後備 ＋ `white-space: nowrap`。顏色仍為白紙上的黑字（nav 是白字 + `mix-blend-mode`）。
- 實測（Playwright / 8081，選單開啟後比較 `computed font-size`；markW／paperW）：
  1440 → 44/44（270.6／892.8）、1200 → 44/44、992 → 44/44（615）、900 → 42/42、768 → 42/42（257.3／506.9）、
  700 → 32/32（190.8／490）、576 → 32/32、575 → 28/28、414 → 28/28（164.2／289.8）、390 → 28/28（273）、360 → 28/28（252）。
  11 個寬度 mark 字級全部 == nav 字級、皆 `uppercase`／`−2px`、皆 `fits`（寬度小於紙框）、`overflowX 0`。
- 版號：`bc-fullmenu.css ?v=20261128e → f`（`base.html`；`bc-fullmenu.js` 未改不動）。
- `manage.py check` 0 issue、console 0 error；關閉鈕仍可關（`[hidden]`＋`body.bc-menu-open` 移除、MENU 文字復原）。
