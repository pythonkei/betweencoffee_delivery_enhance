# docs/ 索引（先讀這頁，再決定要讀哪個檔）

> 目的：**避免 AI 亂翻 2MB 文件**。規則：只讀「活文件」；`[ARCHIVE]` 只能用 `grep` 找關鍵字，不要整檔讀。

## 一、活文件（會持續更新，值得讀）

| 檔案 | 內容 | 大小 |
|---|---|---|
| `.clinerules/uiux-core.md` | UI/UX 規範精簡版（**已自動注入**，通常不需再讀） | 3.6K |
| `.clinerules/project-core.md` | 專案核心規則（**已自動注入**） | 8.5K |
| `docs/uiux-full-reference.md` | UI/UX 完整參考（設計流程、四角色分析、審查清單、SVG 範例）→ 只在做新 UI 元件時讀 | 34K |
| `betweencoffee_memory_bank/04_SYSTEM_STATE.md` | 系統現況、DB 現況、部署版本 | 5.4K |
| `betweencoffee_memory_bank/05_PRIORITY_TASKS.md` | 未完成事項與優先序 | 4.5K |
| `task_progress.md` | 當前任務進度（只留現況；歷史已封存） | 10.4K |
| `docs/about-sticky-mv.md` | `/about/` 首屏 sticky MV 實作細節（尺寸變數、地雷、`.mv-stage` 格位、驗證方式）→ 改這塊前必讀 | 3K |
| `docs/home-photoarea.md` | 首頁 hero 背景照片視差（`.bc-photoarea`；兩層 scrub、圖層/isolation、遠端素材換法、驗收清單）→ 改這塊前必讀 | 6K |
| `docs/guides/RENDER_DEPLOY_GUIDE.md` | Render 部署步驟（Docker、env、migration） | 11K |
| `docs/guides/WEBSOCKET_MIGRATION_GUIDE.md` | WebSocket 三層架構與遷移 | 8K |
| `docs/security/git-history-cleanup.md` | 金鑰清除與 repo 安全待辦 | — |
| `docs/verify/CDP_SETUP.md` | CDP 驗證環境啟動方式（port 9222、snap chromium 注意事項）→ 跑驗證腳本前讀一次 | 35K（只讀前 80 行即可） |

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
| `docs/archive/task_progress_202608-20261015_full.md` | 舊 `task_progress.md` 全文（290K，**本機留存、未入庫**：根層 `/*.md` 被 `.gitignore` 排除） | 追查舊任務細節 |
| `docs/archive/memory_bank_04_full_20261017.md` | 舊 `04_SYSTEM_STATE.md` 全文（181K，逐筆變更日誌） | 追查某次變更內容 |
| `docs/archive/memory_bank_05_full_20261017.md` | 舊 `05_PRIORITY_TASKS.md` 全文（100K，已完成項目明細） | 追查舊任務 |
| `docs/archive/04_SYSTEM_STATE_history_202607-202609.md` | 2026-07~09 系統狀態歷史（195K） | 同上 |
| `docs/archive/task_progress_20261024_issue59_bean_bubbles.md` | #59 咖啡豆詳情頁氣泡文字完整記錄（2026-10-25 從 `task_progress.md` 移出） | 追查氣泡欄位／migration `0081`–`0083` 細節 |
| `docs/archive/task_progress_20261104_done_rows.md` | 2026-10-24 ~ 10-28 一行式完成紀錄（2026-11-04 從 `task_progress.md` 移出，控制 11.7K 預算） | 追查 #58~#61／SERIES 字型等舊項目 |
| `docs/archive/task_progress_20261105_pushed_batches.md` | about 首屏 sticky MV／首頁製程 `[2b-2]`／#61 推薦雙卡／#59–#60 摘要（2026-11-05 從 `task_progress.md` 移出） | 追查已 push 批次參數與驗證值 |
| `docs/archive/task_progress_20261114_recent_entries.md` | 2026-11-11 ~ 11-14 who／reviews／next-link 等舊任務段（2026-11-14 從 `task_progress.md` 移出，控制 11.7K 預算） | 追查 who 版面／reviews 跑馬燈／字體舊值 |
| `docs/archive/task_progress_20261116_who_gtmv_rounds.md` | 首頁 who section 主視覺 global-tree 移植（需求①／②、11-14 ~ 11-16 各批指示、逐值實測）（2026-11-16 從 `task_progress.md` 移出） | 改 `bc-gt-mv.css/.js`／who 內文時比對舊值 |
| `docs/archive/task_progress_20261119_coffee_dirs_band.md` | `/coffee/<id>/` 上一杯／下一杯帶 v1–v9（逐版參數與實測值）（2026-11-20 從 `task_progress.md` 移出） | 改 `bc-coffee-dirs` 時比對舊值 |
| `docs/archive/task_progress_20261118_featured_kicker.md` | `/coffee_menu/` COFFEE 上方「Featured」小標首版（48px／8.1px 行距／與 kicker、'C' 同步出場）（2026-11-20 從 `task_progress.md` 移出，已被 11-20 定版覆蓋） | 改 `bc-coffee-title__featured` 定位時比對舊值 |
| `docs/archive/task_progress_20261120_coffee_title_lineup.md` | `/coffee_menu/` 首屏標題定版（隱藏直排 `( Line Up )`／小標 `[Line up]: Featured`／banner 620／`__pin` 上內距／商品列表上緣 734；11-22 文案再改 `{ Line up : } Featured`、「插畫固定 0.86em ＋ `--bc-ct-fs` 33vw」單一比例尺）（2026-11-21 從 `task_progress.md` 移出） | 改 `bc-coffee-title.css` 首屏版面時比對舊值 |
| `docs/archive/task_progress_20261122_{clock_colon,ring_rename,ring_badge}.md` | 11-22 三則：品牌舞台時鐘冒號閃爍／字輪模組更名 `.bc-coffee-ring`＋字級上距／中心 hover 圓形徽章 （2026-11-22 從 `task_progress.md` 移出） | 改 `bc-brand-stage`／`bc-coffee-ring` 時比對舊值 |
| `docs/archive/task_progress_20261122_price_who_spacing_scaleref.md` | 11-22 四則：`/coffee_menu/` 價格字級／首頁 who 區 SVG 改品牌金／產品卡間距＋小標花括號／首屏單一比例尺（2026-11-22 從 `task_progress.md` 移出） | 改 `bc-components`／`bc-who`／`bc-coffee-title` 時比對舊值 |
| `docs/archive/task_progress_20261123_blob_reveal.md` | `/about/` 膠囊揭幕模組（`bc-blob-reveal`）完整記錄：結構／時序公式／三筆 commit（`001eb8af`→`91b0158e`→`f276901c`）／三次上線 smoke 實測（2026-11-23 從 `task_progress.md` 移出） | 改 `bc-blob-reveal.*` 或追查該模組幾何／時序時比對 |

| `docs/archive/task_progress_20261105_sticky_mv_details.md` | about 首屏 sticky 影片＋產品照輪播的完整細節（sticky 機制／輪播參數／踩雷） | 改 `bc-sticky-mv` 前先讀 |
| `docs/archive/task_progress_20261105_weather_navbar.md` | navbar 天氣模組手機／平板位移的根因與舊值對照 | 再動 `bc-weather.css` 時比對 |
| `docs/archive/task_progress_20261105_baker_ring_badge.md` | 氣泡頭像換 `baker_01–04.svg`（box 換算）＋首頁環形照片列改名／hover 徽章 | 再動 `bc-coffee-comment.css`／`bc-hand-ring.css` 時比對 |
| `docs/reports/**`（47 份） | 2026 年一次性「完成報告／遷移報告／優化方案」 | 只 `grep` 關鍵字 |
| `docs/*.md`（頂層 20+ 份：`*完成報告`、`*修復報告`、`*清理總結`、`MCP-*`、`Memory-Bank-*`） | 一次性報告與 MCP 安裝紀錄 | 只 `grep` 關鍵字 |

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
