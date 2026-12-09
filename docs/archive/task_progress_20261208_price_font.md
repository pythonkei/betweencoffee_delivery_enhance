# 價格數字字型全站統一 `Noto Sans TC`（2026-12-08，已上線 `68754aeb`）

> 自 `task_progress.md` 封存（2026-12-09，控 docs 尺寸）。現況摘要留在 `task_progress.md`。

- 指示：「訂單頁（order_confirm）的價格數字字型要跟產品頁一致」。
- 根因：產品頁價格 `.price` 繼承內文 `Noto Sans TC`；但訂單頁價格掛在 `.h5`／`h5`／`h3` 節點上，
  `style-bootstrap.css` 對這些標題給 `font-family:"Josefin Sans", ...` ⇒ 同一區塊「$117」是 Noto、
  其他金額（`$109.00`、`HK$ …`）變 Josefin，視覺不一致。
- 修正（只換字型，字級／字重／顏色／字距全不動）：`static/css/bc-components.css` 新增價格字型段
  ——`.bc-price` ＋白名單（`.price`、`.bc-cart-item-price`、`.bc-cart-total-amount`、
  `.bc-checkout-item-total`、`.bc-order-collapse__total`、`.bc-summary-value`、`.bc-summary-discount`、
  `.bc-summary-total-value`、`.order-total-price`、`.pending-order-warning-item-price`）
  一律 `font-family:"Noto Sans TC", Arial, sans-serif`。
- 模板／JS 補 `.bc-price`：`order_confirm.html`（商品價×2、`#bc-subtotal-amount`、`#bc-total-amount`）、
  `fps_payment.html`／`cash_payment.html`（各 4 處）、`order_payment_confirmation.html`、
  `queue-manager.js`、`renderers-v2/{completed,payment-pending,preparing,ready}-orders-renderer-v2.js`
  （staff 模板同步補 `?v=20261208a`）。
- 版號：`bc-components.css?v=20261206a → 20261208a`（`betweencoffee_delivery/base.html`、
  `templates/admin/audit_log.html`）。
- 實測：本機 390／1440 訂單確認頁全部價格節點＝`Noto Sans TC` 400（商品價 13.2／14.67px、
  小計・總計 14.67px、桌面 20px），截圖無字型跳動；live 注入 `.h5.bc-price`＝Noto／純 `.h5`＝Josefin
  （未誤傷其他標題）；`/coffee/1/` `.price` 26px/400 不變、console 0 error、`manage.py check` 0 issue。
  部署 `dep-dcbs87tg1s2s73eagrv0`（自動觸發，08:49 live）。
