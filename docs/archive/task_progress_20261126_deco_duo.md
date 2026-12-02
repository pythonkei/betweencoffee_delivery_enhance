# about 頁兩格 Rive 咖啡液 — `.bc-deco-duo` 放大版（2026-11-26 封存）

主要檔案：`templates/betweencoffee_delivery/partials/bc_brand_stage.html`（`#bc-deco-liquid-key{, -milk}` 濾鏡＋`[data-bc-deco]` 兩格）、
`static/css/bc-brand-stage.css`（`.bc-deco-duo`／`[data-bc-deco]` 選擇器）、`static/js/bc-deco-rive.js`（未改）、
`scripts/bake_deco_flat_png.py`（fallback 烘焙）。

## 2026-11-25（第五次指示：平塗版）

- 指示（第五次）：第 3 款 Long（`cheio`）「**連 crema 那條較亮的頂面也去掉**」；
  兩款「**啡色與淺啡液體被分割了，啡色液體部份要填滿**」；第 6 款 Pingado 仍要**白奶泡**。
- 量測（cheio 中央垂直線）：奶白杯口 → crema `rgb(87,56,43)` → 咖啡液 `rgb(62,34,25)` → 杯底奶白
  ⇒「分割」是**色階差 + 杯口／杯身細線**，不是破洞。
- 作法（partial 內兩組濾鏡，result 名各加 `c-`／`m-` 前綴，同名會整張變透明）：
  · 遮罩＝**「暗」AND「帶紅」**（`clamp(1.8−4×luma)` × `5×(R−B)`，`feComposite k1=1`）⇒ 中性描邊自動出局。
  · 取原圖 alpha →`feFuncA discrete 0/1` 硬切 →**`feColorMatrix` 把 RGB 一律壓成 `rgb(62,34,25)`**
    （alpha 照舊）⇒ 整塊只剩一個啡色，**crema 亮面與杯底亮線一起消失**。
  · Pingado 再加「亮」AND「中性」（`luma` × `0.5−5×(R−B)`）奶泡 mask → 純白、`dilate 1` 蓋交界縫
    → 兩層 `feMerge`（白在上）。
  · ❌ 不可用：`feFlood`＋`in`（canvas 上會填滿整塊濾鏡區域）、對整體輪廓做 `feGaussianBlur`。
- fallback：新 `scripts/bake_deco_flat_png.py` 把 `_deco_{cheio,pingado}_static.png` 預先烘焙成同樣平塗
  （closing 補縫＋奶泡 dilate，`?v=20261125c`）；**濾鏡只套 canvas**——240→57px 縮圖會在奶泡／咖啡交界
  混出中間色而露黑縫。
- 版號：`bc-brand-stage.css?v=20261126a`（about＋index）、`bc-deco-rive.js?v=20261125f`、fallback PNG `?v=20261126a`。
- 實測：1440（57px）／390（64px）兩格 `ready=1`、`loops` 遞增、cheio 純啡無接縫、pingado 啡＋白奶泡無縫、
  `overflowX=0`、console 0 error；reduced-motion 走烘焙 PNG（同樣乾淨）；首頁 hero `.is-deco` 是
  `<picture>`＋APNG、不含 `.bc-deco__canvas`／`__fallback`，不受影響；check／black／flake8 OK。
  ⚠ 改 partial 後要重啟 runserver；⚠ 單獨看一格不能用 `visibility:hidden`（子元素自己寫了
  `visibility:visible`，會蓋過父層 → 兩張 canvas 疊住，會被誤判成「濾鏡失效」）。


#### 2026-11-26 第二次（使用者指示：搬成左右 50% 放大版＋邊緣像素化黑縫）

