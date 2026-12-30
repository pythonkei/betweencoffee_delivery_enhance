# 首頁大標 `.bc-lineup-title`（LINE UP ＋ Featured）

> 2026-12-26 建立（使用者指示：移植 beevrac.fr 首頁 `.slider-products` 內
> `c-section-title.section-title` 的設計／字體／捲動互動）。
> 位置＝`<aside class="bc-lineup">`（`#bc-lineup`）內、`.bc-lineup-band` include **之前**
> （＝整個 aside 的第一個子元素；字帶正上方）。改這個區塊前先讀本頁。

## 一、來源與改字

- 參考站：`beevrac.fr` 首頁 `/` → `.slider-products > c-section-title.section-title`
  （原站是 GSAP + ScrollTrigger 的 custom element `c-section-title`）。
- 使用者指定的改字：overline「En ce moment」→ **Featured**；標題「Sélection」→ **LINE UP**。
- 原站淺底黑字（stroke `#262322`、overline 橙）→ 本專案深底：
  **stroke／中央實心＝`#fff`、overline＝品牌金 `--bc-gold`**。
- **字型（2026-12-26 使用者選定「自架 beevrac 的 Cubao + Primed」）**：
  `static/fonts/CubaoCustom-Regular.woff2`（10KB，CFF）＋ `static/fonts/Primed.woff2`（161KB，TTF），
  `@font-face` 與 `--bc-font-cubao`／`--bc-font-primed` 在 `static/css/bc-fonts.css` 最上方。
  ⚠ **這兩支是 beevrac.fr 的品牌字型，非 OFL／非 Google Fonts**；目前依使用者決定直接沿用，
  日後若取得正式授權檔，只要換掉 `@font-face` 的 `src`（檔名可照舊），引用寫法不用改。
  Cubao 沒有大小寫之分（`"LINE UP"`／`"line up"` 同寬）⇒ 沿用原站 `text-transform: lowercase`
  仍渲染成 all-caps。

## 二、檔案

| 用途 | 檔案 |
|---|---|
| markup | `templates/betweencoffee_delivery/partials/bc_lineup_title.html`（index.html `{% include %}`） |
| 樣式 | `static/css/bc-lineup.css` 尾端 `.bc-lineup-title` 區塊（沿用模組 `--spacing`） |
| 腳本 | `static/js/bc-lineup.js` → `setupTitle()`（`init()` 內另外初始化，與雙卡／字帶無關） |
| 字型 | `static/fonts/{CubaoCustom-Regular,Primed}.woff2`＋`static/css/bc-fonts.css` |

## 三、DOM

```html
<div class="bc-lineup-title" data-bc-lineup-title>
  <p class="bc-lineup-title__over">Featured</p>
  <h2 class="bc-lineup-title__title" data-bc-lineup-title-text>LINE UP</h2>
</div>
```

JS 拆字後 `__title` 內變成（`.line` × 1 行；字列遠比容器寬）：

```html
<h2 class="bc-lineup-title__title" data-bc-lineup-title-text>
  <span class="bc-lineup-title__sr">LINE UP</span>       <!-- 讀屏、視覺隱藏 -->
  <span class="line" aria-hidden="true">                 <!-- 13 份（@1440） -->
    <span class="is-main">LINE UP</span><span>LINE UP</span>…
  </span>
</h2>
```

## 四、CSS 數值（照原站實測，>1024px 固定值／以下 clamp）

| 項目 | 值 | 備註 |
|---|---|---|
| `__over` | Primed 400、50px（手機 35）、`line-height 130%`、`rotate -6deg`、`margin-bottom` 夾在 -30~-15px、`align-self:center`、`z-index:2` | 50px 與 -30px 都是 clamp 的上／下限 ⇒ 1024px 以上等於原站固定值 |
| `__title` | Cubao 400、110px（≤64rem `clamp(75px, 16.6667px+9.1146vw, 110px)`、≤40rem `clamp(50px, 13.0915px+9.4637vw, 110px)`）、`line-height 85%`、`rotate -1deg`、`margin-bottom 30px`、`text-transform: lowercase` | `width:100%`（＝原站軸心在視口正中） |
| `.line` | `display:flex`、`gap clamp(13px, 4.388px+2.2082vw, 27px)`、`-webkit-text-stroke: 2px #fff`（≤64rem → **1px**）、`color: transparent`（`@supports` 包；不支援就退回實心白） | gap 兩條式在 1024px 交會 ⇒ 一條 clamp 即等價 |
| `.is-main` | `color:#fff`（實心） | 每 3 份一份 |
| 根 `.bc-lineup-title` | `overflow:hidden`、`margin: 0 -bleed spacing*40`（bleed＝16 spacing 手機／64 spacing ≥64rem，打平 `.bc-lineup` 左右內距＝全出血）、`pointer-events:none`、`user-select:none` | **不寫 `width`**（寫 100% 負 margin 會失效、大標縮回內容寬） |
| 對齊 | 根 `align-items` 用預設 stretch、`__title` `align-items:center` | 照原站量測：`__title` 寬＝容器寬（旋轉軸心在正中）、`.line` 靠 `align-items:center` 對正中央那份 |
| 減少動態 | `@media (prefers-reduced-motion: reduce)` → `.line{transform:none!important; will-change:auto}` | JS 也不寫位移 |

