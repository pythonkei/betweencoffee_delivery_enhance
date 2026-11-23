# `/about/`「膠囊揭幕」模組（`bc-blob-reveal`）— 2026-11-23 完成並上線

> 於 2026-11-23 由 `task_progress.md` 封存（該檔只留現況）。三筆 commit：`001eb8af`（模組）→ `91b0158e`（背景 404 修正）→ `f276901c`（註解外漏修正，現行 live）。
> 現況摘要：模組已 live（`f276901c`／`dep-dc1tsfh42hec738ejc5g`）、幾何與時序對齊原站、console 0 筆。

- 使用者指示：把 https://www.union-tec.jp/ 首頁 `.homeCompanyOfficeRecruit` 的設計效果＋互動效果套用到 about.html。
- 新增 `partials/bc_blob_reveal.html`、`static/css/bc-blob-reveal.css`、`static/js/bc-blob-reveal.js`（皆 `?v=20261122b`；
  class `.bc-br__*`、原生 JS 無 Alpine／GSAP）；about.html 於 `.bc-fujiya-photo` 前 include，extra_css／extra_scripts 各加一行。
- 結構：sticky 100svh `.bc-br__stage`（`clip-path` 膠囊）內＝背景照＋70% 黑遮罩＋兩顆巨型膠囊連結（Coffee Menu／Bean Menu）
  → `.bc-br__spacer` 100svh → `.bc-br__feature`（Series／六杯，六種日常／Discover more ＋右欄 411×594 膠囊照 3 張）；
  原站 fixed 背景層合併進 sticky 層（省掉 `z-index:-1` 與跨層 clipPath 參照）。
- 時序（原站 bundle 1:1）：`p=(vh−featureTop)/(featureH+vh)`；`p>−0.75` 背景淡入；`−0.5→−0.25` 遮罩 70%→0；
  `−0.5→0.25` 膠囊 maxCover→0；`−0.5<p<−0.2` 連結 80ms 遞延淡入；背景照 1→1.2 倍；照片 4000ms 換、650ms 交接。
- 實測（CDP 1440／1024／768／390）：p=−0.5 時 `stageTop=0`；cover 0.600／0.200／0；clip
  1.0964／0.9277／0.7591／0.4217／≈0（原站 1.1007／0.9313／0.7619／0.4232／0）；連結 456×96（390 為 342×54.8）；
  `overflowX=0`、0 console error；本模組下一節點＝`SECTION.bc-fujiya-photo`。截圖 `_shot/blob_*`。
- 兼容：JS 沒跑時 path 靜態 transform（膠囊＝stage 尺寸、連結與照片照常顯示）；`≤63.99rem` `.bc-br__text` 右側 48px
  避開 `.bc-attract` 固定 rail；1024~1300 `.bc-br__pile` 用 `min(411px, calc(100% - 204px))` 防 `overflow:hidden` 切邊。
- 註：`.venv` 無 Django；本專案可用 `python3`（pyenv 3.8.13 / Django 4.2.21）跑 `manage.py check`（0 issue）＋本機 8082 驗證。
- **2026-11-23 上線 smoke（Render `dep-dc1tf8ijnfac739ok88g` / `001eb8af`）**：live `/about/` 200、
  `bc-blob-reveal.css/js?v=20261122b` 已服務、29 個 `.bc-br__*`；CDP 1440：p=−0.5 `stageTop=0`、cover 1、
  clip 1.2649（＝maxCover）、連結 456×96，p=0.02 輪播 active、`overflowX=0`；390：連結 342×55、`overflowX=0`。
- **抓到並修掉 404**：背景原用 `images/46173-coffee-1044387_1920.jpg`，該檔在 `.gitignore`（僅本機原始素材）
  → 上線後背景全黑。改 `<picture>`：≥64rem 讀已入庫 `images/home-service/hs-4.webp`（1920×1080／74KB）、
  手機 `hs-4-sp.webp`（900×1200／57KB），`.bc-br__bg picture` 補 display/size，CSS 版號升 `?v=20261122c`；
  本機驗證 hs-4 200、0 console error、`stageTop 0`／`overflowX 0`／連結 456×96 不變（截圖 `_shot/blob_bg_hs4_1440.png`）。
- **2026-11-23 第二次上線 smoke（`dep-dc1tmdrl550s73fhkdn0` / `91b0158e`）**：CSS `?v=20261122c`(13557B)、JS `?v=20261122b`、
  `hs-4.webp`(74078B)／`hs-4-sp.webp`(57562B) 全 200；1440 clip `1.265→0.388`、390 `3.208→0.983`、cover `1→0`、
  連結 456×96／342×55、`overflowX=0`、輪播 active、console **0 筆**（含 warning）；圖片 naturalSize 1600×900／900×1200 確認挑對檔。
- **再抓到一個 bug（已修 `f276901c`）**：模板註解用了多行 `{# … #}` — Django 的 `{# #}` **只支援單行**，
  多行會被當普通文字輸出，live `/about/` 揭幕層頂端直接印出註解全文（截圖 `_shot/live_pm0_50_*.png`）。
  改 `<!-- -->` 後本機 stray=0；另記：**Django 預設快取模板樣板**，改 template 後要重啟 `runserver`（`--noreload` 更要注意）。
- 備註：390 寬在 p=−0.5 量到 `stageTop=18`（1440 為 0），但 `stageH==innerH`、clip/cover 值與時序一致、`overflowX=0`，
  判定為行動模擬下 sticky 起釘前 ~18px 的量測差，非版面問題（p=0.02 時 `stageTop=0`）。
- **✅ 第三次上線 smoke（`dep-dc1tsfh42hec738ejc5g` / `f276901c`）— 全綠**：live HTML `1883` 行已是 `<!-- … -->`、
  `stray_in_html=0`；CDP `stray:false`（innerText 無 `{#`）、`.bc-br__*` 29 個、下一節點 `SECTION.bc-fujiya-photo`；
  1440：`stageTop 0`、cover `1→0`、clip `1.265→0.388`、連結 456×96、`overflowX 0`；390：連結 342×55、clip `3.207→0.984`、
  `stageTop 18→0`、`overflowX 0`；圖 `hs-4.webp`(1600×900)／`hs-4-sp.webp`(900×1200)、Network 全 200、console **0 筆**。
  截圖 `_shot/live3_pm0_50_{1440,390}.png`、`live3_p0_02_{1440,390}.png`（註解文字已消失）。
