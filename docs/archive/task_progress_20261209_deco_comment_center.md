# 2026-12-09：多行 `{# #}` 註解外露 ＋ 靜態 fallback 置中（已上線）

> 由 `task_progress.md` 的「最近任務」段封存（2026-12-09 濾鏡崩邊修完後，該段成為歷史）。

- 症狀（使用者）：首頁 `#bc-deco-who` 露出整段 `{# 2026-12-08 使用者指示：pingado … #}`。根因：
  Django 的 `{# #}` 只支援單行，跨行會當普通文字輸出 ⇒ 改用 `{% comment %}…{% endcomment %}`
  （`partials/bc_deco_duo.html`；同病的 `templates/websocket_monitoring_dashboard.html` 一併修）。
- 指示「`_deco_cheio_static.png` 置於整個頁面的正中央」：pingado 已無 fallback ⇒ Rive 未就緒／
  reduced-motion 時只剩左格有圖（cx 428 vs 視口中心 640）。`bc-deco-who.css` 用 `:has()` 判 cheio 是否
  `data-bc-deco-ready="1"`：未就緒 → grid 收單欄＋pingado 格 `display:none`（不收單欄會多一列空白）
  ⇒ cheio 液體中心落頁面正中央；就緒後恢復雙欄，完成品外觀不變。
- 版號 `bc-deco-who.css?v=20261209a`。實測 1280／390 × reduced-motion 開關：reduced＝單欄 880／350、
  液體中心 640／195、pingado `none`；正常＝432+432、兩格 ready、fallback `none`、無水平溢出；console 0 error。
- 未動：`/about/` 品牌舞台維持原行為（reduced 時 cheio 仍在左格）。
