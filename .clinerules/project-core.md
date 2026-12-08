# Between Coffee — 專案核心（自動注入精簡版）

> 歷史在 `docs/archive/clinerules_history_20261014.md`；導覽 `docs/INDEX.md`。

## 0. AI 工作守則（省 token / 加速，優先遵守）

1. **先搜後讀**：先 `grep -n` 或 search 取得「檔案:行號」，再 `read_files(start_line, end_line)` 只讀該段。**不要整檔讀 > 500 行的檔案**。
2. **預設不讀**：`docs/archive/**`、`docs/reports/**`（一次性報告）、`task_progress.md` 歷史段、`node_modules/**`、`media/**`、`*.log`、`_herocmp/**`、`js_analysis_report/**`。
3. **讀文件順序**：`docs/INDEX.md` → 對應「活文件」→ 原始碼。Memory Bank 只在需要系統全貌時讀 `04` / `05`（各 ≤3KB）。
4. **單次驗證迴圈**：改完 → `python3 manage.py check` → 前端才加跑一支 CDP 腳本 + 看 console error。**不要重跑整套驗證**，除非使用者要求回歸。
5. **併發工具**：獨立的讀取／搜尋／指令放在同一輪呼叫，不要一問一答。
6. **回報格式**：結論 + `檔案:行號`；不貼大段程式碼、不重述已完成事項。
7. **改檔前**：先 grep 同類命名／既有 class，沿用 `.bc-*` 命名與既有元件，不新增樣式體系。
8. **改文件後**：跑 `python3 scripts/docs_size_check.py`；超標就把歷史段移到 `docs/archive/`，只留現況摘要。

## 1. 專案與部署

- **專案**：Between Coffee 咖啡店外帶網站＋訂單製作管理系統（單店、輕量）。
- **技術棧**：Django 4.x + PostgreSQL + Django Channels（InMemoryChannelLayer，無 Redis）+ DRF + Bootstrap 5 + Vanilla JS ES6；Celery 以 **MockCelery** 同步降級。
- **模組**：`eshop/`（商品/訂單/支付/隊列）、`cart/`、`socialuser/`、`restaurant/`、`core/`。
- **Live**：https://betweencoffee-delivery-enhance-v1.onrender.com/ ｜ GitHub：`pythonkei/betweencoffee_delivery_enhance`
- **部署**：Render Docker（service `srv-d8jce6rtqb8s73897t4g`、singapore、free）。
  ✅ autoDeploy 2026-12-07 重啟（commit 觸發）→ push 即部署；重啟前已 push 的需手動按一次。
- **版本狀態**：live＝`0f42d2e3`（12-08 14:53、待部署 0）：首頁新增 `.bc-deco-who` 置中區塊
  （上層 about 同款雙杯 Rive＋下層 who 文字動畫；`bc-deco-who.css?v=20261208a`／`bc-who.js?v=20261208a`
  多實例化／`partials/bc_deco_duo.html`＋`bc_who_content.html` 抽為共用 partial）；前次＝價格字型
  全站統一 Noto Sans TC（`bc-components.css?v=20261208a`）＋bc-lineup 手機／平板插畫 -10%＋自動播放。

## 2. 核心業務

- **狀態機**：`pending → payment_pending (FPS/現金) → paid → waiting → preparing → ready → completed`
- **支付**：PayPal／Alipay 全自動（`process_payment_success()`／`alipay_callback()`）；FPS、現金半自動（`confirm_fps_payment()`／`confirm_cash_payment()`）。
- **模型關係**：`OrderModel → CoffeeItem/BeanItem (M2M) + CoffeeQueue (1:1)`；`CoffeeQueue → Barista`；`CustomerLoyalty → user`。
- **營運參數**：2 台咖啡機、2 名員工、同時最多 4 杯。

## 3. 關鍵檔案

