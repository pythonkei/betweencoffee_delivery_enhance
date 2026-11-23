# `/coffee_menu/` COFFEE 上方新增「Featured」小標（2026-11-18）

> 2026-11-20 從 `task_progress.md` 移出（活文件 11.7K 預算）。此段後續已被 11-20 的
> 「隱藏直排 `( Line Up )` ＋小標改 `[Line up]: Featured` ＋ banner 加高 620px ＋ `__pin` 上內距」
> 覆蓋，現行值以 `task_progress.md` 第一節為準；本檔只留當時的參數與實測。

**/coffee_menu/ COFFEE 上方新增「Featured」小標（分兩行、行距小、同互動）— 2026-11-18 完成（本地驗證）**

- 需求：「修改 bc-coffee-title__stage, bc-coffee-title__word 文本添加文字 'Featured' 分開兩行,
  行距小, 相同互動效果, 位置在 COFFEE 文字上」，同日追加「修改Featured <- 約 48px」。
- 做法：新增 `<p class="bc-coffee-title__featured">Featured</p>` 當 h1 的**兄弟節點**
  （在 `partials/bc_coffee_title.html`，排在 h1 之前；⚠ 不可放進 h1 —— `splitChars()` 會清空重建）。
  · CSS `[I]`：`grid-area: 1/2`（與 h1 同格、不進文件流）＋ `align-self:start`／`justify-self:start`
    ＋ `translate: 0 calc(-100% - gap + cap-offset×fs)` ⇒ 底邊停在 'C' 墨跡頂、左緣對齊 'C'；
    兩行間距只由 `--bc-ct-featured-gap`（`max(3px, fs×.018)`，桌機 8px／手機 3px）決定，
    **COFFEE 與插畫位置完全不變**。字級 `clamp(14px, fs×.1071, 48px)`
    （沿革：首版 .0714／32px → 使用者「約 48px」⇒ .1071／48px；≥1120px 封頂 48、
    1024 → 43.9、768 → 32.9、390 → 16.7、320 觸 14 下限），
    字型沿用 trade-gothic（League Gothic，小寫字盒），`text-transform:none`。
    定位走 `translate`、出場走 JS 的 `transform` ⇒ 兩者相加不互蓋（同 kicker 手法）。
  · JS `[featured]`：新增 `attached = [kicker, featured]`（②d），④ 改成同一組迴圈，
    沿用第 0 個字（C）的 local／y ⇒ 與 kicker、'C' 同步出場；托住由 `__pin` 帶著走。
- 版號：`bc-coffee-title.css ?v=20261118j`、`bc-coffee-title.js ?v=20261118c`。
- 實測（Playwright ＋ 本地 runserver）：1440 → Featured **48px**（盒 y 122.5–170.4、寬 125.7；
  字框頂 170.8、'C' 墨跡頂 178.5 ⇒ 間距 8.1px）、左緣 x 皆 493.3；1920 同尺寸、
  1024 → 43.9px（間距 7.45）、768 → 32.9px（5.48）、390 → 16.7px（2.98）皆與 kicker 無重疊、
  未壓到 navbar／logo；COFFEE 字框（358.4）、插畫（385.3×499.4）、kicker 位置與改動前一致；
  捲動 0/450/600/750/858：Featured 的 transform 與 kicker、'C' **完全相同**（−0.41 → −569），
  捲回 0 全部歸零；各斷點無水平捲軸；reduce-motion 不拆字、Featured 仍正確定位；0 console error、
  `manage.py check` clean。
