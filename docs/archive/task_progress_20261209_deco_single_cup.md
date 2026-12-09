# 裝飾雙杯改單杯：移除右側 pingado、cheio 置中（2026-12-09）

> 自 `task_progress.md` 封存（2026-12-09，`bc-sf` 搬家任務開始時）。
> 上線 commit：`2d7f9d28`。

需求（使用者）：「移除右側 `bc-deco-duo__half`（pingado），不需要左右分欄，剩下的
`_deco_cheio_static.png` 動畫置中」。

- **markup**：`partials/bc_deco_duo.html` 刪掉 pingado 那格（`data-deco-variant="pingado"`）
  與它專用的濾鏡 defs `#bc-deco-liquid-key-milk` ⇒ 只剩 cheio（`artboard="cheio"`／
  fallback `images/_deco_cheio_static.png`）；外層 `.bc-deco-duo` 保留當純容器。
- **CSS**：`bc-deco-who.css`（首頁）與 `bc-brand-stage.css`（about）的 `.bc-deco-duo` 由
  「`1fr 1fr`＋16px gap」改 **單欄 `1fr`**（首頁容器仍 `min(880px,100%)`、about 為容器全寬）；
  pingado 的 `--bc-deco-xform`／`filter:url(#…-milk)` 與 `:has()` 單欄 fallback 規則一併刪除
  （不再有狀態切換，靜態 PNG 與 Rive 就緒後結果一致）。
- **杯身大小不變**：canvas／fallback 高度＝格高 84%（與欄寬無關），格中心＝容器中心＝頁面中心。
- **驗證**（Playwright，CDP `Emulation.setDeviceMetricsOverride`）：1440 液體中心 = 720 = 視口中心
  （PNG alpha 質心 475/1024 → doc 720；canvas cx 734），about 1440 同為 720；390 靜態 PNG 質心 = 195
  = 視口中心。單頁 `[data-bc-deco]`=1、`[data-deco-variant="pingado"]`=0、`scrollWidth == innerWidth`、
  0 console error、`manage.py check` 0 issue。
- **版號**：`bc-deco-who.css ?v=20261209a → 20261209b`、`bc-brand-stage.css ?v=20261209c → 20261209d`
  （index／about 同一次）、`bc-deco-rive.js ?v=20261209b → 20261209c`（只改檔頭註解）。
- **殘留**：live canvas `cx` 734 與視口中心 720 差 14px（Rive artboard 液體質心本身偏 3.75%），已知、接受。
