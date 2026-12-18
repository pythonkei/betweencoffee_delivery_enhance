# `/bean/<id>/` 頁尾「推薦其他咖啡豆」展開清單（`.bc-bean-scroll`）

2026-12-17 建立（使用者指示移植 **decathlonyestalgia.com** 的 `.c-footer-list bg-beige`；
配色改**品牌深底**——使用者同日選擇，不用原站米色）。位於 `ftco-footer` 正上方。

## 檔案

| 檔案 | 內容 |
|---|---|
| `static/css/bc-bean-scroll.css` | 版面／字級變數／展開高度 transition／label 淡入／reduced-motion |
| `static/js/bc-bean-scroll.js` | fit-to-width、scroll+rAF 換列、點擊展開、resize 重算 |
| `templates/betweencoffee_delivery/partials/bc_bean_scroll.html` | 標記（`section > ul > li`） |
| `betweencoffee_delivery/views.py` | `BEAN_SCROLL_ROWS = 4`（常數）＋ `Bean.get` 的 `bean_recommends` |
| `templates/betweencoffee_delivery/bean.html` | `?v=20261217k` css/js ＋ 覆寫 `bcc_footer`（include → `block.super`） |

## 資料（`views.Bean`）

- 候選＝`BeanItem.objects.all().order_by("sort_order","id")` **排除本頁**豆；`random.shuffle`
  抽前 `BEAN_SCROLL_ROWS`（4）筆 → 每次載入順序不同（6 顆豆 → 5 候選）。
- 每筆：`{ name, highlight, image: get_index_image(), url: reverse("bean", …) }`（`price` 已於 12-17 移除）。
- 豆照 1263×1263 正方形，`get_index_image()` 空 `image_index` 時退回詳情圖，`object-fit: cover`
  填滿 1:1 框。候選不足 4 筆 → 有幾筆輸出幾筆；0 筆 → 整段不輸出。

## 標記（partial）

```
section.bc-bean-scroll[data-bc-bs]           ← JS 掛載點＋行為根
  ul.bc-bean-scroll__list
    li.bc-bean-scroll__item[data-bc-bs-item] ← 展開狀態加 .is-open
      a.bc-bean-scroll__title[data-bc-bs-title]   href=/bean/<id>/（巨型字）
      div.bc-bean-scroll__content[data-bc-bs-content]  height 由 JS 寫 px
        div.bc-bean-scroll__inner[data-bc-bs-inner]    三欄 grid：1fr auto 1fr
          span.__label「[01]」  a.__media > img（tabindex=-1）  span.__meta
                                               └ __highlight（金）
```

- 第三欄原站是價格；本站改 highlight（`BeanItem.highlight`，金）。2026-12-17 使用者指示移除「200g NT$ xx」價格 → 只剩亮點。
- 原站內層是 `inline-flex justify-between`；本站改 grid `1fr auto 1fr`，中間豆照不受兩側
  文字寬影響、永遠置中。

## CSS 重點（偏好值都在 `.bc-bean-scroll` 的 `--bc-bs-*`）

