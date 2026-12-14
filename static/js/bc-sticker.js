/* ============================================================================
   bc-sticker.js — 首頁「可撕貼紙」互動（2026-12-14 使用者指示）
   ----------------------------------------------------------------------------
   需求原文：「使用 https://www.cravburgers.shop/ 內 .sticker-container 相同設計
             動畫效果，整合到現有 index.html 中，置於 .bc-deco-duo 內，咖啡杯動畫
             z-index 低一層，位置在咖啡杯右上角處」
             第二版：「我要 100% 一模一樣，也要使用他們的圖片」

   掛載：partials/bc_sticker.html（由 partials/bc_deco_duo.html 條件式 include）
   樣式：static/css/bc-sticker.css（撕紙幾何、濾鏡參數、座標系說明都在那份檔頭）
   素材：static/images/deco_sticker.png（＝原站 /img/burgerselfie.png）
         static/images/deco_sticker_burger.webp（＝原站 /img-webp/burger.webp）
         static/images/deco_sticker_boy.png（＝原站 /img/burger-boy.png）

   2026-12-14 第三版：同一個 partial 在首頁掛了 3 個實例（sticker_key＝duo／text／boy），
   本檔以 querySelectorAll('[data-bc-sticker]') 逐個初始化 ⇒ 不需改結構；
   唯一差異是原站 PeelSticker 的 triggers 可傳入（只有 burger-boy 那張原站給了
   ['-0% 50%','50% 50%']）⇒ 從根元素的 data-bc-sticker-start／-end 讀（單位＝%），
   沒給就沿用預設 -120% ／ 30%。

   ◎ 原站 PeelSticker（Next.js bundle）→ 本檔逐條對譯
     ① 撕紙進度
        原站：gsap.timeline({scrollTrigger:{trigger: 外層 wrapper,
              start:'-120% 50%', end:'30% 50%', scrub:1}})
              → tl.to({peel:1},{peel:0, ease:'none', onUpdate: 寫 --peel-amount})
        本檔：同一條公式，不引入 GSAP：
                start_scrollY = triggerTop + START_RATIO × h − vh/2
                end_scrollY   = triggerTop + END_RATIO   × h − vh/2
                peel = 1 − clamp((scrollY − start) / (end − start))
              （START_RATIO／END_RATIO 預設 -1.2／0.3，可被 data-bc-sticker-start／-end 覆寫）
              （'X% Y%' ＝ trigger 內 X% 那條線對到視口 Y%；50% 就是視口中線。）
              scrub:1 的追趕感＝一階落後濾波（時間常數 0.45s，見 SCRUB_TAU），
              rAF 只在還沒收斂時排隊，靜止即停（不長駐迴圈）。
              trigger 是「貼紙自己的盒子」（原站 w-[15vw] 那層），不是 artboard。
     ② 游標打光
        原站：.sticker-container 上監聽 mousemove，
              rect = container.getBoundingClientRect()
              pointLight        ← (clientX − rect.left, clientY − rect.top)
              pointLightFlipped ← 同上但 y = rect.height − y
              （peel-direction 恰為 180deg 時把 flipped 光源移到 −1000 關掉）
        本檔：一模一樣（座標系＝ container 自身盒子）。
     ③ 降級
        原站：(pointer: coarse) 或 Safari（非 Chrome／Android 的 WebKit）
              ⇒ 外層加 `simple-effects`（CSS 關掉 3 組 SVG 濾鏡、只留一層 drop-shadow），
                且不掛 mousemove。本檔同名邏輯，class 叫 .bc-sticker--flat。
        prefers-reduced-motion ⇒ peel 固定 0（靜態貼平、不跑 rAF）。
   ============================================================================ */
