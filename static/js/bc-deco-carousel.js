/* ============================================================================
   bc-deco-carousel.js — 首頁「裝飾線稿輪播」（2026-12-10 使用者指示）
   ----------------------------------------------------------------------------
   需求原文：
     ① 位置在 bc-deco-who 下方
     ② 正方形，尺寸 640px
     ③ 每 3 秒切換一次
     ④ 每個 svg 切換時，使用現有的 Follow Your Rhythm 的效果

   掛載：2026-12-22 起搬回 index.html 的 #bc-deco-who 正下方
         （`<section class="bc-deco-carousel-section bc-deco-carousel-section--block">`；
          2026-12-16 ~ 12-22 曾掛在頁尾 partials/bc_mask_hero.html 的 .bc-mh__meta 內）
         樣式：static/css/bc-deco-carousel.css
         素材：static/images/deco_template-01.svg ～ deco_template-10.svg（10 張）
   ⚠ 2026-12-16 兩點改動（使用者指示：套 tanukie.jp 的 .pDark__image 捲動效果）：
     ① 換圖：**只移掉舊圖的 .is-active**（CSS .25s 快收淡出）＋新圖 .is-active
        （CSS 1.2s ease-out-expo 淡入）。曾試過 tanukie 的 .is-prev 墊底寫法，但本模組
        線稿是透明底白線 SVG，舊圖留著會透出來變成兩張疊一起（使用者回報）⇒ 已移除。
     ② 本檔的 IntersectionObserver（進視口才跑、捲離就停）＝ tanukie .pDark 用
        ScrollTrigger start/stop 做的同一件事，不需改。
     捲動時「釘住 ＋ 由下往上進場」在 CSS（.bc-mh__meta sticky ＋ --bmh-e），不在本檔。

   ◎ ④「Follow Your Rhythm 的效果」＝哪一支？
     品牌舞台（#bc-brand-stage）的標題文字揭示：goo 濾鏡（feGaussianBlur + feColorMatrix
     把 alpha 放大→收斂）從一團模糊收成清晰字形，2026-10-24 起同一支引擎也開放給
     非文字元素（bc-hand-ring.js 的環形第一張照片就是用它）。
     ⇒ 本模組直接呼叫 bc-brand-stage.js 定義在 window 的 BC_MEDIA_REVEAL（媒體版），
       不另寫一份濾鏡／時間軸：STD 50、AMP 20、OFF -8、ease 'Out'、1.2s、
       最後 0.35×duration 把 alpha 對比收掉 —— 與 Follow Your Rhythm 完全同一套語彙。
     [參數] BC_MEDIA_REVEAL(el, delay, duration)；這裡延遲傳 0（不等 0.2s，換圖當下就開始，
            否則前 0.2s 會停在最大模糊＝看起來像漏拍），duration 用預設 1.2s。
     [降級] window.BC_MEDIA_REVEAL 不存在（GSAP／CDN 掛掉、或在沒有 #bc-brand-stage 的
            頁面）⇒ 只做 CSS 的 0.3s 淡入淡出，功能不減。因為是在「每次切換當下」才去讀
            window.BC_MEDIA_REVEAL，晚到的引擎也能自動接上。

   ◎ ③ 節拍與省電：
     每 3s 切一張、10 張一輪（30s）。計時器只在「區塊進入視口 + 分頁在前景」時跑
     （IntersectionObserver + visibilitychange），捲離或切到別的分頁就停 ⇒ 不做白工、
     回來也不會一次補跑好幾張。第一張在初始化時直接顯示（不跑揭示），
     等區塊第一次進入視口才跑一次進場揭示，之後每次切換各自揭示一次。

   ◎ 每張圖進場／離場的做法：
     兩張圖都常駐 DOM（position:absolute 疊在一起）：
       離場 → 移除 .is-active（CSS opacity 0，.3s 淡出）
       進場 → 加 .is-active（淡入）＋ BC_MEDIA_REVEAL(img)（goo 收斂）
     黑→白反相寫在 .bc-deco-carousel__item（CSS），goo 濾鏡寫在內層 <img>（inline），
     兩者分層互不覆蓋（原因見 bc-deco-carousel.css 檔頭）。
   ============================================================================ */
