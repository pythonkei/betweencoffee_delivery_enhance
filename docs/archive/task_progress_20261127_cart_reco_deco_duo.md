# 任務進度封存 — 2026-11-24 ~ 11-28 條目（2026-11-30 因 `task_progress.md` 超標而移出）

> 來源：`task_progress.md`「最近任務」段。移出原因：加入 2026-11-30「/bean_menu/ BEAN 數量小字」條目後
> 文件 13.5K > 11.7K 門檻（`scripts/docs_size_check.py`）⇒ 依規則把較舊的細節段移到此檔，
> `task_progress.md` 只留一行索引。內容原文照搬（未改寫）。

**全頁 MENU 第一~七輪微調（文案／英文加大／logo 一致／紙框改正圓／關閉鈕白 X）— ✅ 2026-11-28（待部署）**

- 現況：紙框正圓（`--bc-fm-d`）＋關閉鈕白 X；`bc-fullmenu.css?v=20261128h`。
  各輪細節 → `docs/archive/task_progress_20261128_fullmenu_r{1,2,34,5,6,7}.md`。

**`/bean_menu/` header 改用 `.bc-coffee-title` 巨型字模組（大字 `BEAN`）— ✅ 2026-11-28（待部署；無 migration）**

- `partials/bc_coffee_title.html` 參數 `ct_word`／`ct_bg`；banner 版面數字在 `bc-coffee-title.css [J]`。
  細節（共用化、舊 banner 移除清單、量測值）→ `docs/archive/task_progress_20261128_bean_menu_title.md`。

**滑出購物車「推薦咖啡豆」＋卡片兩段式加購 — ✅ 2026-11-27（十六輪微調；待部署；無 migration）**

- 現況：`<992px` 商品列下方 snap 列、`≥992px` 抽屜左緣外掛 320px 側欄；API `/cart/recommendations/`、`/cart/add/<id>/bean/`；
  版號 `bc-components.css?v=20261128j`、`bc-slideout-cart.js?v=20261128a`。
- 十六輪參數與踩雷（`scroll-padding-inline`、`0fr`＋`inert`、`_recoOpenKey` 單開）→ `docs/archive/task_progress_20261128_cart_reco.md`。

**about 頁兩格 Rive 咖啡液（`.bc-deco-duo` 左右各 50%）— ✅ 2026-11-26（待部署）**

- ⚠ PNG 已由使用者線上工具重製 → **不要再跑 `scripts/bake_deco_flat_png.py`**（會覆蓋成品）；換 partial 濾鏡／版面後要重啟 runserver。
- 版號（`bc-brand-stage.css?v=20261126d`／`bc-deco-rive.js?v=20261125f`／PNG `?v=20261126g`）與八輪沿革 → `docs/archive/task_progress_20261126_deco_duo.md`。

**全頁 MENU 覆蓋層 `.bc-fm`（11-24）與首頁捲動式頁尾 `.bc-sf`（11-24 第二輪）— ✅ 待部署**

- 細節：`docs/archive/task_progress_20261124_fullmenu.md`、`docs/archive/task_progress_20261124_bc_sf.md`
  （`.bc-attract-buy` ORDER→MENU、白紙框、`difference` 反相、焦點圈／`inert`／鎖滾動；`--bc-sf-p` 公式、300svh＋sticky pin）。

**回歸複驗點（自 `task_progress.md`「未完成 / 待做」移出，2026-11-30）**

- `/coffee_menu/` 首屏定版（1440×900）：featured 230／word 279–637／插畫 208–708／第一排商品 734，hold 978；
  `bc-coffee-title__kicker` **不應存在**（11-20 移除，復原＝把 `<p>` 貼回 `__stage`）、`__featured` 文案＝`Line up: Featured`。
- `/coffee/<id>/`：`bc-coffee-dirs.css?v=20261119i`（鄰杯帶 v9）、`bc-coffee-ring`（字輪 1.4×、上距 clamp、無 2020 開場）。
- `/about/`：`bc-sticky-mv`＋遮罩 75%、`bc-catch` 字體輪播、`bc-coffee-ring` 在 sticky 下方。
- 首頁：照片視差＋第 3 格影片輪播、品牌舞台天氣位置、環形照片列 hover／拖曳、who 模組（`bc-who.css?v=20261114e`）。
- 其他：`/bean/<id>/` 氣泡、浮動購物車 SVG＋`ORDER` 間距、next-link `( NEXT )` 常駐上捲、migration `0081`–`0085` 已套用。

