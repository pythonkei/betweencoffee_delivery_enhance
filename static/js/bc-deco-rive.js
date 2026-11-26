/*!
 * bc-deco-rive.js — 品牌舞台社群列裝飾位（.social-item.is-deco）的 Rive 咖啡液
 * 版號：20261125f
 *   （2026-11-25 第四次：濾鏡由「亮度 key」改為「暗 AND 帶紅」（Long）；Pingado 再加
 *      「亮 AND 中性」保留白色奶泡。支援同頁多個裝飾位。）
 *
 * 需求沿革
 *   2026-11-25 第一次（使用者指示）：把 `.social-item.is-deco` 的 APNG 手部插畫換成
 *     deltacafes.com「品飲輪盤」的 Rive 杯子。
 *   2026-11-25 第二次（使用者指示）：只保留「啡色咖啡液」，杯身／杯耳／描邊全部打掉。
 *   2026-11-25 第三次（使用者指示）：改用「品飲頁 description-list 第 3 個與第 6 個」的
 *     咖啡動畫，且「兩個裝飾位各放一杯」→ 本檔改寫為可同時驅動多個 [data-bc-deco]。
 *
 * 來源素材（自官網 CDN 取得，僅本站裝飾用途）
 *   https://burospaces1.fra1.cdn.digitaloceanspaces.com/delta/
 *     2026-08-04T15-21-48.118Z-Delta-Mobile-Consumo.riv
 *   本地：static/animations/rive/consumo-mobile.riv
 *   175,728 bytes / md5 2fffa18819d355446ccbb1aefbd54edb / magic "RIVE"
 *
 * 這個 .riv 內含 17 個 artboard（主輪盤 Consumo mobile 2 + 15 款單杯 + Status…）。
 * 品飲頁的 15 款順序＝Espresso, Short, Long, Double, Decaffeinated, Pingado, …（見頁面
 * description-list），對應本檔的 artboard 命名：
 *   第 3 款 Long     → artboard="cheio"   （檔案內群組名 cup 3 cheio）
 *   第 6 款 Pingado  → artboard="pingado" （群組名 cup 6 pingado）
 * 兩個 artboard 都有：Timeline 1（靜止＝完整杯子的姿勢）、Timeline hover（約 0.3s 微動）。
 * State Machine 1 需靠 index/status/direction 等 input 驅動整個輪盤，單杯用不到
 * ⇒ 載入後以 3 秒間隔循環重播 Timeline hover（每輪 0.3s 微動 + 約 2.7s 靜止），
 *   持續動態另由 CSS 的 bc-deco-float（8s、translate 獨立屬性）疊加。
 *
 * 重播機制（Rive JS 2.35.2）：Rive.prototype.play() 只把 Animation.playing 設回 true
 * （rive.js:4803-4811），one-shot 播完會停在末格，不會自己回到第一格。
 * 故每輪先 play() 確保仍在播放，再 scrub(name, 0) 把時間軸歸零
 * （rive.js:6433 → Animator.prototype.scrub 設 scrubTo，下次 advance 從 0 重跑）。
 *
 * 只保留液體：由 CSS 的 filter:url(#bc-deco-liquid-key)（cheio）與 filter:url(#bc-deco-liquid-key-milk)
 * （pingado，多留白色奶泡）處理，定義在 partials/bc_brand_stage.html；原理與實測值見
 * bc-brand-stage.css 同段註解；本檔不需改動繪製流程，置中與放大由 CSS transform 負責。
 *
 * 版面：社群列現在有 3 個社群圖示 + 2 個裝飾位（cheio／pingado），
 *       .social-item 為 --64px（1440 桌面 64px／390 手機約 63px）。
 *
 * 三項硬規則（沿用 bc-steps-rive.js 的踩雷結論）：
 *   1. RuntimeLoader.setWasmUrl() 必須在第一個 new Rive() 之前呼叫，
 *      否則 runtime 會去打 unpkg 的預設路徑（本站自架 static/library/rive-canvas-2.35.2/）。
 *   2. 只在接近視口時注入 runtime；若 bc-steps-rive.js 已在載同一顆，
 *      就等它（輪詢 window.rive），不要重複注入 296KB。多個裝飾位共用同一顆 runtime。
 *   3. prefers-reduced-motion: reduce → 完全不載 runtime（省 2MB wasm），
 *      直接留在 CSS 預設顯示的靜態 PNG fallback（.bc-deco__fallback）。
 *
 * 失敗一律靜默：canvas 保持 visibility:hidden，fallback 圖仍可見（純裝飾，不影響內容）。
 */
