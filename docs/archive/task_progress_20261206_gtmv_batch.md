# 首頁 who section 改版：`.bc-gtmv__media` → capabilities 迷你版（2026-12-06）

> 自 `task_progress.md` 封存（太長）。現況摘要留在 `task_progress.md` 的「最近任務」。

## 指示（六項＋後續兩項）

① `.bc-gtmv__media` 的照片輪播先隱藏，同位置改用 `.capabilities bc-capabilities` 並縮小到原本
`__media` 的尺寸；② 「Hmmm...」字再縮小；③ 移除 `( About )` kicker；④ 浮動購物車 hover 不要向上位移；
⑤ 迷你版再放大 20%；⑥ 段落 `.who-content-text` 再縮小（照片不動）。
⑦ （第三批）who section 內的 bc-capabilities OK 了 ⇒ 隱藏下方相同的 `[2c]`；⑧ bc-lineup 與
bc-who-section 之間增加間距。

## 實作

- **共用 partial**：新檔 `partials/bc_capabilities_gallery.html`（自 `index.html` `[2c]` 抽出），
  SVG id 參數化成 `bcCapMask_{{ cap_id }}`／`bcCapClip_{{ cap_id }}`（同頁兩實例，寫死會撞名）；
  `index.html` 用 `cap_id='main'`、`bc_gt_mv.html` 用 `'gtmv'`。
- **隱藏舊輪播**：`.bc-gtmv__shots` 只加 `hidden`（markup／JS 全留，移除即回舊版）。此處有效是因為
  沒有任何 display 規則寫在該節點（對照地雷：品牌舞台社群列被 `#bc-brand-stage .bc-stage-socials` 壓過）。
- **尺寸**：`.bc-capabilities--media` 鎖 `aspect-ratio: 439/380`（＝舊切片 49:97:293 的高度公式）、
  `--cap-scale:1`、`padding:0`、`gap:5%`、`.cgi{position:relative}`＋`img{position:absolute;object-fit:cover}`
  （img 內在比例 606×1140，不改絕對定位列高會多撐 12px）。第二批 ×1.2：`.bc-gtmv__media`
  30.3472 → **36.4167vw**、手機 74.1333 → **88.96vw**（`min(…,100%)` 夾住，320px 不溢出）。
  實測 1440：gallery 524.4×453.9、`.cgi` 各 249.1×454；1920 699.2×605.2；390 346.9×300.3；
  320 280×242.4，水平溢出皆 0。
- **字級**：`--gt-fs-scale` 0.60 → 0.48 →（第二批）**0.40**（@1440 87 → 58px）；
  `.who-content-text` 再 ×0.93 ⇒ `clamp(19px, 5.07vw, 23px)`、≥834 33px（字距 2.7）、≥1920 49px（4.0），
  三張小圖與 gif 的 px 尺寸不動。
- **動畫多實例**：`bc-capabilities.js` 改 `querySelectorAll` ＋ `initOne(wrapper)`，各吃自己的 rect；
  實測迷你版 36 幀跑完、`reveal-brush` 305→0、反向捲動重置、`[2c]` 初始位移不受影響。
- **kicker／購物車**：`index.html` 刪掉 `.who-kicker`＋`.sukima-parenthis-anim`＋`.sukima-label`（CSS／JS
  規則保留，無節點無害）；`bc-components.css` 移除 `.bc-floating-cart-btn:hover` 的 `translateY` 與 `:active`。
- **隱藏重複區塊（第三批）**：`index.html` `[2c]` 的 `<section class="capabilities bc-capabilities" hidden>`
  （partial include 保留，移除 `hidden` 即恢復）；`hidden` 壓不過模組自帶 `display:flex` ⇒ 新增
  `bc-capabilities.css` 的 `.bc-capabilities[hidden]{display:none}`。JS 仍會初始化它（rect 全 0、進度恆 1）
  ⇒ console 0 error。section 的 96px×2 padding 一起消失 ⇒ 下方接 reviews 的留白變緊（預期）。
- **模組間距（第三批）**：`.bc-who-section` 的 `margin: 0 auto` → `clamp(56px, 9vw, 144px) auto 0`；
  推薦雙卡下緣 → `.section-title__text` 上緣實測 176 → **306px** @1440（卡片→who 上緣 80 → 210）；
  347 @1920、282 @1280、245 @1024、288 @768、229 @480、203 @320；各寬度水平溢出 0。
- **版號**：首批 `bc-components.css`／`bc-capabilities.js` `20261206a` → 第二批 `bc-capabilities.css`／
  `bc-gt-mv.css`／`bc-who.css` `20261206b` → 第三批 `bc-capabilities.css`／`bc-who.css` `20261206c`。
  ⚠ dev server 若以 `--noreload` 起，Django 4.1+ 的 cached loader 不會被檔案監看清掉 ⇒ 改版號／markup
  都不生效（static 仍會更新）⇒ 必須重啟 dev server 再驗。
- **殘留耦合（改動時必看）**：迷你版閃電 SVG 寬度 `2.622vw`／`6.405vw`（<640）的百分比基準是
  `.capabilities-anim-char`（僅 gallery 26%）⇒ `.bc-gtmv__media` 的 36.4167vw／88.96vw 一改，
  這兩個值要乘同一倍率。
- **驗證**：`manage.py check` 0 issue；`/` console 0 error；兩實例 `url(#…)` 的 4 個 id 皆存在、無重複。
