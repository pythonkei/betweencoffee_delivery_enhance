# 05_PRIORITY_TASKS

> 2026-11-20 複驗版（2026-10-25 版之後累積 10-28 ~ 11-20；原檔 100KB 已封存：`docs/archive/memory_bank_05_full_20261017.md`）。
> 本檔**只放未完成**與**最近完成一行式**；已完成項目的完整說明不在此，必要時 grep 封存檔。

## 當前版本控制狀態（2026-11-20 複驗）

- ✅ `origin/main` 尖端＝2026-11-23（`/about/` 膠囊揭幕 `001eb8af`→`91b0158e`→`f276901c` ＋本輪文件），本機 `main`＝`origin/main`（複驗用 `git log -1`，不寫死 hash）
- ⚠ 工作區有**使用者本機未追蹤素材（勿代為 commit）**：`_shot/`、`tmp_gt/`、`static/images/photoarea/pa-3__.webp`、`static/media/hero_06_.webm`
- ℹ️ `.gitignore` 排除的本機素材（`static/images/hero_bg.mp4` 81MB 未引用、`recommended-pages/` 底線開頭變體、`ani_*_apng.png`）不入庫
- ⚠ 正式站 live＝`f276901c`（11-23 膠囊揭幕第三版／`dep-dc1tsfh42hec738ejc5g`）⇒ **待部署 0 筆**；autoDeploy＝off → 之後 push 不會自動上線，要在 dashboard 按 Manual Deploy

## 近期優先（未完成）

| # | 任務 | 類型 | 備註 |
|---|---|---|---|
| 1 | 咖啡／咖啡豆氣泡文案校稿 | 內容（Admin） | 咖啡：`CoffeeItem.staff_comment_1/2/3`（留空＝不顯示，目前僅 Butter King 有第 1、3 句）；咖啡豆：`0083` 已預填 6 款草稿待改寫 |
| 2 | 安全性收尾 | 維運 | 確認支付寶金鑰已輪換（2026-08-01）；`git filter-repo` 清除歷史金鑰（init commit 曾含 alipay pem）；repo 建議改 private。見 `docs/security/git-history-cleanup.md` |
| 3 | #4／#7 咖啡 `description` 改寫 | 內容（Admin） | 目前是工程筆記，會顯示在 `coffee.html:109` |

## 最近完成（一行式）

- **2026-11-23｜首頁三處微調：yama 主行／who 手繪 SVG 改第二主題色 ＋ `Hmmm...` 縮小**：① `bc-yama-header.css` `.bc-yama .tax-nav a p > span:first-child`（「按照之前落單?」）`#ba833a`→`var(--bc-theme2)`，≥769（`:216`）與 ≤768（`:337`）兩條規則都改（其餘斷點只覆寫字級、顏色繼承）；② `bc-who.css` 手繪 SVG 上色選擇器 `.who-content-text`→`.who-content`、`--bc-gold`→`var(--bc-theme2)`（3 支：`who-circle-svg`／`wwa-members-svg`／`who-arrow-svg`，markup 本來就是 `fill="currentColor"`）；③ `bc-gt-mv.css` `--gt-fs-scale` **0.68→0.60**（`Hmmm...` @1440 98.6→87px、1024 61.87、390 23.56，皆 1 行；把 scale 改回 0.68／0.80 時 `.bc-gtmv` 高仍 360 ⇒ 只縮字、照片位置不變）。第二主題色＝`bc-components.css:612-613` 的 `--bc-theme2`；**同日使用者再指示改為 `#D97C12`＝`rgb(217, 124, 18)`**（只改 :root 兩行，兩支模組檔不動；對球底 #131211 6.10:1，AA 通過；`bc-components.css` `20261122b`→`20261123a`）。版號 `bc-yama-header.css` `20261114b`／`bc-who.css` `20261122a`／`bc-gt-mv.css` `20261118a` → 三者皆 `20261123a`；CDP 1440／1024／390 三處色值 `rgb(217, 124, 18)`、`overflowX 0`、console 0。
- **2026-11-23｜視覺回歸清單 #3／#4／#5 複驗（全數通過，無改碼）**：① 行動端 `.bc-reviews-section`：`bc-reviews.css` 的 `≤768`／`≤480` 媒體查詢早已存在且尺寸全走 `--rv-scale` ⇒ 只複驗（section 高 首頁 148/113/86、about 129/98/74；膠囊 36/32/28、字級 18.975/16.675/13.8px；7 組視窗 `overflowX=0`）；② `/bean_menu/` REAL：4/4 圖載入、桌機圖寬 461/552/472＋文字卡 520/433/370 貼右 16px、手機文字卡與圖底重疊固定 23%（197→94px）、hover/tap 展開白色面板 opacity 0→1 且 `.c-real-detail-i` 文字不裁切、console 0／Network 無 4xx；③ yama `tax-nav` 平板層（744–1199.98）：球 148.8–150、右距 28、底距 44、`deco` 67.7%、`pInside:true`；`.header-bot` 四端皆 `display:none`（09-21 起由浮動購物車取代）；已知 743→744 球徑 183→149 為「手機 ×0.8（上限 189）」與平板 `min(20vw,150px)` 兩公式交界，兩側皆置中不裁切 ⇒ 依 09-16 定案保留。
- **2026-11-23｜首頁雙卡標題插畫再放大 30%**：`bc-lineup.css` `height` 1.404→1.8252em（≥64rem 1.2168→1.58184em）＋`margin-block` 負值抵撐高（文字不動）、`translateY(-0.144em)` 不動；`?v=20261123a`；1440/1024/768/390 圖高 82.25/58.48/91.11/46.27、殘差 ≤0.6px、0 溢位/0 console。