(function () {
  'use strict';

  var RUNTIME_ATTR = 'data-bc-rive-runtime';
  var RUNTIME_WAIT_MS = 8000; // 等 bc-steps-rive.js 注入的 runtime 上限
  var POLL_MS = 120;
  var REPLAY_MS = 3000; // 循環間隔：每 3 秒重播一次 Timeline hover

  var runtimeState = 'idle'; // idle | loading | ready | failed
  var runtimeSrc = '';
  var runtimeWasm = '';
  var waiters = []; // 尚未建立 Rive 實例的裝飾位

  /* ---------- 單一裝飾位 ---------- */

  function Deco(el) {
    this.el = el;
    this.canvas = el.querySelector('canvas[data-riv]');
    this.anim = this.canvas ? (this.canvas.getAttribute('data-animations') || '') : '';
    this.instance = null;
    this.loaded = false;
    this.inViewport = true;
    this.loopTimer = 0;
    this.loopCount = 0;
    this.resizeRaf = 0;
    this.resizeBound = false;
    this.liveObserver = null;
  }

  Deco.prototype.boot = function () {
    if (!this.canvas) {
      return;
    }

    if (!('IntersectionObserver' in window)) {
      requestRuntime(this);
      return;
    }

    // 首屏不必付 2MB 的代價：接近視口才注入 runtime（與 bc-steps-rive.js 同節奏）
    var self = this;
    var boot = new IntersectionObserver(function (entries) {
      for (var i = 0; i < entries.length; i++) {
        if (entries[i].isIntersecting) {
          boot.disconnect();
          requestRuntime(self);
          return;
        }
      }
    }, { rootMargin: '600px 0px 600px 0px' });
    boot.observe(this.el);
  };

  Deco.prototype.attach = function (api) {
    if (this.instance || !this.canvas) {
      return;
    }

    var self = this;
    var options = {
      src: this.canvas.getAttribute('data-riv'),
      canvas: this.canvas,
      autoplay: false,
      layout: new api.Layout({
        fit: api.Fit.Contain,
        alignment: api.Alignment.Center
      }),
      onLoad: function () {
        self.onLoad();
      },
      onLoadError: function () {
        self.instance = null;
      }
    };

    var artboard = this.canvas.getAttribute('data-artboard');
    if (artboard) {
      options.artboard = artboard;
    }
    if (this.anim) {
      options.animations = this.anim;
    }

    try {
      this.instance = new api.Rive(options);
    } catch (err) {
      this.instance = null;
    }
  };

  Deco.prototype.onLoad = function () {
    if (!this.instance) {
      return;
    }

    this.loaded = true;

    this.resize();

    // CSS：.bc-deco__canvas:not([data-riv-ready="1"]) 為 visibility:hidden
    this.canvas.setAttribute('data-riv-ready', '1');
    this.el.setAttribute('data-bc-deco-ready', '1');

    this.bindResize();
    this.bindLive();

    // 每 3 秒循環重播 Timeline hover（入場即播第一輪）
    this.startLoop();
  };

  /* ---------- 循環重播 ---------- */

  Deco.prototype.startLoop = function () {
    if (!this.instance || !this.loaded || this.loopTimer) {
      return;
    }
    this.replay();
  };

  Deco.prototype.replay = function () {
    this.loopTimer = 0;

    if (!this.instance || !this.loaded || !this.inViewport) {
      return;
    }

    try {
      if (this.anim) {
        // play() 確保仍在播放（one-shot 不會自己回到第一格），scrub(0) 歸零時間軸
        this.instance.play(this.anim);
        this.instance.scrub(this.anim, 0);
      } else {
        this.instance.play();
      }
      this.loopCount += 1;
      // QA 用：累計重播次數（純屬性，無樣式依賴）
      this.el.setAttribute('data-bc-deco-loops', String(this.loopCount));
    } catch (err) {
      // 重播失敗就停在目前姿勢，不再排下一輪（純裝飾，靜默）
      return;
    }

    var self = this;
    this.loopTimer = window.setTimeout(function () {
      self.replay();
    }, REPLAY_MS);
  };

  Deco.prototype.stopLoop = function () {
    if (this.loopTimer) {
      window.clearTimeout(this.loopTimer);
      this.loopTimer = 0;
    }
  };

  /* ---------- 尺寸 / 可視性 ---------- */

  Deco.prototype.resize = function () {
    this.resizeRaf = 0;
    if (!this.instance || typeof this.instance.resizeDrawingSurfaceToCanvas !== 'function') {
      return;
    }
    try {
      this.instance.resizeDrawingSurfaceToCanvas();
    } catch (err) {
      /* 忽略 */
    }
  };

  Deco.prototype.scheduleResize = function () {
    if (this.resizeRaf) {
      return;
    }
    var self = this;
    this.resizeRaf = window.requestAnimationFrame(function () {
      self.resize();
    });
  };

  Deco.prototype.bindResize = function () {
    if (this.resizeBound || !this.canvas) {
      return;
    }
    this.resizeBound = true;

    var self = this;
    if ('ResizeObserver' in window) {
      new ResizeObserver(function () {
        self.scheduleResize();
      }).observe(this.canvas);
    }
    window.addEventListener('resize', function () {
      self.scheduleResize();
    }, { passive: true });
  };

  Deco.prototype.setPaused = function (paused) {
    if (!this.instance) {
      return;
    }

    this.inViewport = !paused;

    if (paused) {
      // 離開視口：停掉時間軸並取消重播排程（省電），回到視口再從第一格重播
      this.stopLoop();
      try {
        this.anim ? this.instance.pause(this.anim) : this.instance.pause();
      } catch (err) {
        /* 忽略 */
      }
      return;
    }

    this.startLoop();
  };

  Deco.prototype.bindLive = function () {
    if (this.liveObserver || !('IntersectionObserver' in window)) {
      return;
    }

    var self = this;
    // 離開視口停掉時間軸與 3 秒重播排程（省電），回到視口重新開始循環
    this.liveObserver = new IntersectionObserver(function (entries) {
      for (var i = 0; i < entries.length; i++) {
        self.setPaused(!entries[i].isIntersecting);
      }
    }, { rootMargin: '200px 0px 200px 0px' });
    this.liveObserver.observe(this.el);
  };

  /* ---------- runtime（全頁共用一顆） ---------- */

  function primeRuntime(deco) {
    if (runtimeSrc) {
      return;
    }
    // 裝飾位可能不只一格，且只有部分帶 data-rive-* （版面精簡）；
    // 若當前這格沒帶，改用畫面上任何一格帶得完整的當來源。
    var provider = deco.el.getAttribute('data-rive-runtime')
      ? deco.el
      : document.querySelector('[data-bc-deco][data-rive-runtime]');
    if (!provider) {
      return;
    }
    runtimeSrc = provider.getAttribute('data-rive-runtime') || '';
    runtimeWasm = provider.getAttribute('data-rive-wasm') || '';
  }

  function requestRuntime(deco) {
    primeRuntime(deco);

    if (runtimeState === 'ready') {
      deco.attach(window.rive);
      return;
    }
    if (runtimeState === 'failed') {
      return;
    }

    waiters.push(deco);

    if (runtimeState === 'loading') {
      return;
    }

    if (window.rive && window.rive.Rive) {
      finishRuntime();
      return;
    }

    // 同頁其他模組（bc-steps-rive.js）已注入同一顆 runtime → 等它，不重複下載
    if (document.querySelector('script[' + RUNTIME_ATTR + ']')) {
      runtimeState = 'loading';
      waitForRuntime(Date.now() + RUNTIME_WAIT_MS);
      return;
    }

    if (!runtimeSrc) {
      runtimeState = 'failed';
      return;
    }

    runtimeState = 'loading';

    var script = document.createElement('script');
    script.src = runtimeSrc;
    script.async = true;
    script.setAttribute(RUNTIME_ATTR, '1');
    script.onload = finishRuntime;
    script.onerror = function () {
      runtimeState = 'failed';
      waiters = [];
    };
    document.head.appendChild(script);
  }

  function waitForRuntime(deadline) {
    if (window.rive && window.rive.Rive) {
      finishRuntime();
      return;
    }
    if (runtimeState === 'ready' || runtimeState === 'failed') {
      return;
    }
    if (Date.now() > deadline) {
      runtimeState = 'failed';
      waiters = [];
      return;
    }
    window.setTimeout(function () {
      waitForRuntime(deadline);
    }, POLL_MS);
  }

  function finishRuntime() {
    if (runtimeState === 'ready') {
      return;
    }

    var api = window.rive;
    if (!api || !api.Rive) {
      runtimeState = 'failed';
      waiters = [];
      return;
    }

    // 必須在第一個 new Rive() 之前指定（見檔頭規則 1）
    if (api.RuntimeLoader && typeof api.RuntimeLoader.setWasmUrl === 'function' && runtimeWasm) {
      api.RuntimeLoader.setWasmUrl(runtimeWasm);
    }

    runtimeState = 'ready';

    var queue = waiters;
    waiters = [];
    for (var i = 0; i < queue.length; i++) {
      queue[i].attach(api);
    }
  }

  /* ---------- 進入點 ---------- */

  function init() {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      return; // 靜態 fallback 由 CSS 預設顯示，runtime 完全不載
    }

    var nodes = document.querySelectorAll('[data-bc-deco]');
    for (var i = 0; i < nodes.length; i++) {
      new Deco(nodes[i]).boot();
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
