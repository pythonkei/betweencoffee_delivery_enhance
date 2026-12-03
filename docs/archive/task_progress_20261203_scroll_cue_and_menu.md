# task_progress 封存：SCROLL 提示四~六輪／`/bean_menu/` 數量／大字左緣對齊（2026-11-30 ~ 12-03）

> 2026-12-03 由 `task_progress.md` 移出（該檔只留現況；細節要看這裡）。
> 相關版號：`bc-scroll-cue.css?v=20261202h`／`bc-scroll-cue.js?v=20261202a`、
> `bc-coffee-title.css?v=20261130e`／`bc-coffee-title.js?v=20261130b`、`bc-reviews.css?v=20261124c`。

**reviews 跑馬燈文字字重 600 → 500（2026-12-03）— ✅ 完成（本機驗證；待部署；無 migration）**

- 使用者指示：「bc-reviews 內的文字稍微縮小一點 font weight」。
- 只改 `static/css/bc-reviews.css` 的 `.reviewsBox__text{font-weight}`：**600 → 500**（`Noto Sans TC` 在
  base.html 載 300;400;500;700;900 ⇒ 500 是真字重，非瀏覽器合成細體）。首頁／about 共用同一條規則。
- 幾何不變：`line-height` 仍 23px（≤768 20／≤480 16）、膠囊高度由 `.reviewsBox` 的 flex `align-items:center`
  決定 ⇒ 字重不影響任何盒子尺寸；內容變窄一點點，`bc-reviews.js` 的半寬/80 duration 自動重算，實測仍 ~80px/s。
- 版號 `bc-reviews.css?v=20261124b → 20261124c`（`index.html:1155`、`about.html:56`）。
- 驗證（本機 8082 新 process）：首頁 computed `font-weight 500`、`18.975px/26.45px`（16.5×1.15／23×1.15）、
  section 高 148px；about `500`、`16.5px/23px`、82 個膠囊、`--rv-scale` 未設＝1；marquee `translate3d` 持續變化
  （1.2s 位移 ≈97px）；console 0 error（僅既有 2 條 warn）、`manage.py check` 0 issue。

**首頁 SCROLL 提示：箭頭墨跡上提 0.17em（文字↔箭頭真對齊）（2026-12-02 第六輪）— ✅ `928ca643` 已 push（待部署；無 migration）**

- 使用者回報：「為什麼沒有 SCROLL 文字和向下箭頭水平對齊?? 位置偏低 2-4 px 左右」。
- 根因：`align-items:center` 只對齊**盒子**中心、不對齊**墨跡**中心 — Josefin Sans 在 `line-height:1` 的盒子仍有
  descender 留白（fontDescent 4／3px），SCROLL 全大寫無下伸部 ⇒ 文字墨跡比盒中心高 2.17px，箭頭 mask 墨跡幾乎在
  盒中心 ⇒ 盒子 delta 0 但肉眼看箭頭仍低。
- 解法：`.bc-scroll-cue__icon` 加 `translate: 0 calc(var(--bc-sc-fs) * -0.17)`（14px→2.4px、12px→2.0px）。
  `translate` 不影響排版 ⇒ cue 高 30／26.5、`--bc-sc-pad` 6／4px、底線位置不變；提升後墨跡仍在 `overflow:hidden`
  盒內（877.3~888.3 於 876~894），hover 掉落動畫不受影響。
- 量測（可重用）：CDP `deviceScaleFactor 3` 截圖 → PIL 掃亮度 ≥140 的列取文字帶／箭頭帶墨跡上下緣算中心；
  修正前 delta **+2.33（1440）／+2.17（390）**，修正後 **0.0／+0.17**。版號 `?v=20261202h`（js `20261202a`）。

**首頁 SCROLL 提示：文字加粗、箭頭縮小（2026-12-02 第五輪）— ✅ 已 push（待部署）**
- `font-weight` 400 → **500**（真字重）；`--bc-sc-icon` **18px**（≤767 15px）。版號 `?v=20261202g`。

**首頁 SCROLL 提示：去圓框＋間距 6px＋捲動 100px 淡出（2026-12-02 第四輪）— ✅ `4e91b103` 已 push（待部署）**
- 去 `--bc-sc-ring`／`border`／`border-radius`（保留 `overflow:hidden` 供 hover 掉落動畫裁切）；`--bc-sc-pad` 14 → **6px**（≤767 4px）。
- 新檔 `static/js/bc-scroll-cue.js`：`scrollY > 100` 加 `.is-out`（CSS 只 `opacity:0`＋`pointer-events:none`，回捲自動淡回）。
  **`bc-sc-in` 的 fill-mode 必須 `backwards`**（`both` 會鎖住 `opacity:1`，`.is-out` 蓋不掉）。
- 版號 `?v=20261202f`＋js `20261202a`；實測球心 delta 0.01、cue 高 32／28、console 0 error。

