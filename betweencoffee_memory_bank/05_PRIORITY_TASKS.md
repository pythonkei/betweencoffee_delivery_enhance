# 05_PRIORITY_TASKS

> 2026-11-20 複驗版（2026-10-25 版之後累積 10-28 ~ 11-20；原檔 100KB 已封存：`docs/archive/memory_bank_05_full_20261017.md`）。
> 本檔**只放未完成**與**最近完成一行式**；已完成項目的完整說明不在此，必要時 grep 封存檔。

## 當前版本控制狀態（2026-11-20 複驗）

- ✅ `origin/main` 尖端＝`19bdcacb`（2026-11-20 `/coffee_menu/` 首屏定版），本機 `main`＝`origin/main`（複驗用 `git log -1`，不寫死 hash）
- ⚠ 工作區有**使用者本機未追蹤素材（勿代為 commit）**：`_shot/`、`tmp_gt/`、`static/images/photoarea/pa-3__.webp`、`static/media/hero_06_.webm`
- ℹ️ `.gitignore` 排除的本機素材（`static/images/hero_bg.mp4` 81MB 未引用、`recommended-pages/` 底線開頭變體、`ani_*_apng.png`）不入庫
- ⚠ 正式站 live＝`226f2785`（11-19 coffee-dirs v8）⇒ **待部署 `226f2785..origin/main`（9 筆）**；autoDeploy＝off → push 不會上線

## 近期優先（未完成）

| # | 任務 | 類型 | 備註 |
|---|---|---|---|
| 1 | **手動部署 `226f2785..origin/main`（9 筆）** | 維運 | 到 Render dashboard 按 Manual Deploy；上線後複驗：`/coffee_menu/` 首屏定版（featured 230／word 279–637／插畫 208–708／商品 734、hold 978、`__kicker` 不應存在、`__featured`＝`{ Line up : } Featured`）、`/coffee/<id>/` 有 `bc-coffee-dirs.css?v=20261119i`＋`bc-coffee-ring`（字輪 1.4×、上距 clamp）、`/about/` 有 `bc-sticky-mv`＋遮罩 75%、`bc-catch` 字輪、`bc-coffee-ring` 在 sticky 下方、詳情頁字輪 hover **中心杯圖** `.cw-center` 出現金圓徽章（左右箭頭、無文字、字輪照常慢轉）、`/coffee_menu/` 有 `bc-coffee-title.css?v=20261122a`（1340px 以下插畫與 COFFEE 等比縮、插畫高＝字框 1.39 倍）、咖啡／咖啡豆卡片「名稱↔亮點 2px、亮點↔價格 12px」（`bc-components.css?v=20261122a`）、品牌舞台渲染後不得出現 `footer*` class、首頁品牌舞台時鐘 `:` 會閃爍（2s 循環）、環形照片列 hover 徽章／拖曳、`/bean/<id>/` 氣泡、migration `0081`–`0085` 已套用 |
| 2 | 咖啡／咖啡豆氣泡文案校稿 | 內容（Admin） | 咖啡：`CoffeeItem.staff_comment_1/2/3`（留空＝不顯示，目前僅 Butter King 有第 1、3 句）；咖啡豆：`0083` 已預填 6 款草稿待改寫 |
| 3 | 行動端 `.bc-reviews-section` 縮放 | 前端 | 新增 ≤768 媒體查詢；純 CSS、可逆 |
| 4 | `bean_menu` REAL 模組驗收 | 前端 | 響應式檢查後收尾 |
| 5 | yama `tax-nav` 收尾 | 前端 | welcome 面板已隱藏、圓球配色（`#774f18` / hover `#1a1919`）已完成，剩平板層確認 |
| 6 | 安全性收尾 | 維運 | 確認支付寶金鑰已輪換（2026-08-01）；`git filter-repo` 清除歷史金鑰（init commit 曾含 alipay pem）；repo 建議改 private。見 `docs/security/git-history-cleanup.md` |

## 最近完成（一行式）