| 變數/屬性 | ≤1023 | ≥1024 | 備註 |
|---|---|---|---|
| `--bc-bs-fs` 標題基準字級 | 62px | 14vw | 原站 `u-title-100`；只是上限——JS fit-to-width 會覆寫 inline `font-size`（全部列同一值），目標＝容器寬 × `FIT_RATIO` |
| `--bc-bs-lh` | .85 | .85 | 原站 152.32/179.2 |
| `--bc-bs-media` 方形豆照 | 180px | `min(450px, max(180px, calc(50vh − 20px)))` | 原站 `to-lg:w-[180px]`／`lg:w-[450px]`；**隨視窗高縮放**：720 → **340**、768 → 364、900 → 430、≥920 → 450 封頂、下限 180（12-17「照片再大一點」270 → 340；換列後 JS `pin()` 把豆名吸到換列線 ⇒ 照片上緣 ＝ 換列線＋標題高/2＋16） |
| `--bc-bs-content-max` / `-pad` | 848px / 20px | **1100px** / 20px | 原站 `max-w-… px-5`；12-17 加寬 848→1100 讓兩側欄 167→293px 放得下 22px 亮點 |
| `--bc-bs-label-fw` | 700 | 700 | 12-17 使用者「左右兩側文字放大 font weight」：400 → 700（Noto Sans TC 700 已載入） |
| `--bc-bs-label-fs` | 14px | 22px | 原站 `.u-label` 12px；2026-12-17 使用者三度要求放大（11/12 → 13/16 → 14/22）。≤767 右欄僅 ~57px（亮點自動換行，已無價格） |
| `--bc-bs-dur` / `-ease` | **.45s** `cubic-bezier(.46,.03,.52,.96)` | **.45s** `cubic-bezier(.25,.46,.45,.94)` | 原站手機 power2.inOut／桌機 power1.out（0.6s）；12-17 使用者「快一點」→ 0.45s |
| `--bc-bs-fade-delay` | .2s | .2s | label／meta opacity 0 → 1 延遲（原站 .3s，12-17 跟著 dur 縮短） |
| `--bc-bs-space-top` | **96px** | **180px** | 2026-12-17 使用者「這個區塊上下方要增加間距」：手機 56→96、桌機 96→180 |
| `--bc-bs-space-bottom` | **160px** | **280px** | **與 footer 的間距**（原 0 → 96/160 → 96/280；`.ftco-footer` 本身另有 `padding:7em`） |
| 標題字型 | `var(--bc-font-akzidenz)` 500 uppercase | 同 | 本站無原站 condensed 字庫 → fit-to-width 補 |
| 顏色 | 標題白 → 展開／hover 品牌金；**label `[01]` 白**（12-17 使用者改）；highlight 金 | 同 | 透明底（body `bg_4.jpg`）；**豆照 `.bc-bean-scroll__media` 底色也透明**（12-17 移除 `--bc-bg-card` 卡片底） |

- `.bc-bs--js .bc-bean-scroll__content { height: 0; transition: height … }`：**只有** JS 加上
  `.bc-bs--js` 才收合 → 無 JS 時內容全開、連結可點。
- `overflow-x: clip` 保底；`prefers-reduced-motion: reduce` → 所有 transition none。

## JS 行為（無 GSAP）

1. 初始化：`[data-bc-bs]` → `items/titles/contents/inners` → 加 `.bc-bs--js` →
   `fitTitles()` → 綁事件 → **立刻開第一列**（原站 delayedCall 3 秒；本站直接開避免 CLS）。
2. `fitTitles()`：清掉 inline `font-size` → 每列用 `Range.selectNodeContents(title).getBoundingClientRect().width`
   量文字寬（**不能用 `scrollWidth`**：`text-align:center` 的溢出不會計入）→ 目標寬＝`容器寬 × FIT_RATIO`
   （JS 常數：桌機 **0.56**／手機 **0.68**；12-17 使用者「咖啡豆名稱縮小」1 → 0.80 → 0.68 → 0.56）
   → 取最大超出倍率 → `floor(基準字級 / 倍率) - 1`，全部列套同一 px 字級。
3. `activate(i, instant)`：一次只有一列 `.is-open`；open 寫 `__inner.offsetHeight`、
   close 寫 `0`（inline `height`），動畫交給 CSS transition；`instant` 時暫關 transition。
4. **全尺寸（含手機 ≤767）** `scroll` + rAF 節流 → `update(dir)`：取「標題盒中心 ≤ 換列線」的最後一列。
   - 換列線 `settleY()` ＝ **整塊（豆名＋展開區）在整個視窗垂直置中**的標題中心：
     `(innerHeight − (標題高 ＋ 展開高)) / 2 + 標題高 / 2`，夾在「標題上緣 ≥ `topSafe()`
     （＝`.bc-top-blur` 高 ＋ 12px：桌機 144＋12＝**156**／手機 112＋12＝**124**）」～
     「照片下緣不出視窗（`SETTLE_PAD` 8）」。
     12-17 沿革：`TRIGGER_RATIO 0.50`（→「偏中間、太低」）→ 在安全區（156～視窗底）置中
     （標題中心 280，→「還是有點低」）→ **改成對整個視窗置中**（720 高被 `TOP_SAFE`
     夾住：標題上緣 156、中心 184）。
   - **下捲**（預設）：名稱中心捲到換列線就換列（用當下的 `center` 判斷，不扣展開高）。
   - **`pin()` 補償捲動**（12-17 新增）：換列時上方收合的展開高會把新列整列往上拉 →
     每 frame 讀新列標題 `getBoundingClientRect().top`、`window.scrollBy(0, −d)` 補回來。
     落點＝**吸附到換列線**（`pinFrom` → `pinAnchor = 換列線 − 標題高/2`，easeOutCubic 走
     `PIN_MS 520`）而不是「觸發瞬間的位置」：滑鼠滾輪一步 ~100px 時觸發位置可能比線高
     100px，舊寫法落點會隨步幅亂跑 → 現在慢捲／快捲都收在同一位置（CDP 量測 tt 皆 156）。
     沒有這段補償，落點只能是「觸發位置 − 展開高」→ 720 高時照片必須 ≤140px（使用者：
     照片太小）。上捲換列時新列在舊列上方、收合在下方 ⇒ 位移 0，但同樣會被吸到線（略往下）。
   - **上捲**：門檻再 `+ max(標題高 − 16px, 標題高 × 0.5)`（遲滯；手機標題只 ~19px，
     單用 −16 只剩 3px 會在落點附近抖）；**方向夾住**（下捲只往後換、上捲只往前換）
     → 換完列後落點附近 ±8px 抖動不會來回跳（CDP 驗證 `JS_JITTER`）。
   - 用標題盒而非列中心：展開會撐高列、列中心下移 → 同列會反覆開關；標題盒尺寸不隨展開改變。
   - 回捲可重新開前面的列（原站 `data-scroll-repeat`）。