| 檔案 | 用途 |
|---|---|
| `betweencoffee_delivery/settings.py` | 全站設定（WhiteNoise、CHANNEL_LAYERS） |
| `eshop/models/order.py`、`eshop/models/base.py` | 訂單／商品模型 |
| `eshop/order_status_manager.py`、`eshop/queue_manager_refactored.py` | 狀態流轉／隊列 |
| `eshop/serializers.py` | 訂單序列化（選項顯示的第一層） |
| `eshop/views/payment_views.py`、`eshop/consumers.py` | 支付／WebSocket |
| `static/js/websocket-core.js` | 前端 WS 三層架構底層 |
| `static/js/staff-order-management/base-order-renderer-v2.js` | 員工端渲染器基底 |
| `static/css/bc-components.css` | 品牌元件庫（`.bc-btn` / `.bc-input` / `.bc-card` / `.bc-order-collapse`） |
| `bc-lineup.css/js` | 首頁「推薦頁面」雙卡（緊接品牌舞台 `[2b]`；原 `bc-recommended-pages`） |
| `bc-home-service.css/js`、`partials/bc_home_service.html` | 「咖啡豆製程」捲動模組（clip-path 膠囊→滿版、4 段輪播）：`/about/` `.bc-search` 下方 |
| `bc-brand-stage.css/js`、`partials/bc_brand_stage{,_hero}.html` | 首頁／about 共用「品牌舞台」（時鐘＋環形照片＋跑馬燈＋社群；grid-area 版面） |
| `bc-photoarea.css/js`、`partials/bc_brand_stage_hero.html` | 首頁 hero 背景照片視差（hicard）：黑蒙版 **75%**、落點洗牌；`docs/home-photoarea.md` |
| `bc-catch.css` | `/about/` 品牌宣言字體輪播（3 行×4 字體、step-end 硬切；`.bc-reviews-section` 下方） |
| `bc-deco-who.css`、`partials/bc_deco_duo.html`＋`bc_who_content.html` | 首頁 `#bc-deco-who`：上層雙杯 Rive（about 同款）＋下層 who 文字動畫，兩層皆頁面置中；`bc-who.js` 多實例、`bc_who_content.html` 吃 `wwa_sfx` 加 SVG id 後綴 |
| `bc-sticky-mv.css/js`、`static/media/hero_00~06.webm` | `/about/` 首屏 sticky 影片＋產品照輪播（100svh、黑遮罩 75%；換片覆蓋同名檔）。`docs/about-sticky-mv.md` |
| `bc-coffee-ring.css/js` | 字輪模組（原 `bc-popeye50`）：about＝`#bc-sticky-mv` 下方（loader→2020→2026）；`/coffee/<id>/`＝商品主區下方（`--detail`＝字級 1.4×＋頂距） |
| `eshop/models/shop_items.py`、`static/js/bc-coffee-comment.js` | 咖啡／咖啡豆詳情頁氣泡（`measure_bubble_geometry()`＋6 落點） |
| `bc-next-link.css/js`、`partials/bc_next_link.html` | `/coffee/<id>/` 頁尾「前往咖啡豆選單」面板（daisheng：進場放大淡入／hover 1.1；置於 `</footer>` 後） |
| `bc-coffee-title.css/js`、`partials/bc_coffee_title.html` | `/coffee_menu/` 首屏「COFFEE」大字（und-ny：拆字＋托住＋滾掉）＋插畫 `.svg-bg` 同套互動 |
| `bc-coffee-dirs.css/js`、`partials/bc_coffee_dirs.html` | `/coffee/<id>/`「上一杯／下一杯」帶（未 hover `brightness(.4)`、≥992 置中、≤767 隱藏） |
| `bc-blob-reveal.css/js`、`partials/bc_blob_reveal.html` | `/about/`「膠囊揭幕」（union-tec 移植，`.bc-fujiya-photo` 上方）：clip-path 膠囊收合＋巨型膠囊連結＋右欄照輪播 |
| `bc-mask-hero.css/js`、`partials/bc_mask_hero.html` | `/about/`「窗口拼貼」主視覺（seiwaceramics 移植）：CSS sticky 取代 GSAP pin、`--bmh-p` 3 層視差、7s 換圖 |
| `bc-shop-footer.css/js`、`partials/bc_shop_footer.html` | 首頁捲動式頁尾（seiwaceramics）：300svh＋sticky pin、`--bc-sf-p` 驅動換位、資訊列最後一屏才捲入 |
| `bc-fullmenu.css/js`、`partials/bc_fullmenu.html` | 全頁 MENU 覆蓋層（gekkan）：z 99995、黑面板＋白紙框 62%×45%、5 個 `difference` 標籤；開關＝`.bc-attract-buy`（MENU ⇄ CLOSE） |
| bc-scroll-cue.css/js＋partials/bc_scroll_cue.html | 首頁 SCROLL 提示：貼第一屏下緣；≥1200 對準 bc-yama 球心（`--bc-yama-ball`／`--bc-yama-inset-r`）／<1200 左下；球＝`--bc-yama-lift`；無圓框、字重500、箭頭18px、距bar 6px、捲 100px 淡出；連 #bc-lineup |

