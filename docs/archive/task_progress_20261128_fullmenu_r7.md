# 封存：全頁 MENU 第七輪（2026-11-28）

> 來源：`task_progress.md` 於 2026-11-30 超標（12.6K > 11.7K）時移出，只保留現況索引。

**第七輪：全頁 MENU 紙框改圓形／咖啡選單縮小／關閉鈕改白 X — ✅ 2026-11-28 完成（待部署；無 migration）**

- 使用者指示三項：① 選單內的長方紙框改圓形 ② 「咖啡選單」文字縮小 ③ 關閉鈕移除圓形背景、X 改白、移除 hover 動畫。
- ① `.bc-fm__paper` 62%×45% → 正圓：直徑 `--bc-fm-d`（≥992 `min(52vw,55vh)`／≤991 `min(55vw,45vh)`／≤767 `min(70vw,42vh)`／矮螢幕 ≤640h `min(52vw,58vh)`）＋`border-radius:50%`。
- ② `--1` 咖啡選單：桌機 `clamp(1.9rem,3.8vw,3.4rem)`（@1440 72 → 54.4px）、平板 `clamp(1.65rem,4.4vw,2.4rem)`、手機 `clamp(1.5rem,7.4vw,1.95rem)`（@390 35.1 → 28.6px）、矮螢幕 `clamp(1.6rem,3.1vw,2.35rem)`；COFFEE 隨 em 自動縮（@1440 30.2 → 22.8）。
- ③ `.bc-fm__close`：`background:transparent`、`color:#fff`、`transition:none`，hover 不再變金底／位移／陰影（實測 hover 前後 bg/transform/box-shadow 完全相同），鍵盤 `:focus-visible` 金框保留。
- 12 個視窗實測圓形與標籤關係：只有 MEMBER 在圓內（黑字），其餘 4 個全在圓外（白字），**無任何標籤跨圓邊**；`overflowX 0`、無標籤出界；關閉鈕點擊仍可關（`[hidden]`＋`body.bc-menu-open` 移除）。
- 版號：`bc-fullmenu.css ?v=20261128g → h`（`base.html:90`）；`manage.py check` 0 issue、console 0 error。
