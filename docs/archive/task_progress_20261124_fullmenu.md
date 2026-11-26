# 全站「全頁 MENU」覆蓋層 `.bc-fm`（移植 gekkan-nakazakicho `.design-canvas__modal`）— 2026-11-24 完成

> 從 `task_progress.md` 封存的完整段落（2026-11-25 因該檔達 12KB 上限而移出）。
> 狀態：待部署（live 尚未含此覆蓋層）。

- 入口：右側 `.bc-attract-buy` 長條由 `ORDER` 改 **`MENU`**（開啟時文字換 `CLOSE`、邊框轉金）；
  `nav.html` 加 `data-bc-menu-open`＋`aria-controls`／`aria-expanded`。新檔 3 支：
  `partials/bc_fullmenu.html`、`static/css/bc-fullmenu.css`、`static/js/bc-fullmenu.js`（`?v=20261124a`）。
  base.html：CSS 接在 `bc-attract.css` 後、partial 接在 `cart/slideout_cart.html` 後、JS 接在 `bc-slideout-cart.js` 後。
- 版面（使用者決定「C. 混合」＝黑面板 `#0e0e0e` ＋中央白紙框）：`#bc-fullmenu` z-index **99995**；
  白紙框 62%×45% 置中 → 實測 1440 `[274,248,893,405]`、1024 `[195,211,635,346]`、390 `[59,127,273,591]` ＝原站值。
  6 個 `%` 絕對定位標籤（第 2、4 個直書、品牌故事空心）＋`mix-blend-mode: difference` ⇒ 白字壓到白紙框自動反相成黑字。
  文字用 Noto Serif TC＋`--bc-font-akzidenz`，**無新增字型／圖片素材**。
- 動畫（照原站逐幀）：紙框 opacity 0→1＋scale .9→1、1s `cubic-bezier(.4,.4,0,1)`、delay .3s；
  標籤 1.5s、位移 ±30px、delay `.8／.9／1s` 交錯；hover `scale(.95)`（.6s 進／.3s 回）。
  delay 只寫在 `.bc-fm.is-entering`（JS 於開啟 2.6s 後移除）⇒ 之後 hover 不會被入場 delay 拖慢（純 CSS 做不到）。
- 行為：Esc／點空白處／右上 45×45 圓鈕／MENU→CLOSE 皆可關；焦點圈（長條＋圓鈕＋6 標籤）、
  `.bc-page-content`／`#ftco-navbar`／`.bc-navbar-brand-fixed`／購物車抽屜 `inert`、關閉還原焦點、`aria-expanded`、
  開選單鎖滾動（`_unlockScroll` 偵測 `body.bc-cart-open` 讓位）、與購物車雙向互斥、`pageshow` 清殘留 class、
  `prefers-reduced-motion` 只淡入不做位移／縮放。
- 實測（dev :8082）：1440／1024／390 皆 0 橫向溢出、標籤互不重疊也不出界、`document.fonts.check` 三支字型皆 true、
  Tab／Shift+Tab 焦點圈正確循環、hover 實測 `matrix(0.95,…)`＋`0.6s`、console 0 error、`manage.py check` 0 issue；
  `/`、`/about/`、`/coffee_menu/`、`/bean_menu/`、`/accounts/login/` 皆 200 且含覆蓋層（原站手繪字 SVG 不可重用 → 改中文襯線＋英文小字＋空心字）。