## 4. 開發規範

- Python：flake8 + black + isort（`pyproject.toml`）；JS：ES6 class；CSS：`bc-` 前綴、BEM-ish。
- **字型**：中文一律 `Noto Sans TC`（`Noto Serif TC`／`JP` 停用）；英文 `Josefin Sans`／`trade-gothic`／`Akzidenz Grotesk Pro` 堆疊末端留 `"Noto Sans TC"` 後備；Logo `Mogra`。
- Commit：`feat|fix|docs|style|refactor|test|chore`；分支 `main`（生產）/ `develop` / `feature/*` / `bugfix/*`。
- **前端版號**：WhiteNoise 快取 1 年 → **改任何 `static/js/*.js`、`static/css/*.css` 必須同步升 `?v=`**（`YYYYMMDDx`，同日多次改換字母）。影片例外：`views._mv_versioned_static()` 自動加 `?v=<mtime>`，換 `hero_*.webm` 直接覆蓋同名檔即可。
- 前端改動完成定義：`manage.py check` 0 issue + 實際載入頁面無 console error + 目標尺寸/狀態實測。

## 5. 常見任務速查

- **新增商品選項顯示**（如濃度／烘焙／茶種）：① `eshop/serializers.py` 的 `serialize_order()` items mapping → ② `base-order-renderer-v2.js` 的 `_renderItemOptions()` → ③ 子渲染器若硬編碼選項 HTML 也要改 → ④ `common-utils.js` 的 `renderOrderItems()`。
- **選項行樣式**：`.bc-options-row`（flex/wrap/gap 8）+ `.option-item`（nowrap）+ `.ov`（白字）。
- **自訂選項組**：資料驅動（Admin），新增選項只需 3 檔＋1 migration。
- **首頁區塊順序**：`index.html` 檔頭註解 `[1]…[2b]`＝實際 DOM 順序。`[2b]` 推薦雙卡必須**緊接** `<section class="hero bc-brand-stage-hero">`（模組自帶 `#0e0e0e` 底）。
- **首頁隱藏品牌舞台社群列**：只在 extra_css 寫 `.bc-brand-stage-hero #bc-stage-socials{display:none}`，不改 partial（about 頁要保留；原因見地雷段）。
- **全頁 MENU 項目**：`partials/bc_fullmenu.html` 加 `.bc-fm__item` → `bc-fullmenu.css` 三斷點寫 left/top/font-size → 直書 `--vert`。
- **詳情頁氣泡（咖啡／咖啡豆）**：資料在 `CoffeeItem` / `BeanItem` 的 `staff_comment_1~3`＋`bubble_pos_1~3`（`tl/ml/bl/tr/mr/br`）；幾何欄位由 `measure_bubble_geometry()` 存檔時自動量測（換照片重算）。

## 6. 除錯速查

