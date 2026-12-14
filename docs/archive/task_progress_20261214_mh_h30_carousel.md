# 封存：`.bc-mh` 高度 −30%（12-14）＋ `#bc-deco-carousel`（12-10/11）

> 2026-12-14 自 `task_progress.md` 移出（新增 about 字輪條目撞 12KB 上限，只留現況摘要）。

**首頁頁尾 `.bc-mh`「窗口拼貼」高度縮減 30%（2026-12-14）**

需求：「bc-mh-footer 高度縮減 30%」。只動長度，視差／換圖／JS 全不動（位移以圖片高度 % 表達）：
- 手機 `.bc-mh` `100svh → 70svh`；≥768 `clamp(100svh,112.5vw,1800px)` → `clamp(100svh,78.75vw,1260px)`
  （下限仍 100svh：短於一屏 sticky 失效／圖說層溢出）。
- `.bc-mh__meta` 在 `max-width: 767.98px` 改 `height: 100%`（否則 100svh 會溢出 70svh 的 section）；
  ≥768 維持 100svh ⇒ pin 照舊（JS 以 `rect.height - innerHeight` 正規化 p）。
- 版號 `bc-mask-hero.css?v=20261212a → 20261214b`（index.html；about.html／partial 註解同步）。
- 驗證（本機 `:8126`，0 console error、無橫向捲動、TOP 回頂 0）：1440 1620→1134（p 0→0.9988）、
  1920 1800→1260、390 844→591（meta 591、字卡與 TOP 在框內）、844×390 949.5→665；1440 docH −486。

**首頁裝飾線稿輪播 `#bc-deco-carousel`（2026-12-10；2026-12-11 換 `ani_border.svg` ✅ 已上線）**

需求：「deco_template-01~10.svg 在 bc-deco-who 下方、正方形、每 3 秒切換、每次用
Follow Your Rhythm 效果」；第二輪「640 → 400」＋「外圈套 bc-bracket-frame 括號」。

- 新檔 `bc-deco-carousel.css／.js`＋`partials/bc_deco_carousel.html`；切換＝`.is-active`＋
  `window.BC_MEDIA_REVEAL()`（品牌舞台 goo 揭示）；SVG 無 fill ⇒ item 層 `invert(1)`。
- 括號 `ani_border.svg`（1s 抖動）＝舞台 1.9 倍＝760、上緣 padding 0.275×舞台（400 ⇒ 110）。
- 實測 1440～1920 舞台 400、3.0s／張、0 console error；CSS `?v=20261210c`。
- ⚠ `deco_template-*.svg` 原本在 `.gitignore`（2026-11-26 判定「頁面無引用」）⇒ 已於
  2026-12-11 移除該規則，否則正式站 10 張全 404。細節 `docs/home-deco-carousel.md`。
