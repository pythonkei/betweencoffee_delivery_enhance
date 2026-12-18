# 2026-12-15：`.bc-coffee-scroll` 跑馬列／`.bc-order-btn` hover／同日三則追加（已結案，封存）

> 由 task_progress.md 於 2026-12-17 封存（原「最近任務」段落原封不動搬移）。

**`/coffee/<id>/` 頁尾「推薦其他咖啡」跑馬列（`.bc-coffee-scroll`，2026-12-15，未 commit）**
- 移植 iwatetown-sdgs.jp `.c-text-scroll-area`：ftco-footer 正上方 4 列跑馬（咖啡名白＋highlight 金＋指定縮圖，隨機、排除本頁）；
  WAAPI 40px/s、hover 暫停＋整列填金、第 2/4 列反向。新增 `bc-coffee-scroll.css/.js`＋partial＋`views.COFFEE_SCROLL_IMAGES`；
  細節／地雷 → `docs/coffee-scroll.md`。
- 同日 11 次微調（尺寸／字型／箭頭／縮圖細節 → `docs/coffee-scroll.md` 第 2~11 版）；
  最新版號 `bc-coffee-scroll.css?v=20261215m`。

**`/coffee_menu/`、`/bean_menu/` 落單按鈕 hover 動畫（`.bc-order-btn`，2026-12-15；v1 已 push `0c3eb267`、v2 未 commit）**

- v2 來源改 shop.vermicular.jp（逐字 translateY 兩層＋`.Button_bg` 穹頂）＋寬 +20%／高 +5%；
  純 CSS 重寫 css＋partial（`.bc-order-btn__char`×2 層）。尺寸公式／hover 實測值 →
  `docs/menu-order-btn.md`。

**同日追加（2026-12-15，尚未 commit）**
1. 落單按鈕文字偏低 ⇒ `.bc-order-btn__text{transform:translate3d(0,-0.5px,0)}`
   （Noto Sans TC ink 中心比字體盒中心低 0.5px；按鈕高度不變 47.016；hover 終態迴歸通過）。
2. `index.html:296` `.bc-lineup` COFFEE 卡插畫 `takeaway_cup.png → takeaway_cup.svg`
   （同 351×459 線稿；`--bg-cup-h`／clip-path／`invert(1)` 都不變；`?v=` 免升，只有模板改）。
3. `/coffee_menu/` 動態線底圖 `ani_bean.svg → ani_coffeecup.svg`：
   `coffee_menu.html` 傳 `ct_line="ani_bean_line_il bc-ct-line--cup"`＋`bc-coffee-title.css`
   末尾 [K-2] 覆寫 `::after` 底圖（`/bean_menu/` 仍豆子）；`bc-coffee-title.css?v=20261215a`、
   `bc-order-btn.css?v=20261215c` 兩頁都升。
