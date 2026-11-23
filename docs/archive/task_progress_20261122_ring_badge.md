# 封存：詳情頁字輪 hover 圓形徽章（2026-11-21 完成）

> 2026-11-22 從 `task_progress.md` 移出（控制 11.7K 預算）；現況摘要留在 `task_progress.md`。
> 範圍：`/coffee/<id>/` 字輪中心 `.cw-center` hover 的圓形徽章（`.cw-badge`）。

**詳情頁字輪 hover 圓形徽章（觸發點＝中心 `.cw-center`、左右箭頭、無「詳情」文字）— 2026-11-21 完成（本地驗證，待部署）**

- 需求（使用者指示）：「`/coffee/x/` 詳情頁 `.cw-ring` 新增 hover 狀態，似 index.html `.bc-stage-photo-list`
  的同樣的圓形動畫效果，但沒有『詳情』文本，使用左右箭頭圖示」；同日更正：「hover 狀態動畫效果
  應該是 `.cw-center`」→ 觸發點由環上的字改為**中心杯圖**（模組內沒有 `.cw-ring`）。
- 做法＝照抄首頁 `bc-hand-hover.js`＋`bc-hand-ring.css` ② 的 `.bc-hand-badge`：108px 金圓
  （`rgba(196,155,99,.92)`）、`position:fixed` 跟游標（JS 寫 left/top，圓心偏移 +30/−32px）、
  `scale 0→1` 回彈（`cubic-bezier(.34,1.92,.53,.7)`）、離開 200ms 才收回。
  圓內沒有文字，改放 icomoon `icon-arrow-left`／`icon-arrow-right`（提示字輪可左右拖曳）。
- 變更 3 檔：`bc-coffee-ring.css` 檔尾（`.bc-coffee-ring--detail .cw-badge`／`.cw-badge-icon`、
  reduce 取消過渡；`.cw-word` 維持 `pointer-events:none`、無 hover 提亮）＋`bc-coffee-ring.js`
  （監聽 `.cw-center` 的 mouseenter/leave——`.cw-center` 本身 `pointer-events:none`，事件由子層
  `.cw-center-link` 冒泡上來即可；rAF 合併 mousemove、拖曳／捲動／blur／click 立刻收回、
  觸控不啟動；about 頁沒有 `[data-cw-badge]` → 整段 no-op）＋`coffee.html`（section 直屬層級
  加 `.cw-badge` markup，fixed 才不會被祖先 transform 影響）。
- 版號：CSS／JS 均 `?v=20261120a/b` → `20261121a` →（同日更正）`20261121b`（about／coffee 同步）。
- 實測（Playwright 1280×900、0 console error）：hover **中心** → 徽章 `is-on`、scale→1、108×108、
  left/top＝游標座標（+24/−14 測試同步位移）、`offsetParent:null`（真的 fixed）、金底＋兩顆箭頭
  （U+F060／U+F061）、hover 品名（`.cw-center-name`）同樣觸發；hover 環上的字 → 徽章不出現、
  字仍 `pointer-events:none`／`#cccccc`；中心 hover 期間 `--cw-rotation` 3.95→6.60deg（照常慢轉）、
  捲頁／拖曳 → 徽章立即收回（拖曳 `is-dragging` 正常）；390×844 無水平溢出、徽章 scale 0；
  `/about/` 0 個徽章、字輪旋轉與 loader 不變。`manage.py check` 0 issue。
