# 系統狀態

> 2026-11-11 複驗版（2026-10-25 版之後累積 10-28 ~ 11-11；原檔 181KB 已封存：`docs/archive/memory_bank_04_full_20261017.md`）。
> 逐筆變更細節請用 `git log`，不要回頭讀封存檔。

## 系統狀態摘要

| 維度 | 狀態 | 備註 |
|------|:----:|------|
| 資料庫（Supabase） | ✅ 正常 | 2026-09-15 專案曾消失→後台還原後恢復（pooler 約 3 分鐘註冊 tenant）；07-27 還原點與本地 08-16 落差已回補（訂單 2661／佇列 1036）。2026-10-23 曾回 `ENOTFOUND tenant/user postgres.tmxvuwadktvfjtawckib not found`（當次部署失敗），**2026-10-24 15:43Z 手動部署 `a732cc28` 成功 live ⇒ 連線已恢復** |
| 核心功能 | ✅ 完整 | 下單 → 支付 → 製作 → 取餐 |
| WebSocket | ✅ 穩定 | 三層架構（WebSocketCore → 橋接 → 業務），InMemoryChannelLayer |
| 支付 | ✅ 4 種 | PayPal / Alipay / FPS / 現金 |
| 社交登入 | ✅ 已修復 | Google / Facebook（django-allauth） |
| 忠誠度 | ✅ 基礎 | 積分 + 優惠券 |
| 員工管理 | ✅ 完整 | 隊列 + 付款確認 |
| 員工端渲染器 v2 | ✅ 完成 | BaseOrderRendererV2 + 4 個 v2 渲染器 |
| About 首屏影片 | ✅ 多層輪播 | `/about/` 的 `.mv-video` 層數＝min(片單, `views.MV_MAX`=7)、片單 `views.MV_VIDEOS`＝`hero_00`~`hero_06` **依序不洗牌**、剩 0.75s 下一層交叉淡入 0.6s；首屏輪播品項另受 `MV_EXCLUDE_IDS`（現 `{7}` → 5 張）控制（2026-11-07 定案） |
| 測試 | ⚠️ 不足 | 覆蓋率低（以 `docs/verify/` CDP 腳本補前端驗證） |
| 監控 | ⚠️ 基礎 | 無告警系統 |
| 首頁頁尾 `.bc-sf` | ✅ 現役（12-22 換回；12-12~12-21 曾用 `.bc-mh`／`.bc-lf`／`.bc-savor`／`.bc-pf`） | 2026-12-22 使用者「footer 恢復上一版本」⇒ 回 `.bc-sf`（`partials/bc_shop_footer.html`，與 about 中段同一支）：`index.html` `bcc_footer` include＋`bc-shop-footer.css/js?v=20261209a`＋inline `.bc-sf__main{display:none}`；300svh＋sticky、`--bc-sf-p` 換位（1440 高 2700、捲到底 1.0000）。同日 `#bc-deco-carousel` 搬回 `#bc-deco-who` 正下方（`--block`；舞台 320／括號 608；`bc-deco-carousel.css/js?v=20261222a`）。`.bc-mh` 三檔休眠 |
| 部署（Render） | ✅ 正常 | `live`＝`632e010d`（12-14：首頁 `.bc-sticker` ×3（杯右上／文字左下／文字下方；原站逐字移植＋原站圖）、`?v=20261214c`）。autoDeploy 已開。線上複驗：主要頁面＋新 css/js/圖皆 200、`/about/` 無 sticker、0 console error |
| 版本控制 | ✅ 已推齊 | `origin/main`＝本機 `main`＝`5b0eb731`（2026-12-10，程式碼；後續 docs commit 不影響畫面）；工作區僅有未追蹤素材（勿代為 commit）：`_shot/`、`tmp_gt/`、`static/images/photoarea/pa-3__.webp`、`static/media/hero_06_.webm` |

## 資料庫現狀

