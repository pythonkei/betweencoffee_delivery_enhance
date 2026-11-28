# 全頁 MENU 覆蓋層第一輪（2026-11-28 封存）

> 從 `task_progress.md` 移出（保持活文件在 11.7K 以內）。現況摘要見 `task_progress.md`。

**全頁 MENU 覆蓋層三項調整（英文改 Logo 字樣／移除品牌故事／購物車加大）— ✅ 2026-11-28 完成（待部署；無 migration）**

- 使用者指示：「修改全版選單（`partials/bc_fullmenu.html`）——所有英文文字替換成 logo 字樣、縮小各字母間距、
  移除品牌故事、購物車文字加大」。
- **英文文字＝Logo 字樣**：`.bc-fm__item-en`（COFFEE／BEANS／MEMBER／ORDERS／CART）與紙框小字
  `.bc-fm__mark-sub`（HONG KONG · COFFEE STAND）改 `font-family: 'Mogra'`（＝左上角 logo 同一支，base.html 已載入）、
  `font-weight: 400`（Mogra 單一字重，沿用 500 會變偽粗體）、`letter-spacing: 0.26em／0.32em → −0.04167em`
  （＝ logo 的 −2px ÷ 48px，`bc-components.css:138`）、維持 uppercase；中文一律不動。
  字面高度差異靠 Mogra capHeight 0.703em 補平，故 `font-size` 未改。
- **移除品牌故事**：刪掉 `--3`「品牌故事 / About」（含 `.bc-fm__item--outline` 空心字規則與手機 stroke-width 覆寫）
  ⇒ 標籤 6 → 5、序號遞補 `--4→--3`（會員中心直書）、`--5→--4`（我的訂單）、`--6→--5`（購物車）；
  三個斷點（≥992／≤991／≤767／矮螢幕）的座標與字級全部照新序號重寫。
- **版面重排**（移除後左下會空）：`--4` 我的訂單由右半邊 `77%／69%` 移到原品牌故事位置 `9.5%／52%`
  （平板紙框左緣 17% 會切到末字 ⇒ `≤991px` 貼左 `3%`；手機 `≤767px` 移到紙框下緣外 `3.5%／87%`，
  與右下「購物車」成底部一列）。避開 `mix-blend-mode:difference` 在紙框邊緣被切半的問題。
- **購物車加大**：桌機 `clamp(.95rem,1.35vw,1.35rem) → clamp(1.2rem,1.85vw,1.95rem)`（@1440 = 26.6px）、
  手機 `clamp(.8rem,3.4vw,1rem) → clamp(1rem,4.4vw,1.3rem)`（@390 = 17.2px）；英文小字同步微升
  （`.bc-fm__item--5 .bc-fm__item-en`：桌機 0.72rem／手機 0.68rem），仍小於中文。
- 版號：`bc-fullmenu.css?v=20261124b → 20261128a`（JS 未動，維持 `20261124a`）；`base.html` 註解同步改「5 個標籤」。
- 實測（Playwright）：`1440×900` 五顆標籤位置／Mogra 生效／`letter-spacing: −0.78px`（COFFEE 18.7px）；
  `1024×768`、`768×1024`、`390×844`、`375×667` 全部 `inView`、`overflowX 0`；點「購物車」⇒ menu 關閉
  ＋抽屜 `open`；`/bean_menu/`（BEAN 大字 620 高）、`/about/` 選單正常；`manage.py check` 0 issue、
  `makemigrations --check` clean、console 0 error。
- 同批另把「購物車推薦」歷史段封存到 `docs/archive/task_progress_20261128_cart_reco.md`。
