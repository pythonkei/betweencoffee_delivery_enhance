# 滑出購物車推薦咖啡豆／卡片兩段式加購（2026-11-27 完成，第一~十六輪）

> 2026-11-28 自 `task_progress.md` 搬出（該檔超標）。只查歷史細節時 grep 本檔。

**滑出購物車「推薦咖啡豆」＋卡片兩段式加購（WatchHouse `.cart-recommendations` / `.quick-add`）— ✅ 2026-11-27 完成（第五輪微調；待部署；無 migration）**

- 版面：`<992px`＝商品列下方橫向捲動列（卡片 `flex:0 0 60%`、768–991 為 `calc(50% - 6px)`、snap＋`scroll-padding-inline:24px`）；
  `≥992px`＝抽屜左緣外掛 **320px** 側欄（`position:absolute; left:0` ＋ `translateX(-100%)`、`.25s`、`transition-delay:.125s`、
  `z-index:-1`），抽屜本身 **500px**（總佔 820 不變）。
- **只推咖啡豆**：`GET /cart/recommendations/?limit=4` → `BeanItem(is_published=True)` 排除車內 `bean_<id>`、`sort_order,id`、limit 2~6；
  回傳 `{type,id,name,note,flavor,origin,price(200g),weights:[{value,label,price}],grinds:[{value,label}],grind}`；
  研磨只在 `option_grinding_level=True` 時回傳（沿用 `BEAN_OPTION_GROUPS` 定義）。簽章＝`bean:<ids>#<limit>`。
- **兩段式**：第一段 `button[data-reco-toggle]`（左「加入購物車」→ 展開後變「重量」、右價格＋方框圖示、`aria-expanded`/`aria-controls`）；
  第二段 `div.bc-cart-reco-options`（`grid-template-rows:0fr→1fr`、收合 `inert`）＝重量（`data-reco-weight`，200g/500g）
  ＋「研磨」（`data-reco-grind`，免／細／中／粗）＋確認鈕 `.bc-cart-reco-add[data-reco-add]`（右側同步目前重量價）＋`p.__msg`。
  一次只開一張（`_recoOpenKey`）；chips 只是選取（`aria-pressed`），按確認鈕才加購。
- **展開不旋轉**：方框固定 24×24（字 17px），`_toggleRecoCard()` 只把字元 `+` 換成 `×`（原 `rotate:45deg` 已移除）。
- **加入端點**：`POST /cart/add/<id>/bean/`（`weight`＋`quantity`＋`option_grinding_level`）；研磨沿用 `grinding_level` 購物車欄位，
  購物車／訂單顯示零改動；成功後清簽章 `await _loadItems()` 重算推薦。
- 樣式：無外框／無圓角／媒體不給底色；選項**純文字按鈕**（單欄、左文字右價格、未選 muted／hover 白／選中金色，`border:0`），
  群組只留 muted 小字「研磨」，且「研磨」前有 1px 髮絲分隔線（`.bc-cart-reco-options__list + .bc-cart-reco-options__header`）；
  加購鈕亦**無白色邊框**（純文字列、價格金色、`padding:6px 0`、`scroll-margin-block:12px`）；
  標題 **1.6rem**（抽屜「購物車」與「{推薦咖啡豆}」同級、數量徽章 22×22／12.8px）；
  卡名 1.25rem、資訊列 14px、chips／加購鈕 0.95rem、群組標題 14px；豆圖 `scale:.85`（**無 hover 放大**）；
  媒體與資訊列間距 6px；`prefers-reduced-motion` 全關。
- 車內文字（第四輪）：品名 1.2rem、選項列 0.975rem（標籤 0.9rem）、價格 1.2rem、「還有 N 項 ＋」0.9rem。
- 底部：結帳鈕加高（`padding:16px 24px`、`min-height:52px`）並移除 `icon-arrow-right`；小計列 `padding:6px 0 10px`、footer gap 14px。
- 清空購物車：移除 `icon-delete_sweep` 圖示，只留文字並放大（0.85 → 0.95rem）。
- 捲軸：`.bc-cart-body` / `.bc-cart-items` / `.bc-cart-reco` 一律隱藏（仍可捲動）。
- 展開第二階段後確認鈕可能落到可視範圍外 → `_toggleRecoCard()` 在 300ms 後 `scrollIntoView({block:'nearest'})`
  （桌機捲推薦側欄、手機捲 `.bc-cart-body`）；收合時側欄 `scrollTop` 回 0。
- 版號：`bc-components.css?v=20261128j`、`bc-slideout-cart.js?v=20261128a`。
- 第十三輪（2026-11-28，使用者指示）：卡片間距 20→**28px**（平板 `calc(50% - 10px)`→`calc(50% - 14px)` 對應，一屏仍 2 張）；
  桌機直排卡片間距 40→**48px**。
- 第十四輪（2026-11-28，使用者指示）：手機／平板再加大 28→**36px**（平板 `calc(50% - 14px)`→`calc(50% - 18px)`，一屏仍 2 張）；
  桌機直排維持 48px 不動。
