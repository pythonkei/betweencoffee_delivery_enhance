# 已封存：task_progress 2026-11-23 批次（2026-11-24 由 task_progress.md 移出，只在追查舊細節時 grep）

> 內容：about 窗口拼貼主視覺 / 首頁三處微調 / 推薦雙卡插畫與標籤 / .bc-attract-profile 頭像修復 / 視覺回歸 #3~#5 複驗。

**about 頁「窗口拼貼」主視覺 `.bc-mh`（移植 seiwaceramics `.index__hero`）— ✅ 2026-11-23 完成（待部署）**

- `about.html:414`（`.bc-search` 正下方）＋`partials/bc_mask_hero.html`／`bc-mask-hero.css`／`.js`＋3 支自製 SVG 遮罩
  （1440×1620、`preserveAspectRatio="none"`）；GSAP pin → 純 CSS sticky、`--bmh-p` 驅動 3 層視差、7s 換圖；`?v=20261123b`。
- 實測 1440／1024 無露邊、390×844 只換圖不視差、reduced-motion 靜態、console 0 error。
  量測值／遮罩做法／取捨：`docs/archive/task_progress_20261123_mask_hero.md`。


**首頁三處微調（yama 主行＋who 手繪 SVG 改第二主題色／`Hmmm...` 縮小）— ✅ 2026-11-23 完成（待部署）**

- ① yama `tax-nav a p > span:first-child`（「按照之前落單?」）`#ba833a` → `var(--bc-theme2)`（≥769／≤768 兩條）。
  ② `bc-who.css` 手繪 SVG 選擇器上移到 `.who-content`、改 `var(--bc-theme2)`（circle／members／arrow）。
  ③ `bc-gt-mv.css` `--gt-fs-scale` 0.68→**0.60**（`Hmmm...` @1440 98.6→87px）。
- 第二主題色＝`bc-components.css:612-613` 的 `--bc-theme2-rgb`／`--bc-theme2`；本日再改為 **`rgb(217 124 18)`（#D97C12）**
  （對球底 #131211 6.10:1、AA 通過）。四支 CSS 版號皆升 `20261123a`。
- 實測（1440／1024／390）：三處色值皆 `rgb(217, 124, 18)`；`Hmmm...` 87／61.8667／23.5625px 皆 1 行；
  `overflowX 0`、console 0 error、`manage.py check` 0 issue。細節：`docs/archive/task_progress_20261123_theme2_colors.md`。

**首頁 `[2b]` 推薦雙卡：插畫移入卡片框右下角 ＋ 標籤縮字級（`bc-lineup`）— ✅ 2026-11-23 完成（待部署）**

- 十二輪指示濃縮：插畫移入 `.bc-lineup-page__bg` 內（`--bg-cup-h`／`--bg-cup-visible-x/y`）、
  `__bg` 動畫移到 `__bg-video`；BEANS 文案改「用五感烘焙具立體感咖啡豆」、標籤 1 行（nowrap）＋縮字級；
  實測插畫 1440 **257.5×336.7**（COFFEE）／**265.8×347.6**（BEANS）、`overflowX 0`、console 0。
  `bc-lineup.css?v=20261123l`。逐版參數：`docs/archive/task_progress_20261122_lineup_images.md`（第五～十二度）。

**`.bc-attract-profile` 圓鈕頭像無法載入（Facebook token 過期）— ✅ 2026-11-23 修復（待部署）**

- 修法：新增本站代理 `/avatar/facebook/<uid>/`（改用**不會過期的 App access token** 抓圖、cache 24h）
  ＋`nav.html` 頭像 `onerror` 退回 person 圖示；**未動 `static/` ⇒ 無版號變更**。
  細節（根因／驗證數據）：`docs/archive/task_progress_20261123_fb_avatar.md`。

**視覺回歸清單 #3／#4／#5 複驗（reviews 縮放／`/bean_menu/` REAL／yama `tax-nav` 平板層）— ✅ 2026-11-23 全部通過，無需改碼**

（實測數據封存於 `docs/archive/task_progress_20261123_visual_regression_345.md`。）
