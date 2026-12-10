# task_progress 封存：bc-sf 自首頁搬到 about 中段（2026-12-09 完成，已上線 `16eb0f24`）

> 2026-12-10 由 `task_progress.md` 的「最近任務」移出（新任務＝bc-reviews overlay），
> 內容保留原始紀錄。

**bc-sf（捲動式頁尾模組）自首頁搬到 `about.html` 中段（2026-12-09，✅ 已上線 `16eb0f24`）**

需求（使用者）：「將 bc-sf 移動到 about.html 中間位置」；追問後選定
**`bc-blob-reveal` 之後、`.bc-fujiya-photo` 之前**（實測 ≈ 全頁 53%）。

- **`about.html` 三處**：`extra_css` 加 `bc-shop-footer.css?v=20261209a`（＋沿用首頁的
  `.bc-sf__main{display:none}` 頁面級 style）／`extra_scripts` 加 `bc-shop-footer.js?v=20261209a`
  ／`content` block 在 `{% include bc_blob_reveal %}` 後 `{% include bc_shop_footer %}`。
- **`index.html` 三處移除**：CSS link＋inline style、JS `<script>`、`bcc_footer` 的 include；
  空 `bcc_footer` block 保留（不回退 `base.html` 的 `.ftco-footer`）。副作用：首頁 DOM 已無
  `<footer>` ⇒ `bc-yama-header.js` 的 footer 交會觀察變 no-op（該段有 `if (footer && …)` 守衛）。
- **模組與「頁尾」無耦合**：`bc-shop-footer.js` 只量自己的 rect 寫 `--bc-sf-p`，pin 靠 CSS
  `position:sticky`，掛中段照樣運作；檔頭註解「首頁」字樣改記 about（CSS／JS 版號一起升）。
- **實測**（Playwright 1440×900 / 390×844，皆先整頁捲一遍讓 lazy 圖載入）：
  `.bc-sf` 1 個、top 22507＝`bc-blob-reveal` 底、高 2700（300svh）、下一段 top 25207（gap 0）；
  p=0.4998 時 stage sticky `top:0`、高 900、`bg-frame` transform `-899.82`；p=1 `.bc-sf__bottom` 入鏡；
  390 版高 2532（300svh）、stage 844、`scrollWidth == innerWidth`、0 console error。
- **踩到**：本機 `settings.TEMPLATES` 用 `cached.Loader`（DEBUG=True 也一樣）⇒ **改模板後必須重啟
  dev server**，否則 curl 看到的是舊渲染（我一開始誤判成 include 沒生效）。
