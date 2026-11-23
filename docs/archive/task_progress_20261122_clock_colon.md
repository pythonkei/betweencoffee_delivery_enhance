# 封存：task_progress 歷史段（2026-11-22 精簡時移出）

## 首頁品牌舞台時鐘：`:` 像數位時鐘閃爍（純 CSS）— 2026-11-20 完成（本地驗證，待部署）

- 冒號本來就是兩個獨立節點（`#bc-stage-clock-colon-before/after-minutes`）⇒ 只改
  `static/css/bc-brand-stage.css`（時鐘 grid 規則群下方加 `@keyframes bc-stage-clock-colon-blink`
  ＋兩條選擇器），**markup／JS 零改動**（`initFooterTime()` 只寫 hours／minutes）。
- 節奏：`--bc-colon-blink-dur`（預設 **2s**）一循環、亮 1s／暗 1s（硬切；11-20 第二輪依指示由
  1s 放慢，改這一個 CSS 變數就能再調）；`animation-delay:1.4s` 等第一屏文字揭示
  （.1＋1.2s）跑完才閃。GSAP 只動 SplitText 的「行」＋SVG 濾鏡、不寫這兩顆 `opacity`
  ⇒ 不會被 inline style 蓋掉。⚠ 不可用單一 `animation` 簡寫 —— 會吃掉 `[data-reveal]` 的
  `bc-reveal-guard`（JS 沒跑時 1.5s 後強制 visible 的保險）⇒ 並列兩支：blink 寫 opacity、
  guard 寫 visibility。`prefers-reduced-motion:reduce` 只留 guard（常亮）。
- 範圍：只掛 `.bc-brand-stage-hero`（首頁）；`/about/` 真頁尾維持常亮。版號
  `bc-brand-stage.css` `?v=20261110c` → `20261120a` → `20261120b`（index＋about）。
- 實測（Playwright、0 console error）：1280／390 冒號（16×70.4／8.8 寬）與時鐘節點 rect 全程不變、
  無橫向溢出；opacity 只在 `1/1`↔`0/0` 每 ~1000ms 硬切（兩顆同步）；reduce 模式與 `/about/`
  都只有 `bc-reveal-guard`、opacity 1。`manage.py check` 0 issue。
- ℹ️ `cdp_verify_clock_clash.py` 的 `FREEZE_JS` 會把無限動畫釘在相位 0（＝opacity 1）⇒ 量測時冒號
  固定全亮、無像素殘留，三支時鐘腳本不必改。