- 版面：兩格從社群列 `.social-item.is-deco` 搬到 `.bc-deco-duo`（`1fr 1fr`、`column-gap u-16`、`margin-top u-64`），
  每格 `height:clamp(180px,30vw,480px)`（≤767px 改 `clamp(140px,46vw,260px)`）＋`overflow:hidden`；
  社群列只剩 3 個連結。JS 不動（本來就 `querySelectorAll('[data-bc-deco]')`），CSS 選擇器全改成容器屬性 `[data-bc-deco]`。
- 像素化的真正原因＝**放大 1.5 倍把來源細節拉開**，不是 backing store 不足：`bc-deco-rive.js` 的
  `resizeDrawingSurfaceToCanvas()` 取的是 `getBoundingClientRect()`（**已含** `transform:scale(1.5)`）再乘 dpr，
  實測 1440：layout 432 → rect 648 → backing 648（1:1，無再放大）；390：rect 256.1 → backing 256×269（1:1）。
- 黑縫／黑帶成因（三道，全部在遮罩端補）：
  · crema 頂面、杯身接縫的深色描邊只有 1~3px 且**中性**（R−B .016）→ 判不成咖啡液 ⇒ 遮罩 closing radius 3
    （`feMorphology` dilate→erode，形狀不變只補細縫）後消失；Rive 播放抗鋸齒造成的週期性 1px 橫線同時解決。
  · Pingado 奶泡「中性」判定太嚴（舊 `−5R+5B+0.5` 等於要求 B ≥ R，白像素 R 稍大就被判掉）→ 改 `+0.8`
    （R−B ≤ 15/255 都算中性），並把咖啡遮罩改成「(咖啡 ∪ 奶泡) 的 closing 3px」跨過交界那條描邊。
  · 奶泡 `dilate` 1→3px；成品末端 `feGaussianBlur 0.6`（只做抗鋸齒，遮罩端仍硬切）。
- 實測（696×433／390 寬 360×180 截圖逐列掃描）：cheio 中央欄 `rgb(62,34,25)` 連續、**內部 0 條暗線**；
  pingado 白 63–156 → 4px 過渡 → 啡 161–364、**無 `207,207,206` 灰帶、無黑線**；`overflowX=0`（390=390）、
  console 0 error、reduced-motion 走烘焙 PNG（`filter:none`）、首頁無 `[data-bc-deco]` 不受影響；check OK。
- ⚠ 換 partial 的濾鏡／版面後**必須重啟 runserver**（`--noreload` 不吃新模板），否則量到的是舊濾鏡 → 會誤判「改了沒效」。

#### 2026-11-26 第三次（使用者指示：「`_deco_pingado_static.png` 和 `_deco_cheio_static.png` 2 個動畫 reduce 30%」）

- 只改**佈局盒倍率**：`height:150%` → **`height:105%`**（`150% × 0.7`）。grid 高度 `clamp()`、`margin-top u-64`
  與所有 `--bc-deco-xform` 都不動 —— 該變數是**元素自身尺寸的百分比**，盒縮 30% 位移就等比縮 30%，
  液體仍停在格內正中（不用重算 translate，也沒有 `scale()` 的濾鏡點陣化問題）。
- 實測（`.bc-deco-duo` 元素截圖逐像素掃 bbox，背景 `#0e0e0e` 差值 >12 判定）：
  1280 `cheio` 222×310 → **158×217**（h 比值 .700）、`pingado` 213×272 → **153×192**（.706）；
  1440 每格 432px⇒canvas 454px、cheio 176×246（原 247×344）；390 canvas 188px、fallback 徑 cheio 73×101／pingado 69×88。
- 邊緣：`feGaussianBlur` 仍 1px（絕對 CSS px），盒變小後相對柔度略增 → 過渡 4px、無鋸齒、無像素塊；
  顏色仍為平塗 `rgb(62,34,25)`＋純白奶泡。
- 中心偏移量測：單張截圖 cx 可能偏 3~14px＝Rive「Timeline hover」液面左右擺動，非定位錯誤
  （同尺寸連拍兩張 cx 71.5 → 88.0）；不要為此動 translate。
