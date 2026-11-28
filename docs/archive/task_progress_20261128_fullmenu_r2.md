# 全頁 MENU 第二輪（2026-11-28）— 封存紀錄

> 由 `task_progress.md` 移出（2026-11-28，docs_size_check 超標）。
> 現況摘要留在 `task_progress.md`「最近任務」；本檔只作追查細節用。

**全頁 MENU 第二輪：關閉鈕 hover 消失修正／我的訂單加大／英文文字再加大 — ✅ 2026-11-28 完成（待部署；無 migration）**

- 使用者回報：「1 全版選單關閉按鈕懸停狀態時全黑、沒看到按鈕；2 我的訂單文字加大；3 所有英文文字加大」。
- **① 關閉鈕 hover 消失（真 bug）**：`style-utilities.css` 有一條 `button:hover{background-color:transparent}`
  ⇒ 特異度 (0,1,1) ＞ `.bc-fm__close` 的 (0,1,0)，滑鼠一進來白底圓就被吃成透明、只剩黑底。
  修法：`.bc-fm__close:hover,:focus-visible` **明寫** `background-color`（同特異度但順序在後）
  → hover 改品牌金 `#c49b63` ＋ `translateY(-1px)` ＋ 陰影；實測 hover `rgb(196,155,99)`。
- **② 我的訂單加大**：桌機 `clamp(1.05rem,1.7vw,1.7rem) → clamp(1.25rem,2.05vw,2.05rem)`（@1440 = 29.5px）、
  平板新增 `clamp(1.15rem,2.2vw,1.5rem)`、手機 `0.85–1.05 → 1–1.25rem`（@390 = 16.4px）。
- **③ 英文文字加大**：`.bc-fm__item-en` 桌機 `max(.6rem,.26em) → max(.72rem,.3em)`（COFFEE 18.7→21.6px）、
  `--5` 購物車 `0.72 → 0.8rem`（12.8px）、手機 `max(.55rem,.24em) → max(.68rem,.28em)`（9.9px，root 14.625px）、
  手機 `--5` `0.78rem`（11.4px）、紙框小字 `.bc-fm__mark-sub` `0.62 → 0.75rem`（12px）。
- 版號：`bc-fullmenu.css?v=20261128a → 20261128b`（JS 未動）。檔頭註解新增 ⑦ 記錄本輪三項。
- 實測（Playwright / 8081）：`1440×900`、`768×1024`、`390×844`、`375×667` 五顆標籤皆 `inView`、底部一列
  「我的訂單 ↔ 購物車」間距 154px（375）、`overflowX 0`；hover 關閉鈕可見（金）；點關閉鈕 ⇒ `#bc-fullmenu[hidden]`
  ＋ `body.bc-menu-open` 移除；`manage.py check` 0 issue、console 0 error。
- 註：本輪加的 `.bc-fm__mark-sub`（12px）在**第三輪**已整個移除（節點＋樣式），上面的數值只作歷史對照。
