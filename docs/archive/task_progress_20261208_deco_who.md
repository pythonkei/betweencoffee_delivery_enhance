# 封存：首頁置中區塊 `.bc-deco-who`（2026-12-08 建立 ＋ 2026-12-09 移除 pingado fallback）

> 由 `task_progress.md` 移出（2026-12-09 文件瘦身）。原始內容如下。

**首頁新增置中區塊 `.bc-deco-who`：雙杯 Rive＋who 文字動畫（2026-12-08，✅ 已上線 `0f42d2e3`）**

- 指示：「在 `#who` 下方新增一個區塊，上層複製 about 的 `.bc-deco-duo` 動畫置於頁面正中央，
  下層複製 `who-content` 文字動畫同樣置中」。
- 做法：① 抽出兩支共用 partial —— `partials/bc_deco_duo.html`（雙杯 canvas＋fallback＋
  `#bc-deco-liquid-key*` 兩組濾鏡 defs，about／首頁共用）、`partials/bc_who_content.html`
  （`.who-content.flx` 整段）；② 新樣式 `static/css/bc-deco-who.css`（幾何數值複刻
  `bc-brand-stage.css` 的 `#bc-brand-stage .bc-deco-duo` 那組，容器換 `.bc-deco-who`；
  `.who-content` 的 flex 對齊 `flex-end` → `center`）；③ `static/js/bc-who.js` 由單實例改多實例
  （`querySelectorAll('.bc-who-section')` 逐段 init，各自 scrub 進度／時間軸／IO）。
- 地雷（已解）：`who-content` 內 6 個 SVG id 被 `mask="url(#…)"`／`clip-path` 直接參照，
  同頁兩份同 id ⇒ 第二份揭示會被**第一份**的滾動進度帶動；`bc_who_content.html` 改吃 `wwa_sfx`
  參數加後綴（`#who` 傳 `''` 保持原 id、新區塊傳 `'-b'`）。bc-who.js 只認 class，不受影響。
- 版號：`bc-deco-who.css?v=20261208a`、`bc-who.js?v=20261208a`、新增載入
  `bc-deco-rive.js?v=20261208a`（首頁過去沒有裝飾位，本輪首次載入，與 about 共用同一支）。
- 實測（本機 1440／375、console 0 error、`manage.py check` 0 issue）：duo 880 居中
  （cx 720＝視口中心）／`who-content-text` 736 居中；canvas 363（375 時 145）正方形、
  `data-riv-ready=1`、fallback `display:none`、`filter:url(#bc-deco-liquid-key*)` 生效；
  兩段 scrub 獨立（`#who` circle 377＋spacer 99.8 時 `.bc-deco-who` 仍 800／0）；
  文字滾到視口頂＝全完成（circle 377／arrow 0／members 0／v3 `scale(1)`／spacer 103px）；
  `/about/` 抽出後雙杯照常；重複 id 掃描無新增。
- 後續（2026-12-09，指示「不需要 `_deco_pingado_static.png`」）：`partials/bc_deco_duo.html`
  移除 pingado 那格的 `img.bc-deco__fallback`、`static/images/_deco_pingado_static.png` 自版控刪除
  ⇒ 兩頁（首頁／about）pingado 只剩 Rive canvas；Rive 未就緒或 reduced-motion 時該格為空白。
  cheio 的 fallback 不動。驗證：兩頁無對該 PNG 的請求、pingado canvas `data-riv-ready=1`、console 0 error。
  版號 `084daf99` 上線（Render `dep-dccenhd4jk5s73ef3oq0`）。
- 同日追加（2026-12-09 第二次指示）：移除 fallback 後，reduced-motion 只剩左格有圖（cx 428 vs
  視口中心 640）⇒ 首頁 `bc-deco-who.css` 用 `:has()` 判 `[data-deco-variant="cheio"][data-bc-deco-ready="1"]`，
  未就緒時 grid 收單欄＋pingado 格 `display:none`，cheio 液體中心落頁面正中央；就緒恢復雙欄。
  版號 `bc-deco-who.css?v=20261209a`。`/about/` 品牌舞台維持原行為。
