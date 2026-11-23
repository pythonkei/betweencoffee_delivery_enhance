# 封存：詳情頁字輪更名 `.bc-coffee-ring`（2026-11-20）

**詳情頁字輪模組：更名 `.bc-coffee-ring` ＋ 名稱放大 ＋ 與商品主區加大間距 — 2026-11-20 完成（本地驗證，待部署）**

- 沿革：11-20 先把 `/about/` 的 `.bc-popeye50` 字輪移植到 `/coffee/<id>/`（不播 2020→2026
  開場）；同日第二輪依使用者指示再改三件：
- ① **更名**：`bc-popeye50` → `bc-coffee-ring`（`bc-popeye50.{css,js}` → `bc-coffee-ring.{css,js}`，
  `git mv` 保留歷史）；root class／資料節點 id（`bc-coffee-ring-data`）／keyframes 名稱／註解全同步。
  **內層 `.cw-*` 不動**（沿用原站命名，避免大範圍重寫）。
- ② **咖啡名稱放大**：CSS 檔尾 `.bc-coffee-ring--detail .cw-word` 以 `--cw-word-scale` 乘上原字級
  （桌機 1.4 → 1440×900 為 21.4px；≤767 1.15 → 390 寬為 13.9px，手機圓周短故限縮）。
  用 `calc(var(--cw-word-size, …) * scale)` 相乘，是因為 JS 在 ≤767 會把 `--cw-word-size`
  直接寫在 `.cw-stage` 上；`margin-top` 由 `-0.5rem` 改 `-0.5em` 讓放大後仍貼在圓上。
  about 頁不加修飾類別 → 維持原尺寸（回歸實測 15.3px／12 字不變）。
- ③ **間距**：`coffee.html` 的 section 加 `bc-coffee-ring--detail`，CSS 給
  `margin-top: clamp(5rem, 12vh, 10rem)`（1440×900 → 108px；≤767 → 4rem）。
  body 與模組都用同一張 fixed `bg_4.jpg` → 空白帶與模組底材質連續、無接縫。
- 版號：CSS `?v=20261120a`、JS `?v=20261120b`（about.html／coffee.html 同步）。
- 實測（Playwright、0 console error、無水平滾動）：1440×900 字輪 16 字／字級 21.42px／gap 108px；
  390×844 字級 13.9px／gap 59px／wheel 844 高；`/about/` 回歸 loader 完成、副標 visible、12 字 15.3px。
- ⚠ 必要節點檢查不可綁 loader（無 loader 時會整支 return、字輪長不出來）；`bc-coffee-ring.js` 以
  `hasIntro` 分流，about 行為不變。`_build_wheel_items()` 仍為兩頁共用資料來源。
