# docs/ 索引（先讀這頁，再決定要讀哪個檔）

> 目的：**避免 AI 亂翻 2MB 文件**。規則：只讀「活文件」；`[ARCHIVE]` 只能用 `grep` 找關鍵字，不要整檔讀。

## 一、活文件（會持續更新，值得讀）

| 檔案 | 內容 | 大小 |
|---|---|---|
| `.clinerules/uiux-core.md` | UI/UX 規範精簡版（**已自動注入**，通常不需再讀） | 3.6K |
| `.clinerules/project-core.md` | 專案核心規則（**已自動注入**） | 8.5K |
| `docs/uiux-full-reference.md` | UI/UX 完整參考（做新 UI 元件時讀） | 34K |
| `betweencoffee_memory_bank/04_SYSTEM_STATE.md` | 系統現況、DB 現況、部署版本 | 5.4K |
| `betweencoffee_memory_bank/05_PRIORITY_TASKS.md` | 未完成事項與優先序 | 10.2K |
| `task_progress.md` | 當前任務進度（只留現況） | 11.5K |
| `docs/about-sticky-mv.md` | `/about/` 首屏 sticky MV（尺寸變數、地雷、格位）→ 改前必讀 | 3K |
| `docs/home-photoarea.md` | 首頁 hero 照片視差（兩層 scrub、isolation、換素材）→ 改前必讀 | 6K |
| `docs/home-deco-carousel.md` | 首頁 `.bc-deco-carousel` 線稿輪播（400 正方＋`{ }` 括號、3s、goo） | 4K |
| `docs/home-lineup-band.md` | 首頁字帶 `.bc-lineup-band`（LINE UP 空心字；改前必讀） | 9K |
| `docs/guides/RENDER_DEPLOY_GUIDE.md` | Render 部署步驟（Docker、env、migration） | 11K |
| `docs/keep-alive.md` | 防休眠／健康監控設定 | 3K |
| `docs/guides/WEBSOCKET_MIGRATION_GUIDE.md` | WebSocket 三層架構與遷移 | 8K |
| `docs/security/git-history-cleanup.md` | 金鑰清除與 repo 安全待辦 | — |
| `docs/verify/CDP_SETUP.md` | CDP 啟動方式（9222、snap chromium 注意）→ 跑腳本前讀一次 | 35K（前 80 行） |

## 一之二、Skills（按需載入；資料夾名＝`SKILL.md` 的 name）

- `bc-new-frontend-module`：bc-* 模組（建 3 檔→同 commit→升 `?v=`→驗證）
- `bc-scroll-sticky-module`：sticky pin／`--p` 進度變數／視差／clip-path
- `bc-order-option-pipeline`：訂單選項六層同步（定義→API→員工端→詳情）
- `bc-deploy-render`：手動部署→版號／health 驗收→失敗排查
- `bc-docs-hygiene`：大小預算→封存 archive→更新 INDEX

## 二、驗證腳本（`docs/verify/`，改前端後挑一支跑）

命名慣例：`cdp_verify_<主題>.py`（斷言式，輸出 PASS/FAIL）、`cdp_measure_*`／`cdp_diag_*`（量測診斷）、`cdp_shot_*`（截圖）。

- 首頁：`cdp_verify_feed_animation.py`、`cdp_verify_hero_coffee_photos.py`、`cdp_verify_hero_weather.py`、`cdp_verify_clock_braces.py`、`cdp_verify_clock_clash.py`、`cdp_verify_bg_footer.py`、`cdp_verify_footer_scroller.py`、`cdp_verify_top_art.py`
- 商品/選項：`cdp_verify_roast_active.py`、`cdp_verify_oz_label.py`、`verify_coffee_roast_option.py`、`verify_coffee_tea_type_option.py`、`verify_cup_strength_option.py`、`verify_bean_group_order.py`
- 購物車/結帳：`cdp_verify_floating_cart.py`、`cdp_verify_payment_item_style.py`
- 其他：`cdp_verify_welcome_mobile.py`、`cdp_verify_leader.py`、`cdp_verify_login_deco.py`

> 執行方式與前置（dev server + chromium `--remote-debugging-port=9222`）見 `docs/verify/CDP_SETUP.md`。

## 三、`[ARCHIVE]` 歸檔區（不要主動讀）