- 版號：`bc-brand-stage.css?v=20261126c`（about＋index）；PNG／JS 版號不用動。
- `manage.py check` 0 issue、390 `overflowX=0`、console 0 error、fallback（無 WebGL 徑）尺寸與 canvas 一致。

#### 2026-11-26 第四次（使用者指示：「reduce 20% again」）

- 同一條倍率再乘 0.8：`height:105%` → **`height:84%`**（累計 `150% × 0.7 × 0.8 = 56%`）。其餘（grid 高度、
  `margin-top`、`--bc-deco-xform`、`feGaussianBlur 1`）全部不動 —— 位移是元素自身尺寸百分比，會自動等比縮。
- 實測（同法掃 bbox）：1280 `cheio` 158×217 → **126×174**（.797/.802）、`pingado` 153×192 → **124×156**
  （.810/.813）；對照最初 150% 版 222×310／213×272 ⇒ 累計 .57/.56。
  390 每格 171×179 ⇒ canvas **150.7px**（原 188.4）、液體 cheio 60×83／pingado 64×76（含 hover 擺動），
  cx 85.5 vs 格中 86.0 ⇒ 置中、左右留白各約 106px、無裁切。
- fallback（無 WebGL 徑，1280）：cheio 124×172、pingado 118×151，cx 309.5 vs 格中 309.0 ⇒ 與 canvas 徑一致；
  `feGaussianBlur 1px` 在更小的盒上仍只造成約 2~4px 過渡，無鋸齒、無黑邊。
- 構圖副作用（已知、可接受）：`--bc-deco-xform` 的 ±3.733% 水平位移隨盒縮小 ⇒ 兩杯向中間靠攏約 11px
  （原 21px），視覺上「外擴」感變弱；若要維持原外擴距離，得把 xform 改成 px 或等比重算，非本次需求。
- 版號：`bc-brand-stage.css?v=20261126d`（about＋index）；`manage.py check` 0 issue、390 `overflowX=0`、console 0 error。

- 待清：`static/images/deco_template-0*.svg`／`deco_11.svg` 是 deltacafes 參考素材（未入庫、但會被當靜態檔服務），
  確認不再需要後刪除。

#### 2026-11-26 第五次（使用者指示：「`_deco_pingado_static.png` 和 `_deco_cheio_static.png` 2 個動畫邊緣像素化」）

- 先分徑量測（`.bc-deco-duo` 元素截圖、逐像素掃 bbox／邊緣 ramp）：
  · **canvas 徑（Rive＋CSS 濾鏡）沒有鋸齒**：1280 下邊緣過渡約 4px（`feGaussianBlur 1` ＋遮罩門檻），
    DPR2 亦平滑；Rive `resizeDrawingSurfaceToCanvas()`（`rive.js:6543-6549`）本來就吃
    `window.devicePixelRatio`，DPR2 時 backing store = 645×645（＝裝置像素 1:1），不是被放大。
  · **fallback PNG 才是病灶**：兩張都是 raw 480px→遮罩也在 480px「同格硬切」＋末端 0.6px 模糊
    ⇒ 邊界只能落在整數像素（`_deco_cheio_static.png` 內容僅 188×260），1:1 就是一階一階；
    Retina 上 480→806 再放大更明顯。
  ⇒ 修正對象＝**PNG 烘焙流程**，CSS／JS（含濾鏡、`height:84%`）全部不動，避免破壞已調好的 canvas 徑。