(function () {
  'use strict';

  var INTERVAL = 3000;                        // ③ 每 3 秒切換一次
  var ROOT_SEL = '[data-bc-deco-carousel]';
  var ITEM_SEL = '[data-bc-deco-carousel-item]';

  function Carousel(root) {
    this.root = root;
    this.items = Array.prototype.slice.call(root.querySelectorAll(ITEM_SEL));
    this.cur = -1;
    this.timer = null;
    this.inView = false;
    this.revealedEntry = false;                // 進場揭示只跑一次
    this.reduced = !!(window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  /* 換到第 i 張；animate=false 時只切換、不跑 goo（初始化第一張用） */
  Carousel.prototype.show = function (i, animate) {
    var n = this.items.length;
    if (!n) return;
    var idx = ((i % n) + n) % n;
    if (idx === this.cur) return;
    // 2026-12-16 第二版（使用者回報「上一張疊在下一張一起顯示」）：
    // 不做 tanukie .pDark__image_item 的「舊圖 .is-prev 留在下面維持 opacity 1」——
    // 這裡的線稿是透明底白線 SVG，舊圖留著會從新圖的透明處整張透出來（兩張疊一起）。
    // 舊圖只移除 .is-active（CSS 走 .25s 快收淡出），新圖加 .is-active 走 1.2s 淡入。
    if (this.cur > -1) this.items[this.cur].classList.remove('is-active');
    var item = this.items[idx];
    item.classList.add('is-active');
    this.cur = idx;
    if (animate) this.reveal(item);
  };

  /* ④ 每一次切換／第一次進場都用品牌舞台同一支媒體揭示 */
  Carousel.prototype.reveal = function (item) {
    if (this.reduced) return;
    var img = item.querySelector('img');
    if (!img || typeof window.BC_MEDIA_REVEAL !== 'function') return;
    window.BC_MEDIA_REVEAL(img, 0);            // 0.2s 預設延遲 → 0（換圖當下就收斂）
  };

  Carousel.prototype.next = function () { this.show(this.cur + 1, true); };

  Carousel.prototype.start = function () {
    if (this.timer || this.items.length < 2) return;
    var self = this;
    this.timer = setInterval(function () { self.next(); }, INTERVAL);
  };

  Carousel.prototype.stop = function () {
    if (!this.timer) return;
    clearInterval(this.timer);
    this.timer = null;
  };

  /* 區塊第一次進入視口：先跑一次進場揭示，再開始 3s 節拍 */
  Carousel.prototype.enter = function () {
    if (this.inView) return;
    this.inView = true;
    if (!this.revealedEntry) {
      this.revealedEntry = true;
      this.reveal(this.items[this.cur]);
    }
    this.start();
  };

  Carousel.prototype.leave = function () {
    this.inView = false;
    this.stop();
  };

  Carousel.prototype.init = function () {
    if (!this.items.length) return;
    this.show(0, false);                       // 第一張先就位（還不跑揭示，見檔頭）

    var self = this;
    if ('IntersectionObserver' in window) {
      this.io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) self.enter();
          else self.leave();
        });
      }, { threshold: 0.1 });
      this.io.observe(this.root);
    } else {
      this.enter();
    }

    // 分頁切到背景時停錶，回到前景且仍在視口內才續跑
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) self.stop();
      else if (self.inView) self.start();
    });
  };

  function boot() {
    var roots = document.querySelectorAll(ROOT_SEL);
    for (var i = 0; i < roots.length; i++) {
      if (roots[i]._bcDecoCarousel) continue;   // 重複執行（例如局部換頁）不重複綁定
      var carousel = new Carousel(roots[i]);
      roots[i]._bcDecoCarousel = carousel;
      carousel.init();
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