5. 手機（≤767）：**同 4 吃捲動換列**（2026-12-18 使用者「在手機版上，整個區域捲動效果
   沒作用」→ 解除原站 `isMobile` 限制；只差 `FIT_RATIO_MOBILE` 0.68、`topSafe()` 124、
   上捲遲滯下限半個標題高）。點標題展開的行為兩種尺寸都保留。
6. 點標題：**未展開 → `preventDefault()` + 展開**（第一次點只開不跳頁，同原站）；已展開 → 照 `href` 前進。
   豆照本身也是 `/bean/<id>/` 連結（`tabindex="-1"` 避免重複 Tab 停點）。
7. `resize`（100ms debounce，同原站 0.1s）→ 重算斷點 → `refresh()`（fitTitles ＋ 重寫展開列高度）。
   `document.fonts.ready` 後也 `refresh()`（字型換上後字寬會變）。
8. `aria-expanded` 由 JS 設在標題連結（初始無此屬性）。

## 地雷（踩過）

- **全域 `a { transition: .3s all }`**（`style.css` 端）：`.bc-bean-scroll__media` 是 `<a>`，斷點切換時
  寬度會被補間（450→180 量到 250）→ JS 量到中間高度把展開高度寫錯（例：inline 452px 但實際 482px）。
  本檔已寫 `transition: none`，**不可移除**。
- **`offsetHeight` 量測時機**：動畫其間量到的不是終值；`instant` 參數（initial／resize／字型載入）
  一定用 `transition: none` → 設高度 → `void offsetHeight` 強制 reflow → 還原。
- **dev server `--noreload`**：Django 4.1 cached template loader 不重讀樣板 → 改 `bean.html` 或
  partial 後**要重啟 server**。
- 版號：改 css/js 一定要升 `?v=`（WhiteNoise 快取 1 年），現為 `20261217p`。
- **`--bc-bs-media` 會隨視窗高變**（`calc(50vh - 20px)`）→ 驗證腳本的豆照寬／展開高不能寫死
  450／482，要用公式（720 高 → 340／372）；改公式常數時要一起看（CSS 的 20、JS 的
  `TOP_SAFE 156`／`PIN_MS 520`／置中算式）。
  **照片大小 ↔ 換列線的關係**：有 `pin()` 吸附時照片 = 50vh−20、換列線由置中算式決定，
  照片再大也只是把整塊往上推（上緣被 `TOP_SAFE` 夾住）；若把補償拿掉，720 高時照片就必須
  ≤140px 才不會被推到 `.bc-top-blur` 底下。
- **`FIT_RATIO` 分桌機／手機**（桌機 0.56、手機 0.68）：桌機 1280 寬 → 67px，手機 390 寬 → 22px。
  0.56 套到手機只剩 18px 太小，所以 `FIT_RATIO_MOBILE` 維持 0.68。
- **`pin()` 與驗證腳本的捲動方式**：`JS_SCROLL`／`JS_JITTER` 一律用相對 `window.scrollBy`，
  不可改回絕對 `window.scrollTo(0, y)` —— 補償捲動會跟絕對定位打架，量到的落點會失真。
  換列後要等 `700ms`（transition 0.45s ＋ pin 520ms）再量落點。
- 新增檔要跟引用它的 `bean.html` **同一次 commit**（曾漏檔 → 正式站 404）。

## 驗證（2026-12-17，Playwright @8081 + Django check）