- **WebSocket**：`asgi.py` → `settings.CHANNEL_LAYERS` → `eshop/consumers.py` → `eshop/routing.py` → `static/js/websocket-core.js`。
- **支付**：環境變數（`PAYPAL_CLIENT_ID` / `ALIPAY_APP_ID`…）→ `payment_views.py` → `paypal_utils.py` / `alipay_utils.py` → `order_status_manager.py`。
- **選項不顯示**：serializer 是否 mapping `strength_level_cn`；子渲染器是否硬編碼；欄位名（API 給 `strength_level`，渲染器讀 `strength_level_cn || strength_level`）。

## 7. 已知地雷（踩過）

- **Rive 圖示（首頁四步）**：`intro` 是唯一會走到「完整圖示」的 timeline；`hover` 播完停在起始姿勢、`off` 是空白線稿。**不可 `stop()`/`scrub()`**，只能 `play()`；one-shot 播完會自動 dispose，再 `play()` 會從 frame 0 重來。
- **浮動購物車** z-index 必須 ≥ 100000（`.bc-attract-buy` 為 99999 且熱區有負 margin）。
- **全頁 MENU 層級**：`#bc-fullmenu`99995 ＜ `.bc-attract-buy`99999 ＜ `#bc-floating-cart`100000 ⇒ 選單開時後兩者靠 `body.bc-menu-open` 隱藏；入場 delay 只掛 `.bc-fm.is-entering`（JS 2.6s 後移除），否則 hover 被拖慢。
- **`.bc-attract` 負 margin** 會讓「外層盒」與「可見長條」差 24px，量測一律量可見元素。
- **Render free plan** 無 Redis：不要引入需要 Redis 的功能；Celery 任務同步執行。
- **Migration 編號**：`python3 manage.py makemigrations --check` 必須乾淨；資料搬移用 data migration，不在 view 裡寫死。
- **`hidden` 在品牌舞台無效**：bc-brand-stage.css:230 `#bc-brand-stage .bc-stage-socials{display:flex}`(1,1,0) 壓過 UA `[hidden]`(0,1,0) → 要隱藏得寫作者 CSS。
- **`#bc-brand-stage` 是明確 `grid-area` 版面**：藏掉一列（社群列 `grid-area:6/3/7/7`，≤991px 為 `grid-column:1/7`）整列連 `padding-top` 一起消失，下方自動上移，不必補留白。
- **新增 CSS／JS 檔要跟引用它的模板同一次 commit**（曾漏 `bc-catch.css` → 正式站 404）。
- **大型原始素材不進版控**：`ani_{coffee,bean}_apng.png`、`hero_bg.mp4`（81MB，**勿刪**）、`recommended-pages/` 底線暫存變體皆列 `.gitignore`；頁面用 `recommended-pages/title-*.png`。
- **商品圖走 `get_index_image()`**：`image_index` 空 → fallback 詳情圖（`860×1100`），列表圖 `840×1200`；同 3:4 `contain` 盒下杯身寬差 40%。**補 `image_index`（data migration），不要針對單品加 CSS**。
- **`/about/` 首屏輪播品項＝`views.About` 的 `MV_EXCLUDE_IDS`**（現為 `{7}` → 5 張）；`series_coffees` 仍是完整 6 筆。改常數，不要在模板加 `{% if coffee.id != 7 %}`。

## 8. 文件導覽

| 想做什麼 | 讀哪個 |
|---|---|
| UI/UX 規範 | `.clinerules/uiux-core.md`（已注入）／細節 `docs/uiux-full-reference.md` |
| 系統現況／待辦 | `betweencoffee_memory_bank/04_SYSTEM_STATE.md`／`05_PRIORITY_TASKS.md` |
| 當前任務進度 | `task_progress.md`（只留現況） |
| 歷史決策／舊任務 | `docs/archive/**`（僅 grep） |
| 重複流程 SOP | `.cline/skills/`（按需載入） |
