# 全頁 MENU 第三、四輪（2026-11-28）細節封存

> 由 `task_progress.md` 移出（2026-11-28，第五輪完成時）。只保留歷史量測數據，現況請看 `task_progress.md`。

## 第四輪：全頁 MENU 所有英文文字加大 — commit `9bc200e3`（2026-11-28）

- 使用者指示：「修改全版選單將所有英文文字加大」⇒ 只動 `static/css/bc-fullmenu.css` 的 `.bc-fm__item-en` 字級
  （中文標籤字級、位置、顏色、字距全部不動）。
- 桌機（≥992）：`max(0.72rem, 0.3em)` → `min(max(0.9rem, 0.34em), 0.78em)`；`--5`（購物車）`0.8rem` → `min(max(1rem, 0.38em), 0.78em)`。
  手機（≤767）：`max(0.68rem, 0.28em)` → `min(max(0.85rem, 0.32em), 0.78em)`；`--5` `0.78rem` → `min(max(0.95rem, 0.34em), 0.78em)`。
- **`min(…, 0.78em)` 是「英文 ≤ 中文 78%」護欄**：實測 992px 時「會員中心」中文僅 16px，
  純用 rem 下限會讓 MEMBER 與中文幾乎同大（ratio 0.90）⇒ 加護欄後為 12.48px（0.78）；大字如 COFFEE 不受影響。
- 實測字級（Playwright / 8081，全頁選單開啟後 computed font-size）：
  - 1440×900：COFFEE 24.48／BEANS 14.4／MEMBER 14.4／ORDERS 14.4／CART 16（第二輪為 21.6／12.48／11.52／11.52／12.8）。
  - 992×900：16.86／14.4／12.48（護欄生效）／14.4／14.98；768×1024：14.62／14.22／11.98（護欄）／14.18（護欄）／14.79（護欄）。
  - 390×844：12.47／12.47／10.34（護欄）／12.47／13.38；EN 右緣最遠 287（< 390）、底部 770（< 844）⇒ 不溢出、`overflowX 0`。
- 版號：`bc-fullmenu.css ?v=20261128d → e`（`base.html:86`；`bc-fullmenu.js` 未改不動）。
- `manage.py check` 0 issue、console 0 error；關閉鈕仍可關（`[hidden]`＋`body.bc-menu-open` 移除）。

## 第三輪：選單頁 header 文案／桌機 nav logo 縮小／全頁 MENU 三項微調 — commit `29c70437`（2026-11-28）

- `Line up: Featured`（`partials/bc_coffee_title.html`、兩頁共用）、`.bc-navbar-brand-fixed` 48 → 44px（≥992）、
  標籤 hover 移除 `scale(.95)`、刪紙框「Hong Kong · Coffee Stand」、`.bc-fm__mark` 加大＋字距 −0.04167em。
- 實測數據見 commit message 與第四輪同法量測。
