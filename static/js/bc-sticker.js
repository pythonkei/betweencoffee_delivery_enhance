/* ============================================================================
   bc-sticker.js — 首頁「可撕貼紙」互動（2026-12-14 使用者指示）
   ----------------------------------------------------------------------------
   需求原文：「使用 https://www.cravburgers.shop/ 內 .sticker-container 相同設計
             動畫效果，整合到現有 index.html 中，置於 .bc-deco-duo 內，咖啡杯動畫
             z-index 低一層，位置在咖啡杯右上角處」

   掛載：partials/bc_sticker.html（由 partials/bc_deco_duo.html 條件式 include）
   樣式：static/css/bc-sticker.css（撕紙幾何與濾鏡說明都在那份檔頭）
   素材：static/images/sticker_v1.png

   ◎ 原站行為（Next.js bundle 內的 PeelSticker 元件）→ 本檔的對應做法
     ① 撕紙進度
        原站：gsap.timeline({scrollTrigger:{trigger: 貼紙, start:'-120% 50%',
              end:'30% 50%', scrub:1}})，把 {peel:1} to 0，
              onUpdate 寫入 --peel-amount。
        本檔：一樣的公式，但用原生 scroll + rAF（本專案其餘模組也不依賴 GSAP，
              少一層耦合）。ScrollTrigger 的兩個百分比是「相對 trigger 自身高度」：
                start → scrollY_start = 元素文件頂端 − 1.2h − vh/2
                end   → scrollY_end   = 元素文件頂端 + 0.3h − vh/2
              peel = 1 − clamp((scrollY − start) / (end − start))
              ⇒ 貼紙隨「往杯子方向捲動」逐步貼平；往上捲回去會反向撕起。
        scrub 1 的追趕感：每幀 cur += (target − cur) × 0.16，收斂後停掉 rAF
        （不長駐迴圈；settle 後不再消耗 CPU）。
     ② 游標打光
        原站：root 上掛 mousemove，把 <fePointLight> 的 x/y 設成游標在貼紙內的座標，
              背面那組光源鏡射（y = height − y）。
        本檔：同上。因為貼紙根元素是 pointer-events:none（純裝飾），
              監聽改掛在父層 .bc-deco-duo__half（滑鼠在杯身上也會觸發），
              座標仍換算成「貼紙容器內」的相對位置（濾鏡座標系＝元素自身盒子）。
     ③ 降級
        (pointer: coarse) 或 Safari ⇒ 加 .bc-sticker--flat（CSS 關掉全部 SVG 濾鏡、
        只留一層 drop-shadow）且不掛 mousemove；prefers-reduced-motion ⇒ 直接
        peel=0（靜態貼平，不跑撕紙與捲動換算）。

   ◎ 效能
     · 只有一個實例、一個 scroll 監聽（passive）、一個 mousemove（passive）；
       rAF 只在「值還沒收斂」時排隊，靜止時歸零。
     · 只寫一個 CSS 變數（--peel-amount）與兩個 SVG 屬性；getBoundingClientRect
       只在 scroll（rAF 內）與 resize 時呼叫。
   ============================================================================ */
(function () {
  'use strict';

  var ROOT_SEL = '[data-bc-sticker]';
  var START_RATIO = -1.2;   // 原站 start: '-120% 50%'
  var END_RATIO = 0.3;      // 原站 end:   '30% 50%'
  var EASE = 0.16;          // scrub 1 的追趕係數（每幀補間比例）
  var EPS = 0.002;          // 收斂門檻

  function Sticker(root) {
    this.root = root;
    this.container = root.querySelector('[data-bc-sticker-peel]');
    this.light = root.querySelector('[data-bc-sticker-light]');
    this.lightFlip = root.querySelector('[data-bc-sticker-light-flip]');
    this.peel = 1;
    this.target = 1;
    this.range = null;
    this.raf = null;
    this.reduced = !!(window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    this.coarse = !!(window.matchMedia &&
      window.matchMedia('(pointer: coarse)').matches);
    // 原站同一條判斷：Safari（非 Chrome／Android 的 WebKit）走簡化效果
    this.safari = /^((?!chrome|android).)*safari/i.test(navigator.userAgent);
  }

  Sticker.prototype.scrollY = function () {
    return window.pageYOffset || document.documentElement.scrollTop || 0;
  };

  Sticker.prototype.apply = function (v) {
    this.peel = v;
    if (this.container) this.container.style.setProperty('--peel-amount', v.toFixed(4));
  };

  /* 換算 ScrollTrigger 的 start／end 兩個文件座標（resize 後要重算） */
  Sticker.prototype.measure = function () {
    var rect = this.root.getBoundingClientRect();
    var vh = window.innerHeight || document.documentElement.clientHeight;
    var h = rect.height || 1;
    var top = rect.top + this.scrollY();
    this.range = {
      start: top + START_RATIO * h - vh / 2,
      end: top + END_RATIO * h - vh / 2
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

  Sticker.prototype.tick = function () {
    this.measure();                      // 版面可能因圖片／字型載入而位移 ⇒ 每幀重算
    this.update();
    var d = this.target - this.peel;
    if (Math.abs(d) < EPS) {
      this.apply(this.target);
      this.raf = null;
      return;
    }
    this.apply(this.peel + d * EASE);
    var self = this;
    this.raf = window.requestAnimationFrame(function () { self.tick(); });
  };

  Sticker.prototype.onScroll = function () {
    if (this.raf) return;
    var self = this;
    this.raf = window.requestAnimationFrame(function () { self.tick(); });
  };

  /* 游標打光：座標系是「貼紙容器自身盒子」（＝原站 root 的 rect） */
  Sticker.prototype.bindLight = function () {
    var self = this;
    var surface = this.root.parentElement || this.root;
    surface.addEventListener('mousemove', function (e) {
      if (!self.container) return;
      var box = self.container.getBoundingClientRect();
      if (!box.width || !box.height) return;
      var x = e.clientX - box.left;
      var y = e.clientY - box.top;
      if (self.light) {
        self.light.setAttribute('x', x.toFixed(1));
        self.light.setAttribute('y', y.toFixed(1));
      }
      if (self.lightFlip) {
        self.lightFlip.setAttribute('x', x.toFixed(1));
        self.lightFlip.setAttribute('y', (box.height - y).toFixed(1));
      }
    }, { passive: true });
  };

  Sticker.prototype.init = function () {
    if (!this.container) {
      // 缺 markup（例如 partial 被換掉）：留在 peel=1 會整張看不見，直接貼平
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
    // 圖片／字型載入後版面會位移（實測首頁載入完成前後差 ~190px）⇒ 這兩個時機各補算一次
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
