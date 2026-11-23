# 封存：`/coffee_menu/` 首屏標題（Line Up 隱藏／[Line up]: Featured／間距）— 2026-11-20

> 2026-11-21 由 `task_progress.md` 移出（該檔超過 11.7K 上限），內容原樣保留。
> 現況摘要（一行）見 `task_progress.md` 的「最近任務」指標行。

**`/coffee_menu/` 首屏標題：隱藏直排 `( Line Up )` ＋ 小標改「[Line up]: Featured」 ＋ 再加大上間距 ＋ 收窄商品列表上緣間距 — 2026-11-20 完成並定版（本地驗證，待部署）**

- ① **隱藏直排 `( Line Up )`**：`partials/bc_coffee_title.html` 移除 `p.bc-coffee-title__kicker` 節點
  （`bc-coffee-title.css` 的 [H]／[H1] 規則與動畫**保留**，只要把那段 `<p>` 貼回 `__stage` 就能復原；
  `bc-coffee-title.js` 的 `attached` 陣列本來就跳過 null，JS 不需改）。
- ② **小標文案**：`p.bc-coffee-title__featured` 由 `Featured` → `[Line up]: Featured`（線索併進小標）。
- ③ **桌面與頂部間距**：banner 是 `height:500px` 固定高、字組靠 `__pin` 的 `place-items:center` 置中
  ⇒ 500px 時巨型字頂只離固定導覽列（140px）31px，`Featured`（top 122）整個被導覽列蓋住。
  在 `coffee_menu.html` 的 inline `<style>` 加 `@media (min-width:992px){ .subpage-banner-h500.bc-banner-bgonly{height:620px} }`
  （**加高 banner 而非往下推字**：置中 ⇒ 整組下移 60px、上下留白等量，插畫 499px 仍完整落在 banner 內）。
- ④ **2026-11-20 第二輪「再與頂部增加間距」**：不再動 banner 高度，改在 `bc-coffee-title.css` 的
  `[B]` 托住層 `.bc-coffee-title__pin` 加 `padding-top`（≥992px 96px／≥768px 64px／其餘 48px）
  ⇒ 置中內容再下移 48／32／24px（上內距把內容盒壓短、置中點下移一半）。
  **選 padding 而非 translate 的理由**：`offsetTop` 相對 offsetParent 的 padding edge，會跟著變大
  ⇒ `measure()` 用 `word.offsetTop` 算的 `geo.lift`（出場要走多遠）自動含這段位移，字才跑得乾淨。
- ⑤ **「與 ftco-subpage-section 咖啡產品列表縮小間距」**：banner 底到第一排商品原本多了
  `.bean-mix-grid` 的 `padding:2rem 0` 上內距 ⇒ `coffee_menu.html` inline 加
  `.coffee-mix-grid > .bean-mix-grid{padding-top:0}`（只綁 coffee_menu 獨有的 `.coffee-mix-grid` 外框，
  `/bean_menu/` 實測仍為 32px，未受影響）。
- 版號：`bc-coffee-title.css` `?v=20261118j` → `20261120a`（第一輪）→ `20261120b`（本輪）。
- 首輪實測（1440×900）：banner 620、word 231–589、featured 182、插畫 160–660；1920／1600／1280 同值，
  1024／992 字級 409.6／396.8px 在框內；768／390 維持原樣（banner 500／320、word 158–282）；hold＝978。
- 本輪實測（1440×900、0 console error、`scrollW`＝視窗寬）：featured 230、word 279–637、插畫 208–708
  （banner 100–720）、第一排商品 `.menu-wrap` 734（原 766）／圖 781；992 為 featured 256、word 299–617；
  768 為 featured 198、word 231–477；390 為 featured 164、word 182–306，商品 394。捲動 hold 仍 978，
  scroll 1700 時 word bottom −85（完全離開，出場距離未被 padding 破壞）。
- ⚠ 教訓：`{# #}` **不支援跨行**，跨行註解會把內文印在頁面上（本次一度洩漏，已改 `{% comment %}`）。