(function () {
  'use strict';

  var ROOT_SEL = '[data-bc-sticker]';
  var START_RATIO = -1.2;    // 原站 start: '-120% 50%'
  var END_RATIO = 0.3;       // 原站 end:   '30% 50%'
  var SCRUB_TAU = 450;       // scrub:1 的追趕時間常數（ms）
  var EPS = 0.0015;          // 收斂門檻（到這裡就直接寫目標值並停 rAF）

  function Sticker(root) {
    this.root = root;                                     // 外層 wrapper（trigger）
    this.container = root.querySelector('[data-bc-sticker-peel]');
    this.light = root.querySelector('[data-bc-sticker-light]');
    this.lightFlip = root.querySelector('[data-bc-sticker-light-flip]');
    // 原站 triggers 可逐實例傳入（%）：data-bc-sticker-start／-end；缺省＝原站預設 -120%／30%
    var s = parseFloat(root.getAttribute('data-bc-sticker-start'));
    var e = parseFloat(root.getAttribute('data-bc-sticker-end'));
    this.startRatio = isFinite(s) ? s / 100 : START_RATIO;
    this.endRatio = isFinite(e) ? e / 100 : END_RATIO;
    this.peel = 1;
    this.target = 1;
    this.range = null;
    this.raf = null;
    this.last = 0;
    this.reduced = !!(window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    this.coarse = !!(window.matchMedia &&
      window.matchMedia('(pointer: coarse)').matches);
    // 原站同一條判斷：Safari（排除 Chrome／Android 的 WebKit）走 simple-effects
    this.safari = /^((?!chrome|android).)*safari/i.test(navigator.userAgent);
  }

  Sticker.prototype.scrollY = function () {
    return window.pageYOffset || document.documentElement.scrollTop || 0;
  };

  Sticker.prototype.apply = function (v) {
    this.peel = v;
    if (this.container) this.container.style.setProperty('--peel-amount', v.toFixed(4));
  };

  /* ScrollTrigger 的 start／end 換算成文件座標 */
  Sticker.prototype.measure = function () {
    var rect = this.root.getBoundingClientRect();
    var vh = window.innerHeight || document.documentElement.clientHeight;
    var h = rect.height || 1;
    var top = rect.top + this.scrollY();
    this.range = {
      start: top + this.startRatio * h - vh / 2,
      end: top + this.endRatio * h - vh / 2
    };
  };

  Sticker.prototype.update = function () {
    if (!this.range) this.measure();
    var span = this.range.end - this.range.start;
    var p = span ? (this.scrollY() - this.range.start) / span : 1;
    if (p < 0) p = 0;
    else if (p > 1) p = 1;
    this.target = 1 - p;                 // 1＝還沒貼上、0＝完全貼平
  };

  Sticker.prototype.tick = function (now) {
    var dt = this.last ? Math.min(now - this.last, 100) : 16.7;
    this.last = now;
    this.measure();                      // 版面會因圖片／字型載入位移 ⇒ 每幀重算
    this.update();
    var d = this.target - this.peel;
    if (Math.abs(d) < EPS) {
      this.apply(this.target);
      this.raf = null;
      this.last = 0;
      return;
    }
    var k = 1 - Math.exp(-dt / SCRUB_TAU);   // 等校 scrub:1 的落後感（與 frame rate 無關）
    this.apply(this.peel + d * k);
    var self = this;
    this.raf = window.requestAnimationFrame(function (t) { self.tick(t); });
  };

  Sticker.prototype.onScroll = function () {
    if (this.raf) return;
    var self = this;
    this.raf = window.requestAnimationFrame(function (t) { self.tick(t); });
  };

  /* 游標打光（原站：監聽 .sticker-container 的 mousemove）
     ⚠ 本頁的貼紙在杯子（canvas，z-index 1）「下面」，canvas 蓋住了整個 artboard 正方形
        ⇒ 游標在貼紙範圍上其實是打在 canvas 上，container 收不到 mousemove。
        所以監聽改掛父層 .bc-deco-duo__half，座標仍換算成 container 自身盒子
        （游標在盒子外時光源就跟著落在盒子外，貼紙上自然沒有亮面 ≈ 原站行為）。 */
  Sticker.prototype.bindLight = function () {
    var self = this;
    var surface = this.root.closest('.bc-deco-duo__half') || this.root.parentElement || this.root;
    surface.addEventListener('mousemove', function (e) {
      var box = self.container.getBoundingClientRect();
      if (!box.width || !box.height) return;
      var x = e.clientX - box.left;
      var y = e.clientY - box.top;
      if (self.light) {
        self.light.setAttribute('x', x.toFixed(1));
        self.light.setAttribute('y', y.toFixed(1));
      }
      if (self.lightFlip) {
        // 原站：peelDirection 為 180deg 時背面光源移出畫面（−1000）
        var dir = Math.abs(parseFloat(getComputedStyle(self.container)
          .getPropertyValue('--peel-direction')) % 360) || 0;
        if (dir === 180) {
          self.lightFlip.setAttribute('x', '-1000');
          self.lightFlip.setAttribute('y', '-1000');
        } else {
          self.lightFlip.setAttribute('x', x.toFixed(1));
          self.lightFlip.setAttribute('y', (box.height - y).toFixed(1));
        }
      }
    }, { passive: true });
  };

  Sticker.prototype.init = function () {
    if (!this.container) {
      // 缺 markup：留在 peel=1 會整張看不見 ⇒ 直接貼平
      this.root.style.setProperty('--peel-amount', '0');
      return;
    }

    var flat = this.coarse || this.safari;
    if (flat) this.root.classList.add('bc-sticker--flat');
    else this.bindLight();

    if (this.reduced) {                  // 停用撕紙：進去就是貼好的狀態
      this.apply(0);
      return;
    }

    this.measure();
    this.update();
    this.apply(this.target);             // 載入時直接就位（不要從「未貼上」滑進來）

    var self = this;
    window.addEventListener('scroll', function () { self.onScroll(); }, { passive: true });
    window.addEventListener('resize', function () { self.onScroll(); }, { passive: true });
    // 圖片／字型載入後版面會位移（首頁實測差 ~190px）⇒ 這兩個時機各補算一次
    window.addEventListener('load', function () { self.onScroll(); });
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function () { self.onScroll(); });
    }
  };

  function boot() {
    var roots = document.querySelectorAll(ROOT_SEL);
    for (var i = 0; i < roots.length; i++) {
      if (roots[i]._bcSticker) continue;   // 重複執行（局部換頁）不重複綁定
      var sticker = new Sticker(roots[i]);
      roots[i]._bcSticker = sticker;
      sticker.init();
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