- **2026-11-22｜首頁推薦雙卡改名 `bc-lineup` ＋ 標題右側插畫**：① 依指示把 `.bc-recommended-pages` 模組改名為 **`bc-lineup`**（檔案 `bc-lineup.css/js`；class `.bc-lineup`／`.bc-lineup__list`／`.bc-lineup__link`／`.bc-lineup-page__*`；data `data-bc-lineup`；變數 `--lineup-ease-*`），一對一改名、數值與動畫未動；② COFFEE 右側加 `images/takeaway_cup.png`、BEANS 右側加 `images/search_img03.png`（`.bc-lineup-page__title-img`，`filter: invert(1)` 轉白線稿、`height` 手機 1.404em／≥64rem 1.2168em＝依指示兩次放大 30%＋20%、`translateY(-0.144em)` 使墨線中心與文字墨線中心水平對齊）。版號 `bc-lineup.css?v=20261122c`、`bc-lineup.js?v=20261122a`；CDP 1440／1024／768／390 圖高 63.27／44.98／70.08／35.58、文字-插畫墨線中心殘差 ≤1.03px、`clip_top_in_link` 與卡片尺寸未變、hover 仍正常、0 溢位、0 console error。

- **2026-11-22｜`/coffee_menu/` 產品卡「價格」字級加大**：使用者指示「咖啡產品列表價格文字加大」⇒ `bc-components.css` 新增 `.coffee-mix-grid … .price{font-size:calc(var(--bc-fs-lg)*1.2)}`（1440 20→24／span 22→26.4、1024 18.2→21.9、768 16.9→20.3）＋`≤767.98px` 12→15px（span 13.2→16.5）；只綁 `.coffee-mix-grid`（僅 coffee_menu 有）⇒ `/bean_menu/` 不變；名稱 `--bc-fs-xl` 26 仍大於價格 ⇒ 層級未翻轉；`bc-components.css?v=20261122b`（`base.html:49`）；CDP 1440/1024/768/390 無裁切、無溢位、無新 console error。

- **2026-11-22｜首頁 who 區手繪 SVG 改品牌金**：使用者指示「`.who-content-text` 內全部綠色 svg 動畫效果顏色改為主題色」⇒ 3 支 SVG（`who-circle-svg` 執著圓圈／`wwa-members-svg` 有溫度緞帶／`who-arrow-svg` 腦力箭頭）的 `fill="#bfff00"` 改 `fill="currentColor"`，顏色改由 `bc-who.css` 檔尾 `.bc-who-section .who-content-text …{color:var(--bc-gold)}` 給（日後換色只改 `--bc-gold`）；mask／opacity .75 不動。`bc-who.css?v=20261116c`→`20261122a`；CDP 1440／390 fill `rgb(196,155,99)`、0 溢位、console 0 error。同頁 `.capabilities` 的 `#bfff00` 依指示未動。

- **2026-11-22｜`/coffee_menu/` 產品卡間距 ＋ 首屏小標花括號**：① `bc-components.css` `.bc-menu-highlight` `margin:.1rem auto 0`→`0 auto .75rem` ＋ `.bean-mix-group .menu-wrap .text h5{margin-bottom:.1rem}` ⇒ 名稱↔亮點 8→2px、亮點↔價格 0→12px（`/bean_menu/` 同步，共用元件）；② `bc_coffee_title.html` 小標 `[Line up]: Featured`→**`{ Line up : } Featured`**（CSS `text-transform:none`／nowrap 直接吃，1440 寬 311px、390 寬 91px、0 溢位）。`bc-components.css?v=20261117a`→`20261122a`（`base.html:49`）。

- **2026-11-22｜`/coffee_menu/` 首屏「插畫 ＋ COFFEE」改單一比例尺**：插畫寬原本 `min(0.86em, calc(100vw − 2.072em − 2vw))`（＝字用完剩下的寬度）⇒ <1340px 恆為 0.38em 寬、1120–1340px 字級封頂後**只有插畫在縮**；改兩處 —— `bc-coffee-title.css:147` `--bc-ct-fs` 40vw → **33vw**、插畫 `width: 0.86em`，整組 2.932em ≈ 96.8vw ⇒ 任何寬度插畫高恆為字框 1.39 倍，≥1358px 與改前完全相同。`?v=20261120b`→`20261122a`；CDP 17 斷點（320–1440）0 水平溢位、比例固定。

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