| 面向 | 本地開發 | Render 生產 |
|------|:--------:|:-----------:|
| 資料庫 | 本地 PostgreSQL | Supabase PostgreSQL |
| 連線 | `127.0.0.1:5432` | `pooler.supabase.com:6543` |
| 認證 | `postgres/postgres` | Supabase 專案憑證 |
| Migration | 手動執行（已套用至 `0083`，`0081`–`0083` 已入版控） | 部署時自動執行（正式站 `a732cc28` 已到 `0080`；`0081`–`0083` 隨下次部署套用） |
| 管理 | psql / pgAdmin | Supabase Dashboard |

> ℹ️ 生產 DB：2026-10-23 曾 `ENOTFOUND` 部署失敗，10-24 手動部署（`a732cc28`）成功 ⇒ 已恢復。生產 migration 進度以該次部署後的 `eshop/migrations` 為準（本機 MCP PostgreSQL 是同一顆本地庫，非生產現況）。

## 近期變更（最近 11 筆，一行式；更早見 docs/archive/system_state_history_202611_rows.md）

| 日期 | 內容 |
|---|---|
| 2026-12-21 | **首頁頁尾回到 `.bc-sf`；`.bc-savor` 完全移除**：使用者「新的頁尾不理想，請完全移除，恢復原本版本」⇒ 刪 `partials/bc_savor_footer.html`／`bc-savor-footer.css/js`／`docs/home-savor-footer.md`／`docs/verify/cdp_verify_savor_footer.py`；`index.html` 補回 `bc-shop-footer.css/js`（`?v=20261209a`，沿用 about 版號）＋inline `.bc-sf__main{display:none}`＋`bcc_footer` include `bc_shop_footer.html`。副作用＝首頁 DOM 重新有 `<footer class="bc-sf">` ⇒ `bc-yama-header.js` footer 交會收起 header 復活。`/about/` 中段那份 `.bc-sf` 不動。同日第三輪（使用者「頁尾不太理想，請完全移除，恢復成原本的版本」，選 `.bc-mh`）：`.bc-pf`（peaceput 移植，兩輪）否決 ⇒ 刪 `bc_put_footer.html`／`bc-put-footer.css/js`／`docs/home-put-footer.md`／`docs/verify/cdp_verify_put_footer.py`；`index.html`、`bc-deco-carousel.css`、`bc_deco_carousel.html` 回 HEAD ⇒ 首頁頁尾＝`.bc-mh`（`footer.bc-mh-footer`、Top ↑）、`#bc-deco-carousel` 回 `.bc-mh__meta`；`.bc-lf` 三檔保留（休眠）。 |
| 2026-12-11 | **字帶 LINE UP 改「Follow Your Rhythm 大標同支字型」空心字**：`bc-lineup.css` `.__word` 改 `var(--bc-font-akzidenz)` 500 ＋ `color:transparent` ＋ `-webkit-text-stroke:max(1px,.012em)`（包 `@supports`，不支援時退回實心白字）、光學置中改 `top:var(--bc-word-lift,-.02em)`（7 斷點殘差 ≤0.72px、字寬 354.4px）；**reviews overlay 上下加 1px 白線＋間距**（`--rv-gap` 18／14 ×1.15 ⇒ 24／19px，只套 overlay）；版號 `bc-lineup.css?v=20261211c`／`bc-reviews.css?v=20261211a`（index＋about） |
| 2026-12-10 | **首頁 bc-reviews 改 overlay 疊在 `.feed--video` 上層**：`.bc-reviews-section` 整段搬進該 section 尾端＋`--overlay`（absolute、`bottom:60px`、z3、`pointer-events:none`、其 `.bc-reviews{padding:0}`）；版號 `20261210a`；副作用＝影片區上移約 146px（1440）、about 不受影響 |
| 2026-12-09 | **bc-sf（捲動式頁尾模組）自首頁搬到 `/about/` 中段**：位置＝`bc-blob-reveal` 之後、`.bc-fujiya-photo` 之前（實測 ≈ 全頁 53%）。`about.html` 補三處（extra_css `bc-shop-footer.css?v=20261209a`＋沿用首頁的 `.bc-sf__main{display:none}`、extra_scripts `bc-shop-footer.js?v=20261209a`、content block include）；`index.html` 移除三處（CSS／JS／bcc_footer include，空 block 保留），副作用＝首頁已無 `<footer>`、`bc-yama-header.js` 的 footer 交會變 no-op。實測 1440：top 22507／高 2700／下一段 gap 0、p=0.5 時 stage sticky top 0；390：高 2532、無水平捲軸、0 console error（`16eb0f24` 已上線） |
| 2026-12-09 | **裝飾雙杯改單杯（移除 pingado）**：`partials/bc_deco_duo.html` 刪掉右側 `data-deco-variant="pingado"` 那格與它專用的 `#bc-deco-liquid-key-milk` 濾鏡 defs，只剩 cheio（fallback `_deco_cheio_static.png`）；`.bc-deco-duo` 由「`1fr 1fr`＋16px gap」改 **單欄 `1fr`**（首頁 `bc-deco-who.css`、about `bc-brand-stage.css`），兩處的 pingado `--bc-deco-xform` 與 `filter:url(#…-milk)`、以及 `:has()` 的單欄 fallback 規則一併刪除 （不再有狀態切換）。杯身大小不變（canvas/PNG 高度＝格高 84%，與欄寬無關）且置中：1440 液體中心 720＝視口中心（about 同）、390 = 195；單頁 `[data-bc-deco]`=1／`pingado`=0、無水平捲軸、0 console error。版號 css `20261209a→b`（deco-who）／`20261209c→d`（brand-stage）、js `20261209b→c`（僅檔頭註解） |
| 2026-12-09 | **首頁品牌舞台字級平衡＋移除社群列**：① 環形咖啡照片放大 10%（照片區 400/180 → 440/198vw、`--bc-hand-img-w` 280/126 → 308/138.6vw、兩段置中算式的「照片區高一半」220/99vw，**三處必須同步**；實測 1440 = 308×440）；② 時鐘字級 `.bc-stage-time .h1` 90→80vw／45→40vw（**不改 `--_fonts---h1--size`**，否則標語與手機品牌名一起縮）；③ 咖啡名稱 24/13/11 → 26/14/12px（`--bc-hero-caption-h` 同步 71.0／44.2／40.2，992 仍單行）；④ ≤991px 的 `#bc-stage-headline-fresh-beans`／`-roasted-daily` `.h1` 45→40vw、`#bc-stage-marquee .p1` 16→14vw；⑤ `#bc-stage-socials` 整段 markup 自 2 個 partial 刪除（連 2026-10-24 的 `display:none` 覆寫），第 6 列消失、下方上移，`bc_deco_duo` 兩支 Rive 不受影響；版號 `bc-brand-stage.css ?v=20261126d → 20261209c`（index／about）。驗證：check 0 issue、6 斷點 0 console error、無水平捲軸、時鐘列中心 1440 = 387（43%×900）／1280 = 344 |
| 2026-11-20 | **首頁品牌舞台時鐘的 `:` 冒號改為數位時鐘式閃爍**（純 CSS、markup／JS 未動）：`bc-brand-stage.css` 新增 `@keyframes bc-stage-clock-colon-blink`（`--bc-colon-blink-dur` 預設 **2s**、明暗各 1s；原 1s 依指示放慢）＋兩條 `.bc-brand-stage-hero …colon-*` 選擇器，與 `[data-reveal]` 的 `bc-reveal-guard` **並列宣告**（單一 `animation` 簡寫會吃掉 JS 沒跑時的 visibility 保險）、`prefers-reduced-motion:reduce` 只留 guard、`animation-delay:1.4s` 避開開場揭示；`?v=20261110c`→`20261120a`→`20261120b`。實測 1280／390 時鐘 rect 全程不變、opacity 每 ~1000ms 硬切（兩顆同步）、`/about/` 未套用 |
| 2026-11-09 | ① 首頁 hero 背景照片黑蒙版 40% → 50% → 60% → 70% → **75%**（`bc-photoarea.css` `--pa-dim: .6→.5→.4→.3→.25`，`?v=` 依序 `20261109c`→`d`→`e`→`f`→**`g`**→**`h`**）；② **「咖啡豆製程」模組（`.bc-home-service`）自首頁 `[2b-2]` 整組移到 `/about/` 的 `.bc-search` 正下方**（index 移除 include／CSS／JS 三處，about.html 補回同樣三處；partial／CSS／JS 檔只改檔頭註解、版號 `20261030a`→`20261109a`，邏輯未動）；③ **首頁 hero 照片落點「每次載入重排」**（比照 hicard 原站：view `_photoarea_slots()` 洗牌 → `context["pa_slots"]`，模板逐格寫 `x_{{ pa_slots.N.x\|default:舊值 }}`；x/y 各自是 1–5 排列、`data-para`／`.d_n`／`.yoko` 固定不動；伺服器端決定 ⇒ 無跳位閃動；無 `static/**` 改動、不必升 `?v=`）；④ **首頁 hero 第 3 格影片改為「可輪播容器」**（view 常數 `PA_VIDEOS`＝`hero_00`→`hero_04`→`hero_05` 依序不洗牌 → `context["pa_videos"]`；模板 `{% for %}` 長出多支 `<video>`，CSS 疊同一框＋只有 `.is-on` 可見、JS `setupVideoCarousel()` 距結束 0.75s 換片、0.6s 交叉淡入；要加片只改 `PA_VIDEOS`；`?v=` css `20261109h`／js `20261109c`） |
| 2026-11-06 | `/about/` **重新載入 `bc-popeye50` 字輪並改置於 `#bc-sticky-mv` 正下方**（11-03 起停用的模組回歸）：只改 `about.html` 三處（extra_css 連結／section markup 插在 sticky-mv 收尾之後／`defer` JS 緊接 `bc-sticky-mv.js`）；CSS／JS 檔未改 ⇒ 沿用 `?v=20261102f`／`?v=20261102c`。實測 DOM 順序 sticky-mv→popeye50→series、gap 0；1440／390 無水平溢出、字輪自動旋轉＋中心連結導頁正常、sticky 影片不受影響 |
| 2026-11-04 | `/about/` 首屏 `bc-sticky-mv` 三段（`.mv-stage`）改回品牌舞台 **7 欄 grid 明確格位**（原 flex 堆疊位置與 about 頁不同；fresh `1/3/2/6`、roasted `2/4/3/7`＋8px、marquee `2/3/3/5` 同列靠左；≤991px 6 欄覆寫），字級改原站流體公式（h1 `90vw/14.4`、p1 `14vw/14.4`）；`bc-sticky-mv.css?v=20261104c`（`0bd7172d`） |
| 2026-11-04 | 補齊 10-28 起累積未提交前端（`e9bdefdb`）：首頁「咖啡豆製程」模組（`bc-home-service.{css,js}`＋partial＋`make_hs_images.py`＋`images/home-service/*`）、`/about/` 字體輪播 `bc-catch.css` **入庫**（此檔先前只在 about.html 被引用、未 commit ⇒ 正式站 404）、品牌舞台 `.footer-time` 8→10 欄（天氣移到 `{` 左側，欄10 鏡像留白）＋天氣 `z-index:3`、capabilities `--cap-scale` 等比放大＋置中、環形照片列左右拖曳（`bc-hand-ring.js bindDrag()`）、`/bean/<id>/` `.bc-staff` 字級 17／16／16、`.gitignore` 排除 `hero_bg.mp4`（81MB 未引用）等暫存大檔 |