- 第十五輪（2026-11-28，使用者指示）：手機／平板再加大 36→**44px**（平板 `calc(50% - 18px)`→`calc(50% - 22px)`，一屏仍 2 張）；
  桌機直排維持 48px 不動。
- 第十六輪（2026-11-28，使用者指示）：推薦卡展開區「重量／研磨」**選項文字**（`.bc-cart-reco-chip`）
  字重 **400 → 300**，比照購物車「杯量」列（`.bc-cart-item-option-row` 計算值 300；`button` 預設 400
  不繼承，故必須明寫）。實測（1440×900）：chips 200g／500g／免研磨／細研磨／中研磨／粗研磨 全為 300，
  購物車「杯量 正常」300 → 一致。`研磨` 群組標題（`.bc-cart-reco-options__header`）仍 500 未動。
- 第十二輪（2026-11-28，使用者指示，手機／平板）：卡片間距 12→**20px**（平板 `flex:0 0 calc(50% - 6px)`→`calc(50% - 10px)` 對應）；
  卡片列 `≤991.98` 改 `align-items:flex-start`（修「點某張卡展開重量時，其餘卡片被 stretch 拉成同高、加購列被推到最底部＝看起來全部一起展開」），
  全部收合時以 `:not(:has(.is-open))` 回到 `stretch` 保留跨卡對齊；桌機（≥992）不受影響（仍 column／gap 40px）。
- 第十一輪（2026-11-28，使用者指示）：`.bc-cart-reco-info` 列距 5→**2px**（風味／產地兩列行距 30→27px、dl 高 55→52px）。
- 第十輪（2026-11-28，使用者指示）：購物車標題與「{推薦咖啡豆}」標題 1.5→**1.4rem**（仍同級）。
- 第九輪（2026-11-28，使用者指示）：「風味.」「產地.」移除句點；`.bc-cart-reco-info` 列距 8→**5px**（風味／產地再靠近一點，欄距 12px 未動）。
- 第八輪（2026-11-28，使用者指示）：抽屜「購物車」標題 1.6→**1.5rem**、推薦區「{推薦咖啡豆}」標題 1.65→**1.5rem**（兩者仍同級）。
- 第七輪（2026-11-28，使用者指示）：推薦區字級各縮一點點 — 標題 1.75→**1.65rem**、卡名 1.4→**1.3rem**、
  群組標題 0.95→**0.9rem**、展開鈕／chips／加購鈕 1.05→**1rem**（價格字級跟著鈕走）；資訊列 0.95rem 未動。
- 第六輪（2026-11-28，使用者指示）：豆圖 `scale` 0.85 → **0.8075**（再縮 5%）、卡片 `gap`（媒體 ↔ `__footer`）6 → **3px**、
  `__footer` `gap`（豆名 ↔ 資訊列 ↔ 分隔線）12 → **16px**。
- 第五輪（2026-11-27，使用者指示）：推薦區字級全數再放大 — 標題 1.6→**1.75rem**、卡名 1.25→**1.4rem**、
  資訊列 14→**15.2px（0.95rem）**、展開鈕／chips／加購鈕 0.95→**1.05rem**、群組標題 0.875→**0.95rem**、
  `__msg` 0.8125→**0.875rem**；`__icon` 24→**26px**、glyph 17→**18px**；選項列 padding `6px 0`→**`7px 0`**。
  並移除點擊後瀏覽器預設的白色圓角焦點框（`:focus`/`:focus-visible` 一律 `outline:none;box-shadow:none`，
  比照 `.bc-option-btn` 作法，鍵盤操作不受影響）。
- 實測 1440／390：桌機抽屜 500、側欄 320、卡 271、media→資訊列 6px、「研磨」分隔線 1px rgba(255,255,255,.14)、
  豆圖 scale 固定 0.85（無 hover 規則）；品名 19.2px、選項列 15.6px、價格 19.2px；結帳鈕高 52px 且 0 個 `<i>`；
  小計列高 51px；展開後側欄自動捲 35px 讓確認鈕（$79）完整可見；390 卡 205、`overflowX 0`、展開後 body 自動捲至確認鈕可見；
  選 500g＋細研磨 → 車內「研磨 細研磨／重量 500g／$149」；`check`／`makemigrations --check`／`node --check` 乾淨、console 0 error。
  第五輪複測：1440 標題 28px、卡名 22.4px、資訊列 15.2px、展開鈕／chips／加購鈕 16.8px、icon 26px、`overflowX 0`；
  點擊展開鈕後 `outline-style: none`（焦點框消失）；390（root 14.67px）標題 25.67、卡名 20.54、其餘 15.4px、加購鈕完整可見。
- 註：推薦 API 會排除已在車內的豆 → 把最後一顆推薦豆加入後面板自動收起是**預期行為**（不是 bug）。
- 踩雷：`padding-inline` 的橫向 snap 列必須給 `scroll-padding-inline`；`0fr` 收合內容仍在 a11y 樹 → 必配 `inert`；
  展開鈕與選項群組標題都叫「重量」會重複 → 只保留「研磨」群組標題。
