# `/about/` 兩顆動態 blob `#bc-blob-motion`

> 2026-12-28。移植 baron.bar 首頁的兩組 SVG 動畫：**taste**（6 隻小金 blob 沿路徑游動
> ＋中央大 blob 呼吸）與 **pulse**（兩圈脈動環＋果凍核心）。
> 位置：`about.html` 的 `bc-who`（形象字）**正下方**、`.flexable-vh-20` 之前。

## 檔案

| 檔案 | 內容 |
|---|---|
| `templates/betweencoffee_delivery/partials/bc_blob_motion.html` | `<section id="bc-blob-motion">`：2 支 SVG＋6 條 `<mpath>` 路徑 |
| `static/css/bc-blob-motion.css` | 版面（2 欄 → ≤767 單欄）、keyframes（脈動／果凍／呼吸） |
| `static/js/bc-blob-motion.js` | IntersectionObserver（threshold .15）→ 切 `.is-in` ＋ `pauseAnimations()/unpauseAnimations()` |
| `docs/verify/cdp_verify_blob_motion.py` | 驗證腳本（28 項；1440／390／reduced-motion） |

掛載：`about.html` 的 `extra_css`（`?v=`）、`{% include %}`、`extra_scripts`（`?v=`）。

## 結構

```
section#bc-blob-motion.bc-bm[aria-hidden]        overflow:hidden（收游出 viewBox 的小 blob）
  div.bc-bm__grid                        2 欄、置中（≤767 單欄）
    figure.bc-bm__item--taste
      svg.bc-bm__svg (viewBox 368×346, overflow visible)
        path#bc-bm-motion-1~6 .bc-bm__track   6 條路徑（不描邊、只給 mpath 用）
        6 × g > path.bc-bm__blob(.--deep) + animateMotion dur=6s calcMode=spline + mpath
          3 隻 --deep 另帶 animate fill-opacity 1→.55→1
        path.bc-bm__core                      中央大 blob，6s 呼吸（origin 48% 48%）
    figure.bc-bm__item--pulse
      svg.bc-bm__svg (viewBox 319×276)
        path.bc-bm__ring--a / --b             脈動 2s、delay .25／.4
        path.bc-bm__pulse-core                果凍 2s
```

## 三種動畫各有各的做法

| 動畫 | 做法 | 原因 |
|---|---|---|
| 沿路徑游動 | **SMIL `animateMotion`**＋`<mpath>`（同時寫 `href` 和 `xlink:href`） | 只有它能吃任意 path；CSS `offset-path` 在 Safari 行為不一 |
| 脈動環／果凍／呼吸 | **CSS keyframes**＋`transform-box: fill-box` | 原站是 framer-motion，這裡不引 GSAP／framer；`fill-box` 才能對「該 path 自己的 bbox」縮放 |
| 播放／暫停 | JS 一次 `IntersectionObserver` 同時切 `.is-in` 和 `svg.pauseAnimations()` | 對應原站 `onViewportEnter/Leave`。CSS 動畫預設 `animation-play-state: paused` |

## 地雷（踩過）

1. **`animation` 簡寫會重設 `animation-play-state`** ⇒ `.bc-bm__anim{paused}`／`.bc-bm.is-in .bc-bm__anim{running}`
   **必須寫在檔尾、所有 `animation:` 宣告之後**。寫在前面（同權重 0,1,0）會被
   `.bc-bm__ring--a{animation: ...2s...}` 蓋掉 ⇒ 未進視口 CSS 動畫照跑
   （實測 ring `getAnimations()[0].playState` 一直是 `running`、`stroke-width` 停在中間值 1.28px）。
2. **Bootstrap 的 `svg:not(:root){overflow:hidden}` 權重比 `.bc-bm__svg` 高** ⇒ 小 blob 游到
   viewBox 外會被裁掉。要另外寫 `.bc-bm .bc-bm__svg{overflow:visible}`（多一層 class 才蓋得過）。
3. **`.bc-bm__core` 的 `transform-origin: 48% 48%`** 要寫在共用的
   `transform-box: fill-box; transform-origin: 50% 50%` 之後，否則被蓋回 50%。
   另外 CSS 註解忘了收尾 `*/` 會把下面整段規則（含 `transform-box`）吞掉 ⇒ 圈圈改成
   以 viewport 中心縮放、`stroke-width` 也停在基準值（驗證腳本已加 `transform-box` 斷言防再犯）。
4. **id 全部 `bc-bm-` 前綴**：`about.html` 已有很多 SVG id，重名會讓 `mpath` 指錯。
5. **reduced-motion**：CSS 關掉 keyframes、圈圈 `display:none`；JS 的 `reduced()` 會擋掉
   `.is-in`（永不開跑），SMIL 由 `pauseAnimations()` 釘在第 0 格。原站的
   `clipPath #pulse-blob-clip` 只自指、沒有作用 ⇒ 故意不搬。
6. **驗證腳本等 `document.readyState === 'complete'`**：`/about/` 很長（含影片），固定 sleep 3.5s
   常常還在 loading（模組 JS 尚未執行）⇒ reduced-motion 那項會誤判成 `paused:false`。

## 原站色階 → 品牌金

原站 6 隻小 blob 有 3 隻用第二種較深的金色。搬過來一律 `var(--bc-gold)`，
深淺改成 `fill-opacity` 1 → .55 → 1（見 `.bc-bm__blob--deep` 與其 keyframes）。