- `scripts/bake_deco_flat_png.py` 重寫：
  · raw 改 **2016px**（Playwright `deviceScaleFactor: 5`、viewport 1920 ⇒ canvas CSS 403.19），
    同頁連拍 5 張取 medoid，避開「Timeline hover」0.3s 微動。
  · 遮罩仍在 raw 解析度求：`ImageMath.unsafe_eval` ＋ 256 階 LUT 取代逐像素迴圈（判斷條件等值已驗證：
    向量化 36910px ＝ 參考實作 36910px），2016² 從 ~20s 降到 <1s。
  · closing／奶泡 dilate 半徑依 `REF_CANVAS=480` 等比換算（3px → 13px），並改用 radius 次 `MaxFilter(3)`
    疊代（方形膨脹等價，2016² 上 5.5s → 3.7s）。
  · **遮罩 LANCZOS 降到 1024 之後才上色**（每 1 個輸出像素平均 2×2 個遮罩樣本）＝真正的次像素抗鋸齒；
    末端 `EDGE_BLUR 0.6 → 0.5`（改為「輸出解析度」上的值，1024 上 0.5px ≈ 顯示 0.16 CSS px）。
- 實測：cheio 188×260@480 → **399×550@1024**（比值 1.000／0.997，構圖與 Rive 一致）、pingado 379×484；
  alpha 中間值像素 2927 → **8134**（cheio）、2659 → **7444**（pingado）；2× 最近鄰放大無階梯。
- 頁面驗證（`prefers-reduced-motion` 走 fallback）：DPR1／DPR2 皆平滑；390（DPR2）兩杯含白奶泡邊緣無鋸齒、
  `overflowX=0`、console 0 error。canvas 徑回歸：`data-bc-deco-ready=1`、fallback `display:none`、backing 322px、0 error。
- 版號：PNG `?v=20261126a → 20261126e`（`<img width/height>` 一併 480 → 1024）；`bc-brand-stage.css?v=20261126d` 不變。

#### 2026-11-26 第六次（使用者追問「縮小能修好嗎」→ 判定問題在遮罩端，非倍率）

- 結論先行：**縮小無效**。抖動幅度固定在 1 個裝置像素，縮小只讓每階佔比變大。
- 真因：三條濾鏡都用 `feFuncA type="discrete" tableValues="0 1"` 做遮罩硬切
  ⇒ 輪廓只能落在整數裝置像素，必然出現階梯。

#### 2026-11-26 第七次（本次：0/1 硬遮罩 → 軟邊遮罩）

- 改法（只動 canvas 徑濾鏡，版面／倍率／`--bc-deco-xform` 全不動）：
  · 三條 `feFuncA discrete` → identity（來源 alpha 不再量化）。
  · 遮罩端 `feGaussianBlur` ＋ `feFuncA type="linear" slope=3 intercept=-1`，再 `feComposite operator="in"`
    套回平塗色。slope 3 ⇒ alpha 0.5 固定在「原遮罩邊界」，補縫量與修改前一致、形狀不縮。
  · cheio／cheio 咖啡：blur 1.5；**pingado 奶泡：blur 4**。
    ⚠ 奶泡 mask（`m-milk-d`）是 `feMorphology dilate radius=3` 的**方形**結構元素 → 對角邊界本身是
    3px 階梯幾何，1.5／2.5 抹不平（8× 放大仍見 3~4px 階梯），故拉到 4。
  · 首次調參紀錄：1.5/slope3 → 2.5/slope2 → **4/slope3**（slope 2 會讓整體略擴，slope 3 才對齊原邊界）。
- `scripts/bake_deco_flat_png.py`：`EDGE_BLUR 0.5 → 2.0` 重烘（alpha 0→255 過渡 9.1px@1024），
  PNG 版號 `?v=20261126e → f`。
- 實測：
  · DPR1：cheio 邊緣 ramp **3.49px**（修改前≈0，硬邊）、液體內部 `rgb(62,34,25)` 連續無暗帶、
    bbox 264..384 × 516..683 與修改前（264..383 × 516..683）一致 ⇒ 沒有縮形。
  · DPR2（backing 645×645 對 323 CSS px，DPR 本來就正確）：8× 等效放大只剩 1px 斜線階梯，1× 不可見。
  · reduced-motion 徑：`canvas visibility:hidden`、fallback 顯示且吃到 `?v=20261126f`，邊緣柔和平滑、無黑邊。
  · `manage.py check` 0 issue、console 0 error（僅既有 2 個無關 warn）。
