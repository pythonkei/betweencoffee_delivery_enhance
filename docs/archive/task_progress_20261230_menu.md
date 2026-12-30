# 全頁 MENU 第三／四輪（2026-12-30，已封存）

> 現況（最終樣式）見 `docs/fullmenu-jxl.md` §二；此處只留當時的過程紀錄。

**全頁 MENU 第四輪（12-30）**：使用者「hover 顯示異常、發生在整個頁面」⇒ 根因 `.bc-menu__link`
是 block-level flex、`a` 寬＝整欄 1325px ⇒ 加 `width: fit-content`（hover 只到文字本身）；
「每個文字按鈕（中英文）稍微增加間距」⇒ 英文 `line-height .875→.92`（中→下一個英
＋2px）、中文 `margin-top −.06em→−.05em`（英↔中 ＋4.4px）；空間由 `.bc-menu__body`
padding（上 16vh→15vh、下 9vh→7vh）＋中文 `min(1.6vw,2.6vh)` 讓出（1366×640 也不長捲軸）；
`bc-menu.css?v=20261230c`；`docs/verify/cdp_verify_menu.py` 加 `hover_scope` 檢查。
**全頁 MENU 第三輪微調（12-30）**：英文標籤再放大 `clamp(3.4rem, min(10vw,13vh), 7.5rem)`
（1440×900 ⇒ 117px；加 vh 上限避免矮視窗撐出捲軸）＋每個英文下方加中文小字
`.bc-menu__sub`（(咖啡)(咖啡豆)(會員)(訂單)(購物車)，Noto Sans TC、負 margin-top 緊貼英文下緣）；
列高改由內容決定（`.bc-menu__label` 仍 `line-height:.875`）；`bc-menu.css?v=20261230a`。