對照原站（beevrac @1280）：根高 **158.5**（原站 159）、over 頂 → 主字頂 **39px**（原站 41）、
over 底超出主字頂 **41px**（原站 48）、gap 27、stroke 2px、主字寬 399（原站「Sélection」580）。

## 五、JS（`setupTitle`）行為

1. 等 `document.fonts.ready`（字型沒就緒時量到 fallback 寬 → 份數會算錯）再建構；
   不支援 `document.fonts` 就立刻做。
2. 建構：`titleSplitLines()`（原站 13 字斷行規則；「LINE UP」→ 單行）→ 先放一列「量測列」量一份字步距
   （`titleStep()`＝`offsetWidth` + CSS `column-gap`；**不可用 `getBoundingClientRect()`**，
   外層 `rotate(-1deg)` 會讓 bbox 偏寬 ~3px）→ `perSide = ceil(視口寬×2.5 ÷ 步距 ÷ 2)` 向上取 **3 的倍數**（下限 3）
   → 位移量 `titleShift = 最接近一個視口寬的「整數個實心週期（步距×3）」`
   → 若字列寬 < `視口寬 + 2×titleShift` 就把 perSide 再加 3（位移後不露邊）
   → 總份數 `2×perSide+1` → `Math.abs(i - perSide) % 3 === 0` 的份加 `.is-main`（正中央必為實心）。
   實測（2026-12-28）：@1920 → 19 份／7 實心、@1440 → 13／5、@1024 → 13／5、@768 → 13／5、@390 → 13／5。
3. 捲動：原生 `scroll`（passive）→ `requestAnimationFrame` → `translate3d`（值沒變不寫 style）；
   IntersectionObserver（`rootMargin 300px`）進視口才掛 listener、離開就拆。
4. 進度（對應原站 ScrollTrigger `scrub` + `power1.inOut`＝本檔 `titleQuadInOut`）：
   - **單一時間軸（2026-12-30 起）**：`p` 只看「root 底」現在在視口的哪個高度 ——
     由「root 底 → 視口 **95%**」算到「root 底 → 視口 **45%**」（`TITLE_START_VH` / `TITLE_TRAVEL_VH`，
     捲動距離 `= 0.5vh`），`p<0.4` x：`dir·shift → 0`、`0.4~0.6` x=0（停住＝中央實心字對正）、
     `p>0.6` x：`0 → -dir·shift`。
   - 原站的 `n`（「建構當下大標在視口下半？」快照旗標）**已移除**：它會在重新整理／上一頁
     回到頁面（大標已在視口上半）時只跑離場段，看起來就是「動畫幾乎在視口頂端才觸發」
     （2026-12-30 使用者回報）。現在不論從哪裡載入、往下捲或往上捲，映射都一樣。
   - `shift` ＝ `titleShift`（整數個實心週期，≈1 視口寬）⇒ **起、終、hold 三態都是實心字對正中央**
     （原本位移 = `vw`，收尾相位在 @1440 偏 165px；縮短動畫後收尾會停在畫面上，所以改成對正）。
   - `dir`：列索引偶數 -1（左進右出）／奇數 +1（右進左出）。
5. `resize` 150ms debounce → 重建份數與位移量。
6. 減少動態：仍拆字（保留中央實心＋兩側空心外觀），但不寫任何 transform。

## 六、驗證（2026-12-26 初驗；2026-12-28 改動後以 Playwright 重測）

一鍵回歸：`python3 docs/verify/cdp_verify_lineup_title.py`（需 headful Chrome@9222＋Django@8081，
見 `docs/verify/CDP_SETUP.md`；12-26 為 **52/52 PASS**，12-28 改動已同步改腳本為 **58** 項、
但當下 9222 沒開，未重跑——改以 Playwright 逐點量測取代，見下「12-28」列）。
注意：9222 是 headful 傳統滾動條 ⇒ 版面寬用 `document.documentElement.clientWidth`（1440 視窗＝1425），
位移量 `titleShift` 是用 `innerWidth` 算的（≈1 視口寬）。

| 檢查 | @1440×900 | @390×844 |
|---|---|---|
| `data-lineup-title-ready` | 1 | 1 |
| 份數／實心 | 13／5 | 13／5 |
| 字級（title／over）、gap、stroke | 110px／50px、27px、2px | 50px／35px、13px、1px |
| 根寬（全出血）、橫向溢出 | 1440、無 | 390、無 |
| hold 區間中央實心 cx − 視口中線 | **0px** | **0px** |
| 與 `.bc-lineup-band` 距離 | 40px | 39px |
| scrub（p=0／0.2／0.4／0.5／0.6／0.8／1）x | -shift／-721／0／0／0／+719／+shift | 同比例 |
| 减少動態（reduced） | 拆字、`computed transform: none`、中央字 cx 對正 | — |
| console error | 0 | 0 |