- 範圍：首頁用 `partials/bc_brand_stage_hero.html`（hero 變體），本次未動 → 只影響 about 頁。
- ⚠ 不可「只」對成品 blur 當抗鋸齒：階梯位置已被 discrete 決定，事後糊掉＝模糊的階梯。必須軟化遮罩本身。

#### 2026-11-26 第八次（使用者：「PNG 用線上工具修好了，但動畫播放時邊緣模糊，why？」）

- 前提釐清：`_deco_*_static.png` 只是 **fallback**（reduced-motion 或 Rive 載入失敗才顯示）；
  動畫永遠走 `canvas` ＋ `filter:url(#bc-deco-liquid-key[-milk])` ⇒ 換 PNG **不可能**影響動畫外觀。
  使用者拿「銳利的 PNG（edge ramp 3px@1024 ≈ 1 CSS px）」跟「柔過的 canvas（ramp 3~4px）」對比，落差就跑出來了。
- 量測現況（DPR1、1280，10–90% 亮度 ramp）：cheio 左緣 **3px**、奶泡上緣 **4px**；液體寬僅 124px ⇒ 邊緣佔 2~3%。
- 劑量來源（第七輪為了消階梯而「以柔換平滑」）：
  · 末端 `feGaussianBlur stdDeviation=1`：純發霧、不參與遮罩成形 ⇒ 對鋸齒零貢獻，只讓邊緣變糊。
  · 奶泡 `dilate radius=3`：方形結構元素半徑愈大，斜向階梯幾何愈長（r3 ≈ 4.2px 對角）⇒ 只能靠 blur 4 硬蓋。
- 第八次改法（只動濾鏡數值）：
  · 咖啡（Long ＋ milk 內咖啡）：mask blur 1.5→**1.1**、slope 3→**3.6**、末端 1→**0.4**
  · 奶泡：`dilate radius 3→1.5`、blur 4→**3**、slope 3→**5**、末端 1→**0.4**
    （0.5 alpha 仍落在 dilate 後邊界 ⇒ 補縫量只隨 radius 變；radius 1.5 下 closing 3px 仍跨得過描邊）
- 實測：
  · DPR1：cheio 左緣 ramp **3px → 1px**、奶泡上緣 **4px → 1px**；8× 放大（NEAREST）邊緣連續、無階梯、無霧邊。
  · 形狀：cheio bbox 124×173 → **125×172**（±1px anti-alias 級差異，無縮形/外擴）。
  · 黑縫回歸檢查：兩杯「液體包夾中亮度 <30 的像素」= **0**；奶泡／咖啡交界最低亮度 41（＝咖啡色）。
  · DPR2（backing 645 對 323 CSS）：ramp 3 裝置 px ＝ 1.5 CSS px，4× 裝置放大仍平滑。
  · reduced-motion：canvas `visibility:hidden`、fallback 顯示且吃到 `?v=20261126g`（PNG 已換 → 版號 f→g）。
  · `manage.py check` 0 issue、console 0 error。
- ⚠ 奶泡階梯的正解是縮 `dilate radius`，不是加大 blur（blur 只會把階梯糊掉，同時把輪廓一起糊掉）。
- ⚠ `resizeDrawingSurfaceToCanvas()` 只在初始化／`resize` 事件跑：把視窗拖到不同 DPR 的螢幕不會重算
  （用 DevTools 改 deviceScaleFactor 也會看到 backing 停在 322；dispatch `resize` 或重載即回到 645）。
  這是既有行為，別誤判成「濾鏡把邊緣弄糊」。
- ⚠ fallback PNG 已改由使用者用線上工具製作 ⇒ **不要再執行 `bake_deco_flat_png.py`**（會覆蓋）。
