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
- 待清：`static/images/deco_template-0*.svg`／`deco_11.svg` 是 deltacafes 參考素材（未入庫、但會被當靜態檔服務），
  確認不再需要後刪除。
