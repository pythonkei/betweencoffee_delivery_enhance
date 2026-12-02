# 2026-11-30 批次（首頁天氣／首屏隱藏插畫／頁尾隱藏）

> 2026-12-02 由 `task_progress.md` 封存（該檔超過 11.7K 上限；只保留現況摘要）。
> 內容為已完成的四項（天氣貼齊時鐘列、`/coffee_menu/` 首屏隱藏插畫、首頁頁尾隱藏 `.bc-sf__main`、`/bean_menu/` 首屏隱藏插畫），細節只在追查舊狀況時 grep。

**首頁 hero 天氣（`.bc-stage-weather`）行動版貼齊時鐘列 — ✅ 2026-11-30 完成（待部署；`73917d37`；無 migration）**

- 使用者回報：「行動版上 `.bc-stage-weather` 位移上方」。根因（不是 `dvh`／瀏覽器工具列）：
  ≤991px 時天氣是 `.bc-stage-time`（`#bc-stage-clock`）的 grid item（欄 1／列 1，與 `{` 同一格），
  `bc-brand-stage.css` 給它 `align-self:start` ⇒ 貼齊「該列頂端」，而該列高度由環形照片區撐出來
  ⇒ 視窗愈寬、天氣離 `{` 愈遠，看起來像被推到左上角。規則位置：`bc-brand-stage.css:782`（定位）、
  `:828`（≥992px 的 `--bc-weather-nudge`）。
- 修法：`index.html` 的 `extra_css` 末尾加頁面級 `<style>`（只在 `max-width:991px` 生效）：
  `align-self:center` ＋ `transform:translateY(calc(-50% - 5.1vw - 12px))`（＝自身半高＋`{` 半高 5.1vw＋12px）
  ＋ `justify-self:start`（左緣＝該列起點＝頁面留白）。`transform` 不參與 grid 版面 ⇒ 列高／`{`／
  環形照片圓心不變；≥992px「天氣在 `{` 左邊獨立一欄 ＋ nudge 24px」完全沒動。共用 CSS 未改 ⇒ 免升 `?v=`。
- 改前→改後實測（天氣底緣→`{` 頂端／天氣左緣）：320 41→12／0→13、390 51→11／6→16、414 57→12／8→17、
  768 137→11／31→31、991 未量→11／40；≥992px（992 t343 l42 109×88、1440 t343 l58）完全未變。
- 另測：`overflowX 0`、console 0 error；載入 150ms 與 2.5s 讀到的 `transform` 相同（`clip-down` 只動 clip-path）。
**`/coffee_menu/` 首屏隱藏插畫、COFFEE 置中 ＋ 首頁 hero 天氣移除 `.date` 逗號 — ✅ 2026-11-30 完成（待部署；`0bcb9cd9`、`4aaa30db`；無 migration）**

- ① `coffee_menu.html` 的 `extra_css` 末端加頁面級 `<style>.bc-banner-bgonly .bc-coffee-title-bg{display:none}</style>`
  （與 `/bean_menu/` 同一做法，共用 `bc-coffee-title.css` 不動；恢復＝刪這條）。
  實測 1440／1200／992／768／390／1366×640：`bgDisplay:none`、`wordCenterOffset` 0 px（改前 @390 偏右 62px）、
  `featuredLeftOffset` 0、`overflowX 0`；捲動 400px ⇒ pin `translate3d(0,400px,0)`、字固定在 viewport y279、console 0 error。
- ② `partials/bc_brand_stage_hero.html` 的 `.date` 把 `<span class="month"></span>, <span …>` 改成
  `<span class="month"></span> <span …>`（只留一空格）⇒ 實測顯示「NOV 30 ＋ Mon 徽章」、`textContent` 無逗號；
  `nav.html` 的全站 navbar 天氣元件（同 markup）未動，仍為「Nov, 30」。
- 兩者都只改模板 ⇒ 免升 `?v=`；`manage.py check` 0 issue。

**首頁頁尾隱藏 `.bc-sf__main`（膠囊鈕＋子選單，目前不用）— ✅ 2026-11-30 完成（待部署；`c1370ebb`；無 migration）**

- `index.html` 的 `extra_css` 末尾加頁面級 `<style>.bc-sf__main{display:none}</style>`；不改 partial、不改
  `bc-shop-footer.css`（markup 全留、免升版號，恢復＝刪這條）。只剩 `.bc-sf__bottom`，原 `margin-bottom` 隨之消失無多餘留白；
  `bc-shop-footer.js` 不讀此節點 ⇒ `--bc-sf-p` 不受影響。實測 1440／992／390：bottom 不重疊、距底 30／30／15px、console 0 error。

**bean_menu 首屏隱藏插畫、BEAN 置中 — ✅ 2026-11-30 完成（待部署；無 migration）**

- 作法同 `/coffee_menu/`：`bean_menu.html` 頁面級 `<style>` 加 `.bc-banner-bgonly .bc-coffee-title-bg{display:none}`
  （共用 CSS 不動）。原理：`__stage` 的 grid 第 1 欄（插畫）寬歸零 ⇒ `__pin` 的 `place-items:center` 置中 ⇒ 字框中心＝視窗中心。
- 實測 1440／1200／992／768／390／1366×640：`wordCenterOffset` −0.01~0（改前 @390 偏右 62px）、`overflowX 0`、
  `featuredLeftOffset 0`、托住／逐字出場照舊、console 0 error；⚠ 改模板後 `--noreload` 的 dev server 要重啟。
