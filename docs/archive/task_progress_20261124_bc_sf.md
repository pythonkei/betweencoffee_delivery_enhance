# 首頁捲動式頁尾 `.bc-sf`（移植 seiwaceramics `.shopify-section-footer`）— 2026-11-24 第二輪完成

> 從 `task_progress.md` 封存的完整段落（2026-11-25 因該檔達 12KB 上限而移出）。
> 狀態：待部署（live 尚未含此模組）。

- 位置：`index.html` 的 `bcc_footer` block → `include 'partials/bc_shop_footer.html'`（原為空）；
  `extra_css`／`extra_scripts` 各加一行（版號 `?v=20261124a`）。新檔 3 支：
  `partials/bc_shop_footer.html`、`static/css/bc-shop-footer.css`、`static/js/bc-shop-footer.js`。
- 版面（原站 1440×900 實測換算）：footer 300svh／min-height 1920px、`.bc-sf__stage` sticky pin 一屏；
  左上品牌敘述標語（`.bc-sf__tagline-text`：15rem／.95rem／行高 2.1／justify）、中央 275px 方框 3 張照、
  左下資訊列（膠囊鈕 登入・會員中心・購物車／子選單 咖啡選單・咖啡豆選單・我的訂單・關於我們）、版權／社群／回頂端。
- 互動：JS 只算 `p = clamp01(-rect.top / (height - vh))` → `--bc-sf-p`（一個 rAF、一次 rect、一個變數），
  其餘位移全在 CSS `calc()`（背景底片輪／中央方框輪）。資訊列是 footer 的絕對定位子元素 ⇒ 最後一屏才捲進畫面。
- 第二輪指示（2026-11-23）：① 左上標語改整段品牌敘述；② 移除右下 `{ Between }` 大字（連 `--bc-sf-off` 一併刪）；
  ③ 會員中心／購物車放大（`.bc-sf__pill--lg`，登入維持小顆）＋購物車改開滑出面板
  （`data-bc-cart-open` 由 `bc-slideout-cart.js` 綁定，`href` 仍留 `cart:cart_detail` 當 no-JS 後備）；④ 移除左下公司名／地址。
- 實測 2026-11-24（dev :8082）：1440×900／1024×768／390×844 皆 0 橫向溢出、console 0 error；
  p 0→1 時底片輪 translateY 0→-1799.6px、方框輪 -566.4→0；標語與中央方框不重疊（1024：標語右 270 < 方框左 374）；
  膠囊鈕 112×39 vs 登入 60×26；點購物車 → `body.bc-cart-open`＋`.bc-cart-drawer.open`、網址不變。