**首頁 SCROLL 提示：前三輪（建置／對齊球心／落點與門檻）— ✅ 2026-12-02 已 push（`3eb2978d`／`b911ff82`／`02596ec6`／`31347c11`）**
- 首輪：新檔 `bc-scroll-cue.css`＋`partials/bc_scroll_cue.html`（純 CSS），細節見 `docs/archive/task_progress_20261202_scroll_cue_v1.md`。
- 球心定位：`right: calc(var(--bc-yama-inset-r) + var(--bc-yama-ball)/2)`＋`translate: 50% 0`（**不可 `-50%`**，偏左 93px）；
  `--bc-yama-lift: 16px`；間距 28 → 14px；門檻 1200、`sc_label`→SCROLL。

**`/bean_menu/` 大字「BEAN」結尾右上角顯示已發布咖啡豆數量「(N)」 — ✅ 2026-11-30 完成（待部署；無 migration）**

- 使用者指示：「新增顯示功能在 /bean_menu/, 根據後台已發布 and 模板已顯示咖啡豆的數量。
  在 BEAN 標題結尾的右上角, 顯示小字 48px 包含 "()"；最終呈現效果如 -> BEAN(數量)」。
- 資料：`views.BeanMenu.get` 新增 `bean_count = bean_items.filter(is_published=True).count()`
  （＝後台已發布且本頁列表真的會出現的數量；若日後把 `bean_items` 改成只取已發布，這裡要同步簡化）。
- 版面：partial `bc_coffee_title.html` 新增第 4 個參數 `ct_count`（不帶＝不輸出，coffee_menu 不受影響），
  輸出 `<span class="bc-coffee-title__count">(6)</span>`（括號由 partial 補），且是 **h1 的兄弟節點**
  （JS `splitChars()` 會清空 h1）。樣式 `bc-coffee-title.css` 新 [L]：與 h1 同格 `justify-self:end`
  ＋`translate` 右推自身寬 ⇒ 左緣貼大字字框右緣、垂直與 [I] 小標同一條上基準線；
  字級 `clamp(14px, --bc-ct-fs × .1071, 48px)`（≥1120px 正好 48px，窄螢幕等比）；
  `translate` 不進 grid 版面 ⇒ 欄寬／`__pin` 置中／JS 量測值全部不變。
- 出場：`bc-coffee-title.js` ②d 的 `attached` 多第 3 個成員（小字與第 0 個字同一個 y）。
- 實測（1440）：47.98px／`--bc-ct-fs` 448px／與小標同 top-bottom(230.5、278.4)／左緣 1050.4 ＝字框右緣；
  1024 36.2px、768 27.1px、390＋320 觸 14px 下限；各尺寸 `scrollWidth == innerWidth`（無水平捲軸）；
  捲動 0/200/500/900/1400 時小字 transform 與 `.__char-inner` 同步（-0.07→-666.27→-677）；
  console 0 error；`/coffee_menu/` 仍無此節點、小標仍「Line up: Featured」。
- 版號：`bc-coffee-title.css?v=20261130e`、`bc-coffee-title.js?v=20261130b`（兩頁各一處）。

**`/coffee_menu/`、`/bean_menu/` 首屏大字與「Line up: Featured」小標左緣對齊 — ✅ 2026-11-30 完成（待部署；無 migration）**

- 根因：**字框左緣 ≠ 墨跡左緣**。trade-gothic 448px 的 `C`／`B` 墨跡內縮 15／17px，小標 48px 的 `L` 只 1px
  ⇒ 小標左緣凸出大字 12～16px；字型 metrics `actualBoundingBoxLeft` 會四捨五入（C／B 都回報 14）⇒ 只能實測。
- 修法：`bc-coffee-title.css` [C] `.__word` 加 `translate: calc(var(--bc-ct-fs) * var(--bc-ct-ink-ratio, -0.0279)) 0`
  （CSS 只放備援）；`bc-coffee-title.js` 新增 `[ink] calibrateInk()` 掃 canvas 像素量兩者墨跡留白，算出
  `ratio = −(大字留白 − 小標留白) / 大字字級` 覆寫變數，並在 `document.fonts.ready` 後重量（fallback 留白不同）。
  只寫變數／`translate` ⇒ `offsetTop`、`__pin`／`__char-inner` 的 transform 不受影響（179／358／y700／−224.45 同改前）。
- 實測墨跡左緣差（大字 − 小標，px；320 因右側固定 MENU 元件污染掃描窗，改以單獨窗口量）：

  | 視窗 | 320 | 390 | 768 | 1024 | 1440 | 1920 |
  |---|---|---|---|---|---|---|
  | coffee | +1 | −1 | +1 | +1 | 0 | 0 |
  | bean | −1 | −1 | 0 | +1 | +1 | +1 |

  `translate` ＝ −14px（`C` 起頭）／−16px（`B` 起頭）@1440；`overflowX 0`、console 0 error、reduced-motion 已套用。
  版號 `bc-coffee-title.css?v=20261130a`、`bc-coffee-title.js?v=20261130a`（兩頁各一處）。

