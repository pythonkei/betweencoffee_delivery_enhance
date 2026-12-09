/*!
 * bc-deco-rive.js — 品牌舞台社群列裝飾位（.social-item.is-deco）的 Rive 咖啡液
 * 版號：20261209c
 *   （2026-12-09：pingado 那格已從 partials/bc_deco_duo.html 移除、#bc-deco-liquid-key-milk
 *      濾鏡 defs 一併刪除 ⇒ 現在全站只有 cheio（Long）一杯。本檔邏輯不用改：
 *      仍是 querySelectorAll('[data-bc-deco]') 全域掃描＋共用一顆 runtime。）
 *   （2026-12-09：新增 syncFilterScale()——濾鏡 px 半徑隨 canvas 顯示寬等比縮小，
 *      修手機／平板「邊緣崩邊」（feMorphology 方形結構元素的對角落差在小杯身上
 *      佔比過大）。只縮不放 ⇒ 1280 以上桌機調校外觀不變。）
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

  /* ---------- 濾鏡 px 半徑的參考寬度（2026-12-09 新增） ----------
     CSS 的 filter:url(#…) 座標系＝「元素自己的 CSS px 盒」，而 partial 內的
     feMorphology radius（3／1.5）與 feGaussianBlur stdDeviation（1.1／3／0.4）
     都是固定 px、不隨杯身縮放 ⇒ 杯身變小時柔邊寬度不變 ⇒ 相對變糊。
     322.5 ＝ 1280 視窗時 canvas 的實際顯示寬（濾鏡參數就是在這個尺寸調出來的），
     之後 syncFilterScale() 用「顯示寬 / 這個值」等比縮小（見該函式）。 */
  var FILTER_REF_WIDTH = 322.5;

  /* 2026-12-09（使用者：手機／平板「邊緣崩邊」、桌機正常）：
     崩邊的主因是 feMorphology 的**方形**結構元素 —— radius 3px 的對角落差 ≈4.2px，
     在 390 手機（液體只有 ~57 CSS px 寬）佔 7%、在 1280 桌機（~126px）只佔 3.3%，
     所以桌機看不出來、小尺寸很明顯。這與 partial 內 pingado 奶泡「radius 3 → 1.5」
     的紀錄是同一個結論：階梯來自方形結構元素，正解是縮 radius、不是加大 blur。
     ⇒ 所有 feMorphology radius 與 feGaussianBlur stdDeviation 一律乘上
       「顯示寬 / FILTER_REF_WIDTH」（上限 1、只縮不放 ⇒ 1280 以上的調校外觀完全不變）。 */
  var FILTER_SCALE_MIN = 0.4; // 倍率下限：再小邊緣會變硬，反而換成一般抗鋸齒的階梯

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
    this.filterPrims = null; // 濾鏡 px 值節點快取（cacheFilter／syncFilterScale）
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

  /* ---------- 濾鏡 px 半徑補償（2026-12-09） ---------- */

  /* 把這個 canvas 用到的濾鏡裡「所有 px 值節點」收集起來，並在節點上記下原始值。
     原始值存在 DOM 節點（__bcFilterBase）而不是實例上：同一份濾鏡可能被多個
     [data-bc-deco] 共用，存在實例上會在第二次縮放時拿「已縮過的值」再縮一次。 */
  Deco.prototype.cacheFilter = function () {
    if (this.filterPrims) {
      return;
    }
    this.filterPrims = [];

    if (!this.canvas || !window.getComputedStyle) {
      return;
    }

    // CSS 的 filter 由樣式表給（bc-deco-who.css／bc-brand-stage.css）⇒ 從 computed 值取 id
    var css = window.getComputedStyle(this.canvas).filter || '';
    var hit = /url\(["']?#([^"')]+)["']?\)/.exec(css);
    if (!hit) {
      return;
    }

    var def = document.getElementById(hit[1]);
    if (!def) {
      return;
    }

    var nodes = def.querySelectorAll('feMorphology, feGaussianBlur');
    for (var i = 0; i < nodes.length; i++) {
      var node = nodes[i];
      var isMorph = String(node.tagName).toLowerCase() === 'femorphology';
      var attr = isMorph ? 'radius' : 'stdDeviation';
      var base = parseFloat(node.getAttribute(attr));
      if (!isFinite(base) || base <= 0) {
        continue;
      }
      if (typeof node.__bcFilterBase !== 'number') {
        node.__bcFilterBase = base; // 只記錄一次（之後讀到的都是縮放後的值）
      }
      this.filterPrims.push({ node: node, attr: attr });
    }
  };

  /* 依「canvas 顯示寬 / FILTER_REF_WIDTH」等比縮小濾鏡 px 值：
     杯身變小 ⇒ 方形結構元素的對角落差與柔邊寬度一起縮 ⇒ 相對比例與 1280 桌機一致。
     縮放後的值寫回 SVG 屬性，濾鏡會立刻重繪（純屬性，不需重載資源）。 */
  Deco.prototype.syncFilterScale = function () {
    if (!this.canvas) {
      return;
    }

    this.cacheFilter();
    if (!this.filterPrims.length) {
      return;
    }

    var width = this.canvas.getBoundingClientRect().width;
    if (!width) {
      return; // 版面還沒成形（例如祖先 display:none）⇒ 留給下一次 resize
    }

    var scale = width / FILTER_REF_WIDTH;
    if (scale > 1) {
      scale = 1; // 只縮不放：1280 以上維持原本調校值
    }
    if (scale < FILTER_SCALE_MIN) {
      scale = FILTER_SCALE_MIN;
    }

    for (var i = 0; i < this.filterPrims.length; i++) {
      var prim = this.filterPrims[i];
      var value = Math.round(prim.node.__bcFilterBase * scale * 100) / 100;
      prim.node.setAttribute(prim.attr, String(value));
    }
  };

  /* ---------- 尺寸 / 可視性 ---------- */

  Deco.prototype.resize = function () {
    this.resizeRaf = 0;

    // 濾鏡 px 半徑先跟顯示尺寸對齊（與 Rive 繪圖面無關 ⇒ instance 未就緒也要算）
    this.syncFilterScale();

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
