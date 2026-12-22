# 2026-12-22：首頁頁尾 `.bc-sf` 三輪（恢復 → 素材／影片 → 對齊／按鈕）

> 由 `task_progress.md` 封存（2026-12-22 第三輪結案時）。現況摘要留在 `task_progress.md`。

**首頁頁尾恢復 `.bc-sf` ＋ 輪播 `#bc-deco-carousel` 搬回 `#bc-deco-who` 下方（2026-12-22）**
- 使用者：「footer 恢復上一版本」＝`.bc-pf` 之前的 12-21 第二輪捲動式頁尾 `.bc-sf`；
  「把 bc-deco-carousel-section 調整回原本的位置」＝`#bc-deco-who` 正下方。
- `index.html`：`bcc_footer` → `{% include partials/bc_shop_footer.html %}`；`.bc-mh` 三檔休眠
  （extra_css／extra_scripts 的 link／script 註解）；補回 `bc-shop-footer.css/js?v=20261209a`
  ＋inline `.bc-sf__main{display:none}`（與 about 同一條）；`#bc-deco-who` 後重新輸出
  `<section class="bc-deco-carousel-section bc-deco-carousel-section--block" id="bc-deco-carousel">`。
- `static/css/bc-deco-carousel.css` 新增 `--block` 修飾子（靜態流、`transform:none`、padding 回
  12-10 初版；舞台維持 320／括號 608），頁尾 absolute 版留給休眠的 `.bc-mh`；
  `partials/bc_mask_hero.html` 內那份移除。版號 `bc-deco-carousel.css/js?v=20261222a`。
- 實測 1440：section 緊貼 `#bc-deco-who` 下方（gap 0）、relative／transform none、舞台 320×320、
  括號 608、10 張、`#bc-deco-carousel` ×1、3s 自動換圖（1→2→3）；`footer.bc-sf` 高 2700（300svh）、
  `.bc-sf__stage` sticky、捲到底 `--bc-sf-p`＝1.0000、`.bc-sf__main` display none；
  390：舞台 184／括號 350、無橫向溢出；`/about/` 不受影響（`.bc-sf` ×1、carousel 0）；
  0 console error／0 個 4xx。截圖 `~/bc_verify_logs/home_sf_carousel_block.png`、`home_sf_footer_1440.png`。
**`.bc-sf` 素材換 footer_lg_*／footer_sm_* ＋ 3 格影片容器（12-22 第二輪）／文字對齊 Logo＋按鈕放大（第三輪）**
- 第二輪「修改 .bc-sf 內捲動背景圖片，並將部分圖片改為影片容器」：大（`.bc-sf__bg`）＝
  `footer_lg_01.jpg`／`footer_lg_02.webm`／`footer_lg_03.jpg`；小（`.bc-sf__photos`）＝
  `footer_sm_01.webm`／`footer_sm_02.jpg`／`footer_lg_03.webm`（原兩組共用 `who_01~03.jpg`）。
  3 格 `<video>`（muted／loop／playsinline／preload=none、無 poster／autoplay）；CSS 選擇器
  一律 `img, video` 成對（含 reduced-motion）；JS `playVideos()`（IO 進窗 play／離窗 pause、
  分頁隱藏 pause、reduced-motion 不播）。`footer_lg_02.webm` 自 ~/Downloads 補入；
  `footer_lg_01.webm` 已被使用者改名 `footer_sm_01.webm`。
- 第三輪「標語與版權右移，和 Logo 對齊同一條垂直線」：兩者左緣吃 `--bc-sf-txt-left`
  （＝左上品牌字 `.bc-navbar-brand-fixed` 墨跡左緣：≤991.98 16px／≥992 68px）；
  「右下角所有按鈕放大」：社群 1.9→2.5rem（≥768 2.06→2.75rem）、回頂端 2／1.9→2.7／2.5rem。
  css／js 版號 → `?v=20261222c`（index＋about）。
- 驗證 `docs/verify/cdp_verify_shop_footer_media.py` 13/13 PASS；第三輪實測 390：logo 墨跡
  16.12／標語 16／版權 16、鈕 37；1440：68／68／68、鈕 44、無溢出、0 console error。
  截圖 `~/bc_verify_logs/{sf_align_1440,sf_align_buttons_390,shop_footer_media_1440}.png`。
- 第四輪「隱藏 Instagram 按鈕」：`partials/bc_shop_footer.html` 的 Instagram `<a>` 用 Django
  `{% comment %}` 整段停用（不輸出 DOM、不留空位；恢復＝移出 comment 區塊），社群列剩
  WhatsApp／Facebook（1440 44px、390 37px，間距 8px；回頂端仍在最右）。CSS／JS 未動（版號
  維持 `20261222c`）。順帶記錄：`base.html` 舊頁尾 `.ftco-footer-social` 仍有一顆 Instagram，
  只在 `/coffee_menu/`、`/bean_menu/` 輸出（本次未動）。
  驗證腳本加 A9／C5（社群 2 顆＋DOM 無 `.icon-instagram`）→ 19/19 PASS；`/about/` 首次 D2
  曾因影片 metadata 未載入（rs 0）誤判，重跑即過（時序 flake）。