| 路徑 | 內容 | 何時才查 |
|---|---|---|
| `docs/archive/clinerules_history_20261014.md` | 舊 `.clinerules` 全文（209K，含 2026-08~10 任務日誌、Phase 3 規劃） | 要追查舊決策／舊 commit 時 `grep` |
| `docs/archive/task_progress_202608-20261015_full.md` | 舊 `task_progress.md` 全文（290K，**本機留存未入庫**：根層 `/*.md` 已 gitignore） | 追查舊任務細節 |
| `docs/archive/memory_bank_04_full_20261017.md` | 舊 `04_SYSTEM_STATE.md` 全文（181K，逐筆變更日誌） | 追查某次變更內容 |
| `docs/archive/memory_bank_05_full_20261017.md` | 舊 `05_PRIORITY_TASKS.md` 全文（100K，已完成項目明細） | 追查舊任務 |
| `docs/archive/04_SYSTEM_STATE_history_202607-202609.md` | 2026-07~09 系統狀態歷史（195K） | 同上 |
| `docs/archive/task_progress_20261024_issue59_bean_bubbles.md` | #59 咖啡豆詳情頁氣泡文字完整記錄 | 追查氣泡欄位／migration 0081–0083 |
| `docs/archive/task_progress_20261104_done_rows.md` | 2026-10-24 ~ 10-28 一行式完成紀錄 | 追查 #58~#61／SERIES 字型等舊項目 |
| `docs/archive/task_progress_20261105_pushed_batches.md` | about 首屏 sticky MV／首頁製程 `[2b-2]`／#61 推薦雙卡／#59–#60 摘要 | 追查已 push 批次參數與驗證值 |
| `docs/archive/task_progress_20261114_recent_entries.md` | 2026-11-11 ~ 11-14 who／reviews／next-link 等舊任務段 | 追查 who 版面／reviews 跑馬燈／字體舊值 |
| `docs/archive/task_progress_20261116_who_gtmv_rounds.md` | 首頁 who section 主視覺 global-tree 移植（需求①／②、11-14 ~ 11-16 各批指示、逐值實測） | 改 `bc-gt-mv.css/.js`／who 內文時比對舊值 |
| `docs/archive/task_progress_20261119_coffee_dirs_band.md` | `/coffee/<id>/` 上一杯／下一杯帶 v1–v9（逐版參數與實測值） | 改 `bc-coffee-dirs` 時比對舊值 |
| `docs/archive/task_progress_20261118_featured_kicker.md` | `/coffee_menu/` COFFEE 上方「Featured」小標首版（48px／8.1px 行距；已被 11-20 定版覆蓋） | 改 `bc-coffee-title__featured` 定位時比對 |
| `docs/archive/task_progress_20261120_coffee_title_lineup.md` | `/coffee_menu/` 首屏標題定版（隱藏直排小標／banner 620／列表上緣 734／插畫 0.86em） | 比對舊值 |
| `docs/archive/task_progress_20261122_{clock_colon,ring_rename,ring_badge}.md` | 11-22 三則：品牌舞台時鐘冒號閃爍／字輪模組更名 `.bc-coffee-ring`＋字級上距／中心 hover 圓形徽章 | 改 `bc-brand-stage`／`bc-coffee-ring` 時比對舊值 |
| `docs/archive/task_progress_20261122_price_who_spacing_scaleref.md` | 11-22 四則：`/coffee_menu/` 價格字級／首頁 who 區 SVG 改品牌金／產品卡間距＋小標花括號／首屏單一比例尺 | 改 `bc-components`／`bc-who`／`bc-coffee-title` 時比對 |
| `docs/archive/task_progress_20261123_{blob_reveal,visual_regression_345,theme2_colors}.md` | 11-23：膠囊揭幕（結構／時序／上線 smoke）＋視覺回歸 #3–#5＋主題色 | 改該模組幾何／時序／配色時比對 |
| `docs/archive/task_progress_20261124_{bc_sf,fullmenu}.md` | 11-24：`.bc-sf` 捲動頁尾／`.bc-fm` 全頁 MENU（白紙框＋`difference`） | 比對舊值 |
| `docs/archive/task_progress_20261126_deco_duo.md` | 11-25~26：about 兩格 Rive 咖啡液（彩度 key＋平塗、`.bc-deco-duo`、黑縫成因、量測值） | 改 `bc_deco_*` 濾鏡／`bake_deco_flat_png.py` 前先讀 |
| `docs/archive/task_progress_20261127_cart_reco_deco_duo.md` | 11-24 舊段（MENU／bean_menu 大字／購物車推薦／Rive／`.bc-fm`＋`.bc-sf`）＋回歸點 | 回歸或追舊值 |
| `docs/archive/task_progress_20261130_batch.md` | 11-30 四則：首頁天氣貼齊時鐘列／兩頁首屏隱藏插畫＋置中／首頁頁尾隱藏 `.bc-sf__main` | 追舊值 |
| `docs/archive/task_progress_20261214_{reviews_overlay,mh_h30_carousel,who_mh_lineup}.md` | 12-10~12-14：reviews overlay／`.bc-mh` −30%＋`#bc-deco-carousel`／`#who` 隱藏＋`.bc-mh` 搬首頁＋`.bc-lineup-band` | 改 `bc-reviews`／`bc-mask-hero`／`bc-deco-carousel`／`bc-who`／`bc-lineup` 時比對舊值 |
| `docs/archive/task_progress_20261105_{weather_navbar,baker_ring_badge}.md` | navbar 天氣位移舊值／氣泡頭像 `baker_01–04.svg`＋環形照片列改名／hover 徽章 | 再動 `bc-weather`／`bc-coffee-comment`／`bc-hand-ring` 時比對 |
| `docs/reports/**`（47 份） | 2026 年完成／遷移／優化方案 | 只 `grep` |
| `docs/*.md`（頂層 20+ 份一次性報告、MCP／MB 紀錄） | 已完成任務 | 只 `grep` |

## 四、查詢建議

```bash
# 找哪份文件提過某主題（不開檔）
grep -rl "關鍵字" docs --include='*.md' | head

# 只要上下文兩行
grep -rn -C2 "關鍵字" docs/reports | head -40

# 文件防爆檢查（活文件超過上限就 exit 1）
python3 scripts/docs_size_check.py
```

- 不要用「列出所有 md 再逐一讀」的方式探索；先看本頁 → 直接開對應活文件。