- **2026-11-22｜五則（摘要）**：① `bc-recommended-pages`→**`bc-lineup`** 一對一改名＋標題右側插畫（後續已移入卡片框）；② `/coffee_menu/` 價格字級 `calc(var(--bc-fs-lg)*1.2)`（1440 20→24、≤767 12→15；只綁 `.coffee-mix-grid`）；③ 首頁 who 3 支手繪 SVG `fill="currentColor"`＋`--bc-gold`（11-23 已改第二主題色）；④ `.bc-menu-highlight` 間距（名稱↔亮點 8→2、亮點↔價格 0→12）＋首屏小標改 `{ Line up : } Featured`；⑤ `bc-coffee-title.css` `--bc-ct-fs` 40vw→33vw＋插畫 `width:.86em`（單一比例尺、≥1358px 同值）。全文：`docs/archive/task_progress_20261122_lineup_images.md`／`…_price_who_spacing_scaleref.md`。

- **2026-11-20｜首頁品牌舞台時鐘 `:` 改數位時鐘式閃爍（純 CSS）**：`bc-brand-stage.css` 新增 `@keyframes bc-stage-clock-colon-blink`（`--bc-colon-blink-dur` 預設 **2s**、明暗各 1s）＋兩條 `.bc-brand-stage-hero …colon-*` 選擇器，`animation-delay:1.4s` 避開開場揭示；與 `[data-reveal]` 的 `bc-reveal-guard` **並列宣告**（單一 `animation` 簡寫會吃掉「JS 沒跑」時的 visibility 保險）、`prefers-reduced-motion:reduce` 只留 guard；`?v=20261110c`→`20261120a`→`20261120b`（index＋about）。markup／JS 未動；1280／390 時鐘 rect 全程不變、`/about/` 未套用、console 0 error。
- **2026-11-11｜品牌舞台 `footer*` → `bc-stage-*` 改名（零視覺變化）**：16 組 class 對照（`.footer`→`.bc-stage-content`、`.footer-logo-*`→`.bc-stage-photo-*`、`.foooter-mail`→`.bc-stage-marquee`…），同步 2 partial＋CSS＋JS＋`docs/verify/` 六支 CDP 腳本；不動 `<footer>` 標籤／`id`／`data-*`。CSS 套表後逐字元相同、390 幾何六項不變、`cdp_verify_bg_footer` 41/41 PASS。（`b78d82d1`）
- **2026-11-10｜首頁／about 版面兩動**：sukima「who」section 由 `/about/` 搬到首頁推薦雙卡下方（`15c2b93c`）；浮動購物車圖示定案 `04 手提包（線條）`（`base.html` inline SVG 雙態＋`svg.bc-fc-icon`，`?v=20261109a`）。
- **2026-11-04｜about 首屏三段改回品牌舞台 7 欄 grid 格位**：`.mv-stage` 由 flex 堆疊改 grid（fresh `1/3/2/6`、roasted `2/4/3/7`＋8px、marquee `2/3/3/5` 同列靠左；≤991px 6 欄），字級改原站流體公式（h1 `90vw/14.4`／p1 `14vw/14.4`）、`.scroller-box` 補 `line-height:1`；1440／1280／992／834／480／390 位置與原站同值、0 溢出。（`0bd7172d`，`bc-sticky-mv.css?v=20261104c`）
- **2026-11-04｜補齊 10-28 起累積未提交前端**：首頁製程模組（`bc-home-service.{css,js}`＋partial＋`make_hs_images.py`＋16 張 webp）、`bc-catch.css` **入庫**（先前只有 about.html 引用 ⇒ 正式站 404）、品牌舞台 `.footer-time` 8→10 欄（天氣移到 `{` 左側＋鏡像留白）＋天氣 `z-index:3`、capabilities `--cap-scale`、環形照片列拖曳、`.bc-staff` 字級、`.gitignore` 排除 81MB `hero_bg.mp4` 等暫存檔。（`e9bdefdb`）
- **2026-11-03｜about 首屏改 sticky 影片＋產品照弧形輪播**（移植 yurumaru.life，`bc-sticky-mv.{css,js}`＋`hk_topshot-720p.mp4`），取代 popeye50 字輪；同日修 loop 歸位抖動＋原生 `dragstart` 中斷＋產品列下方加品牌舞台三段。（`e2a5d747`／`ef98d37e`）
- **2026-11-03｜首頁環形咖啡照列 hover 徽章**：`bc-hand-hover.js` 跟隨游標圓形徽章＋`bc-hand-ring.css` 照片 hover 放大（僅 `(hover:hover) and (pointer:fine)`，觸控不啟動）。（`c3f7509c`；現行 live＝`226f2785`）
- **2026-11-02｜about 首屏字輪微調＋popeye50 去黑底**：直徑係數 0.86、中心品名 13.5／13.2px、中心與 SERIES 連結詳情頁。（`87d66040`／`33a4c06a`；已由 11-03 sticky mv 取代）
- **2026-10-31｜about 新增「字體輪播」**：移植 eightdesign.co.jp `.PZL1xq_catch`，3 行 × 4 種字體、`.74s` step-end 硬切、純 CSS＋reduced-motion 靜止。（`bc-catch.css`）
- **2026-10-30｜首頁「咖啡豆製程」捲動模組**：移植 union-tec `homeService`（clip-path 膠囊→滿版、4 段輪播、標籤＋網格字母），原生 JS 不依賴 Alpine／Lenis／three.js／GSAP。（`bc-home-service.*`、`bc_home_service.html`）
- **2026-10-28｜capabilities 搬家 ＋ 字型／字級調整**：about→首頁＋`--cap-scale` 等比放大置中；`/bean/<id>/` `.bc-staff` 17／16／16px；自架 trade-gothic；bean SERIES 滑桿搬到商品主區下方。（`29eb67d1`／`f57eb768`／`f730abab`）
- **2026-10-24｜#61 首頁推薦雙卡**：移植 union-tec `recommendedPages`（`bc-lineup.css/js`，vanilla 切 `is-hover-active`）；同日搬到品牌舞台正下方、隱藏首頁 `#bc-stage-socials`。（`d27f7c90` 已 push）
- **2026-10-24｜#60 環形照片列第一張咖啡改 goo 揭示**：不再 scale 0.5→1，改用與標題文字同一套 `stdDeviation 50→0` 濾鏡時間軸（`window.BC_MEDIA_REVEAL`）；index／about `?v=20261024a`；rAF 取樣與換張行為驗證通過。（`7a073263` 已 push）
- **2026-10-24｜#59 咖啡豆詳情頁店員氣泡**：`BeanItem` 10 欄位＋自動幾何量測、Admin 2 fieldset、`0081`–`0083`；`.bc-coffee-comment` 宿主 selector 改中性 `.bc-photo-comment`；6 落點 × 8 斷點量測無溢出、console 0 error。（`edf3e87c` 已 push）
- **2026-10-22~23｜#58／#58b 首頁四步旅程 Rive 圖示列**：自架 Rive 2.35.2 ＋ IntersectionObserver 延遲載入；intro/hover/rest 修正（不再 `stop`/`scrub`）＋靜止 4s 自動循環＋圖示純白；桌機 4 欄、手機 2×2、reduced-motion 全數驗證通過。（已 push `a732cc28`）
- **2026-10-17｜#57 移除 hero／導覽列時鐘**：`bc-weather.js` `ORDER`＝`['icon','temperature']`，刪 `updateClock()`。（`28b1c322` 已 push）
- **2026-10-16｜#56 首頁照片格桌機字級再加大**：名稱／highlight 24/18px、`--bc-hero-caption-h` 68.38。（`71018e97` 已 push）
- **2026-10-15｜#55 首頁照片格桌機照片縮小**：1440 時 280×400、字級 20/16px。（`aaf7c2aa` 已 push）
- **2026-10-14｜#51 首頁順序反轉**：GUNTE hero 回第一屏＋環形字 markup／尺寸／載入可見性修正。（`bf495475` 已 push）