- 1280×720：4 列、只有 1 列 `.is-open`、標題字級統一 **67px**（`FIT_RATIO` 0.56；每次隨機抽到的
  最長名不同 → 字級會變；實測最長名文字寬 674 / 容器 1225 ＝ 55%，不溢出；原 0.68 時 81px／67%）、
  `__media` **340**（`min(450px, max(180px, 50vh−20px))`）、`__inner` **1100**、展開高 **372**、`overflowX` 0。
  兩側文字：左 `[01]` **22px / 700**（53px，字色白 `rgba(255,255,255,.9)`）、右亮點 **22px / 700**
  （最長 212px ≤ 欄寬 ~448px，不換行）；
  **已無價格列**；豆照無底色（`background-color: transparent`）；高度動畫 `.45s`、淡入延遲 `.2s`（12-17 快一點）。
  （12-17 縮小沿革：標題 122px(99%) → 96(79%) → 81(67%) → 67(55%)；豆照 140 → 270 → 340；
  兩側 12/11 → 16/13 → 22/14px。）
- 其他尺寸：1024×768 → `__inner` 984、豆照 364、展開 396；1280×900 → `__inner` 1100、豆照 430、
  展開 462（亮點 189~212 ≤ 兩側欄）——皆 `sw == cw` 無橫向溢出。
- 捲動（`docs/verify/cdp_verify_bean_scroll.py`，**PASS 50 / FAIL 0**；12-18 追加手機項後 **PASS 60 / FAIL 0**）：openIdx 0→1→2→3 單調切換
  （下捲 3 次切換、無震盪），上捲 3→2→1→0；下捲**換列當下標題中心 172/181/181、換完釘在 184**
  （MutationObserver 抓 `.is-open` 剛加上、transition progress 0 的瞬間；60ms 輪詢會被動畫污染）；
  換列穩定後標題上緣 **156**（＝`TOP_SAFE` 夾住、離 `.bc-top-blur` 144px 有 12px）、標題中心 184、
  內容 212~213 → **584~585**（≤720）⇒ 整塊 156~585、中心 370 ≈ 視窗中心 360、下方留白 135；
  上捲 tc 皆 184、cb 585（吸附到線後與下捲同一落點）；落點 **±8px 抖動 openIdx 不變**
  （`JS_JITTER`，hit=1792 為補償後的實際位置）。
  探測掃描一律 **16px 細步**（`JS_SCROLL` 與 `JS_JITTER`）：相鄰兩次換列只差 ~`titleH`（< 69px）。
- 換列線可調：`bc-bean-scroll.js` 的 `topSafe()`（桌機 156＝模糊帶 144＋12、手機 124＝112＋12）、
  `SETTLE_PAD` 8、`HYSTERESIS` 16、`PIN_MS` 520；
  720 高時已被 `TOP_SAFE` 夾住（標題上緣 156 = 模糊帶下緣 + 12）→ 想再往上只能降 `TOP_SAFE`
  （會貼到 `.bc-top-blur`）；高視窗（≥900）是「整塊置中」，想偏上就改置中算式係數。
- 點擊：未展開標題 click → URL 不變、該列展開（aria-expanded true）；已展開再 click → 前往
  `/bean/<id>/`。`/bean/2/` 清單不含 Rwanda（排除本頁正確）。
- 390×844（2026-12-18 起手機也捲動換列）：字級統一 **22px**（`FIT_RATIO_MOBILE` 0.68）、
  兩側文字 14px、`__media` 180、展開高 204；捲動換列 openIdx 0→3 單調（同桌機）、
  換列落點 **tt 310 / tc 320、內容 329~534**（整塊 310~534、中心 422 ≈ 視窗中心 422；
  手機 `.bc-top-blur` 112 → `topSafe()` 124，未被模糊帶蓋住）、上捲遞減回 0、±8px 不抖、
  點擊可展開、`overflowX` 0、無 console error。
  驗證腳本 `cdp_verify_bean_scroll.py` **PASS 60 / FAIL 0**（2026-12-18 重跑）。
- 隨機性：兩次載入順序不同。
- 桌機字級斷言（12-18 改）：原本寫死 `fs <= 72`，但 4 個豆名是**隨機**抽的 → 抽到的都短時
  文字寬 ≤ `0.56 × 容器寬`，`fitTitles()` 不縮字、維持基準 81px（曾誤判 FAIL）→ 改斷言
  `max(text_w) / title_w <= 0.56`（實際 674/1225 = 0.55，67px）。
