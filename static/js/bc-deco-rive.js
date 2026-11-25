/*!
 * bc-deco-rive.js — 品牌舞台社群列裝飾位（.social-item.is-deco）的 Rive 咖啡杯
 * 版號：20261125a
 *
 * 2026-11-25（使用者指示）：把 `.social-item.is-deco` 的 APNG 手部插畫換成
 * deltacafes.com「品飲輪盤」第五款（Decaffeinated／The light one，30ml）的杯子插畫。
 *
 * 來源素材（自官網 CDN 取得，僅本專案站內裝飾使用）：
 *   https://burospaces1.fra1.cdn.digitaloceanspaces.com/delta/
 *     2026-08-04T15-21-48.118Z-Delta-Mobile-Consumo.riv
 *   本地：static/animations/rive/consumo-mobile.riv
 *   175,728 bytes / md5 2fffa18819d355446ccbb1aefbd54edb / magic "RIVE"
 *
 * 這個 .riv 內含 17 個 artboard（主輪盤 Consumo mobile 2 + 15 款單杯 + Status…）。
 * 本站只用單杯 artboard `descafeinado`：
 *   - 內建時間軸：Timeline 1（完全靜止＝完整杯子的姿勢）、Timeline hover（約 0.3s 微動）
 *   - State Machine 1 需靠 index/status/direction 等 input 驅動整個輪盤，單杯用不到
 *   ⇒ 載入後播一次 Timeline hover 當入場微動，其餘動態交給 CSS 的緩慢浮動
 *     （bc-brand-stage.css 的 bc-deco-float，8s、translate 獨立屬性，
 *       不與 canvas 的置中 transform 打架）。
 *
 * 版面：.social-item 為 --64px（1440 桌面 64px／390 手機約 63px）。
 * 實測 descafeinado 的杯子 bbox 佔畫布 63.7%×65.2%、中心偏移 x+11 / y+35（偏右下），
 * 故 CSS 以 transform:scale(1.1) translateY(-9%) 校正。
 *
 * 三項硬規則（沿用 bc-steps-rive.js 的踩雷結論）：
 *   1. RuntimeLoader.setWasmUrl() 必須在第一個 new Rive() 之前呼叫，
 *      否則 runtime 會去打 unpkg 的預設路徑（本站自架 static/library/rive-canvas-2.35.2/）。
 *   2. 只在接近視口時注入 runtime；若 bc-steps-rive.js 已在載同一顆，
 *      就等它（輪詢 window.rive），不要重複注入 296KB。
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

  var container = null;
  var canvas = null;
  var animName = '';
  var runtimeState = 'idle'; // idle | loading | ready | failed
  var riveInstance = null;
  var reduceMotion = false;
  var resizeRaf = 0;
  var resizeBound = false;
  var liveObserver = null;

  /* ---------- 啟動 ---------- */

  function init() {
    container = document.querySelector('[data-bc-deco]');
    if (!container) {
      return;
    }

    canvas = container.querySelector('canvas[data-riv]');
    if (!canvas) {
      return;
    }

    animName = canvas.getAttribute('data-animations') || '';

    reduceMotion = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    if (reduceMotion) {
      return; // 靜態 fallback 由 CSS 預設顯示，runtime 完全不載
    }

    if (!('IntersectionObserver' in window)) {
      loadRuntime();
      return;
    }

    // 首屏不必付 2MB 的代價：接近視口才注入 runtime（與 bc-steps-rive.js 同節奏）
    var boot = new IntersectionObserver(function (entries) {
      for (var i = 0; i < entries.length; i++) {
        if (entries[i].isIntersecting) {
          boot.disconnect();
          loadRuntime();
          return;
        }
      }
    }, { rootMargin: '600px 0px 600px 0px' });
    boot.observe(container);
  }

  /* ---------- runtime 載入 ---------- */

  function loadRuntime() {
    if (runtimeState === 'loading' || runtimeState === 'ready' || runtimeState === 'failed') {
      return;
    }

    if (window.rive && window.rive.Rive) {
      configureRuntime();
      return;
    }

    // 同頁其他模組（bc-steps-rive.js）已注入同一顆 runtime → 等它，不重複下載
    if (document.querySelector('script[' + RUNTIME_ATTR + ']')) {
      runtimeState = 'loading';
      waitForRuntime(Date.now() + RUNTIME_WAIT_MS);
      return;
    }

    var src = container.getAttribute('data-rive-runtime');
    if (!src) {
      runtimeState = 'failed';
      return;
    }

    runtimeState = 'loading';

    var script = document.createElement('script');
    script.src = src;
    script.async = true;
    script.setAttribute(RUNTIME_ATTR, '1');
    script.onload = configureRuntime;
    script.onerror = function () {
      runtimeState = 'failed';
    };
    document.head.appendChild(script);
  }

  function waitForRuntime(deadline) {
    if (window.rive && window.rive.Rive) {
      configureRuntime();
      return;
    }
    if (runtimeState === 'ready' || runtimeState === 'failed') {
      return;
    }
    if (Date.now() > deadline) {
      runtimeState = 'failed';
      return;
    }
    window.setTimeout(function () {
      waitForRuntime(deadline);
    }, POLL_MS);
  }

  function configureRuntime() {
    if (runtimeState === 'ready') {
      return;
    }

    var api = window.rive;
    if (!api || !api.Rive) {
      runtimeState = 'failed';
      return;
    }

    // 必須在第一個 new Rive() 之前指定（見檔頭規則 1）
    if (api.RuntimeLoader && typeof api.RuntimeLoader.setWasmUrl === 'function') {
      var wasm = container.getAttribute('data-rive-wasm');
      if (wasm) {
        api.RuntimeLoader.setWasmUrl(wasm);
      }
    }

    runtimeState = 'ready';

    var options = {
      src: canvas.getAttribute('data-riv'),
      canvas: canvas,
      autoplay: false,
      layout: new api.Layout({
        fit: api.Fit.Contain,
        alignment: api.Alignment.Center
      }),
      onLoad: onLoad,
      onLoadError: function () {
        riveInstance = null;
      }
    };

    var artboard = canvas.getAttribute('data-artboard');
    if (artboard) {
      options.artboard = artboard;
    }
    if (animName) {
      options.animations = animName;
    }

    try {
      riveInstance = new api.Rive(options);
    } catch (err) {
      riveInstance = null;
    }
  }

  /* ---------- 載入完成 ---------- */

  function onLoad() {
    if (!riveInstance) {
      return;
    }

    resizeCanvas();

    // CSS：.bc-deco__canvas:not([data-riv-ready="1"]) 為 visibility:hidden
    canvas.setAttribute('data-riv-ready', '1');
    container.setAttribute('data-bc-deco-ready', '1');

    // 入場微動一次（Timeline hover ≈0.3s）；持續動態由 CSS 的 bc-deco-float 負責
    if (animName) {
      try {
        riveInstance.play(animName);
      } catch (err) {
        /* 微動失敗不影響顯示：靜止姿勢本身就是完整杯子 */
      }
    }

    bindResize();
    bindLive();
  }

  /* ---------- 尺寸 / 可視性 ---------- */

  function resizeCanvas() {
    resizeRaf = 0;
    if (!riveInstance || typeof riveInstance.resizeDrawingSurfaceToCanvas !== 'function') {
      return;
    }
    try {
      riveInstance.resizeDrawingSurfaceToCanvas();
    } catch (err) {
      /* 忽略 */
    }
  }

  function scheduleResize() {
    if (resizeRaf) {
      return;
    }
    resizeRaf = window.requestAnimationFrame(resizeCanvas);
  }

  function bindResize() {
    if (resizeBound || !canvas) {
      return;
    }
    resizeBound = true;

    if ('ResizeObserver' in window) {
      new ResizeObserver(scheduleResize).observe(canvas);
    }
    window.addEventListener('resize', scheduleResize, { passive: true });
  }

  function setPaused(paused) {
    if (!riveInstance) {
      return;
    }
    try {
      if (paused) {
        animName ? riveInstance.pause(animName) : riveInstance.pause();
      } else {
        animName ? riveInstance.play(animName) : riveInstance.play();
      }
    } catch (err) {
      /* 忽略 */
    }
  }

  function bindLive() {
    if (liveObserver || !('IntersectionObserver' in window)) {
      return;
    }

    // 離開視口停掉時間軸（省電），回到視口續播
    liveObserver = new IntersectionObserver(function (entries) {
      for (var i = 0; i < entries.length; i++) {
        setPaused(!entries[i].isIntersecting);
      }
    }, { rootMargin: '200px 0px 200px 0px' });
    liveObserver.observe(container);
  }

  /* ---------- 進入點 ---------- */

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