換算備忘：`p` 的區間長度 = `0.5·vh`（12-28 起；12-30 起為唯一時間軸），
`scrollY(p) = docTop + bottom − 0.95·vh + p × span`（`bottom = docTop + h − rect.top` ⇒ `docTop + h − 0.95·vh + p×span`）。

**12-28 實測（Playwright，scrollY 掃描）**

| 事件 | @1440×900 | @390×844 |
|---|---|---|
| p=0（bottom 到 0.95vh，開始動） | y≈767（bottom 855） | y≈233（bottom 802） |
| x=0（hold 開始） | y≈947（大標在視口 57–75%） | y≈402（69–81%） |
| p=1（跑完，x=+shift） | y≈1217（bottom 405＝45%vh；大標 27–45%，**仍在畫面內**） | y≈655（bottom 380） |
| 整段捲動距離 | 450px（＝0.5vh） | 422px（＝0.5vh） |
| 改動前捲動距離 | 797px（0.89vh） | ~750px |
| shift | 1275（週期 1274.43） | 582（週期 581.5） |
| 起／終態中央實心偏移 | 0.4px（改動前 165px） | 0.4px |

**12-30 實測（Playwright，@1440×900，移除 `n` 快照旗標後）**

| scrollY | 正常從頁首往下捲：`line` x | 捲到 y=1200 後重新整理：`line` x |
|---|---|---|
| 800 | −1188 | −1188 |
| 900 | −172 | −172 |
| 1000 | 0（置中） | 0（置中） |
| 1100 | +314 | +314 |
| 1200 | +1253 | +1253 |
| 1300 | +1275 | +1275 |

修正前同一情境（重新整理於 y=1200）：y=1200 停在 0、y=1300 仍 0、到 y≈1400 才開始滑出
（＝只剩「快到視口頂端才動」的離場段）。

## 七、地雷

- **根元素不要寫 `width:100%`**：負 margin 全出血會失效（大標縮回 1312px、中央字偏左 64px）。
- **`.line` 不要加 `width:100%` 或 `justify-content:center` 想當然**：原站是靠 `__title{flex-direction:column;
  align-items:center}` 把「比容器寬的字列」水平置中；改成拉伸會讓中央實心字整個偏掉。
- **字型未就緒就建構**：`perSide` 用 fallback 寬算（Cubao 397.88 vs fallback 418.58）→ 份數多算 → 兩側露邊。
- **`-webkit-text-stroke` 的透明字**：一定要包 `@supports`；否則舊環境＝整組變白字。
- **無 JS 時**：`.line` 不存在 ⇒ 只看到實心白的「LINE UP」＋「Featured」（可接受，不會空白）。
  故 `.line` 的 stroke／gap 都只能綁在 `.line`（不要綁到 `__title`）。
- **旋轉造成的垂直裁切**：`-1deg` 讓整列字兩端各抬升約 `0.5×字列寬×sin1°`；外側 `aria-hidden` 副本被裁是
  刻意的（原站同），中央主字不受影響，不要為了這個加高 `overflow`。
- 大標純裝飾（`pointer-events:none`）；真正給讀屏的文字是 JS 產生的 `.bc-lineup-title__sr`。
- **位移量不可直接用 `vw`**：字列是「每 3 份一實心」的週期圖樣，位移 `vw` 會停在非整數週期的相位
  （@1440 收尾時實心字偏 165px）。動畫縮短後收尾會停在畫面內 ⇒ 必須用 `titleShift`（整數個步距×3）。
- **量字寬用 `offsetWidth`**：外層 `rotate(-1deg)` 讓 `getBoundingClientRect()` 的 bbox 偏寬 ~3px，
  位移量會跟著偏（12-28 前是 4.7px 偏移）。
- **改捲動範圍要同步重算文件／腳本**：`TITLE_START_VH` / `TITLE_TRAVEL_VH` 一改，
  §六的 `scrollY(p)` 換算與 `docs/verify/cdp_verify_lineup_title.py` 的 `from/to` 都要跟著改。
- **不要再用「建構當下的位置」當觸發分支**（原站 `n`）：那是 buildTitle 當下的快照，
  重新整理／回上一頁時大標已在視口上半 ⇒ 整段動畫退化成只剩離場（看起來「在頁面頂端才觸發」）。
  觸發一律用「root 底 vs 視口高度」即時換算（12-30 已移除該分支）。
- 已知取捨：`titleShift` 用「≈1 視口寬」⇒ 小視窗（≤1024）字列要夠寬才不露邊，份數會補到 13（原 7）；
  DOM 多幾顆文字 span，可接受。
