# 2026-12-14：`/coffee/<id>/` 移除字輪 ＋ `/about/` 字輪改用詳情頁版

> 2026-12-15 自 `task_progress.md` 封存（僅索引留在該檔）。

## 一、`/coffee/<id>/` 移除字輪（字輪只留 `/about/`，2026-12-14）

需求：「移除 localhost:8081/coffee/x/ 內 bc-coffee-ring bc-coffee-ring--detail」。

- `coffee.html`：商品主區下方那組 `section.bc-coffee-ring--detail`（含 `[data-cw-badge]`）整組刪除，
  留 4 行註解記錄；`extra_css` 的 `bc-coffee-ring.css`、`extra_scripts` 的 `bc-coffee-ring.js` 一併移除
  （該頁再無此模組 ⇒ 不載入、無 404）。模組檔與 `--detail` 樣式保留給 `/about/`。
- `views.Coffee`：不再傳 `wheel_items`（grep 確認只有 `about.html` 用它）；`_build_wheel_items()` 留給 About。
- 版面實測（本機 1440，0 console error）：`ringExists:false`、無 ring asset 請求、`#flexable-vh-20` 28px 照舊、
  商品主區 → footer → `bc-next-link` 銜接正常、無橫向捲動（`docH` 2650）。

## 二、`/about/` 字輪改用詳情頁版（移除 2020→2026 loader 開場，2026-12-14）

需求：「移除 about.html 內 .bc-coffee-ring is-ready，將 /coffee/x/ 的 bc-coffee-ring bc-coffee-ring--detail
移到 about.html 相同位置」。

- `about.html`：整組刪掉 `section.bc-coffee-ring.is-loading`＋`.cw-loader`（細線＋年份 2020→2026）＋
  `data-year-*`，原地換成 `bc-coffee-ring bc-coffee-ring--detail is-ready`（結構同 `coffee.html`）：
  副標 `is-visible`、無 loader、帶 `[data-cw-badge]` hover 徽章；中心連結改吃 `wheel_items.0.url`
  （About view 本來就有同一份 `_build_wheel_items()` 資料）。
- JS 以 loader 是否存在分流 ⇒ 無 loader＝`hasIntro=false`，跳過開場時間軸、直接終態（stage 不從透明淡入）。
  `--detail` 規則（品名 1.4×／`margin-top: clamp(5rem,12vh,10rem)`、手機 4rem／徽章）本來就在 CSS ⇒
  只改模板、不必升 `?v=`。（`/coffee/<id>/` 同日稍後依需求②整組移除 → 見上節。）
- 實測（本機 `:8081`，0 console error、無橫向捲動）：1440 與 sticky 影片距離 108px、字 21.42px（1.4×）、
  hover 徽章 `is-on`（icomoon 左右箭頭）；390 距離 58.68px、字 13.9px、環上字不重疊；`/coffee/4/` 仍 108px／16 字。
