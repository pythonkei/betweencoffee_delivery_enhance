/* ============================================================
   bc-noise-bg.js — 全頁雜訊覆蓋層（.bc-nbg）
   2026-12-23 第二版（使用者指示：「雜訊 noise 背景動態效果不是只加在頁尾，而是整個
   頁面都要調整」）。第一版的 bc-noise-footer.js 已刪。
   ------------------------------------------------------------------
   掛載：index.html 的 bcc_footer（partials/bc_noise_bg.html）
         樣式 static/css/bc-noise-bg.css

   本檔只做一件事（顆粒與流動都在 CSS／SVG filter，沒有 GSAP、沒有 rAF）：
     · CSS 預設 `.bc-nbg:not(.is-live) .bc-nbg__grain{animation-play-state:paused}`；
       fixed 覆蓋層一直都在視窗內 ⇒ 本檔在「閒置」時加 .is-live 放行，
       分頁隱藏（visibilitychange）就移除、回來再加。
     · 用 requestIdleCallback（不吃就退回 setTimeout 300ms）延後放行
       ⇒ 首次載入的濾鏡點陣圖與版面先算完，再開始跑動畫。
     · prefers-reduced-motion:reduce ⇒ 一律不加（CSS 也已 animation:none）。
   失敗處理：整段包 try/catch，只 console.warn；沒有本檔時雜訊停在靜態，頁面照常。
   ============================================================ */
(function () {
    'use strict';

    var ROOT_SELECTOR = '[data-bc-nbg]';
    var LIVE_CLASS = 'is-live';

    var root = document.querySelector(ROOT_SELECTOR);
    if (!root) {
        return;
    }

    try {
        var reduceMotion = !!(
            window.matchMedia &&
            window.matchMedia('(prefers-reduced-motion: reduce)').matches
        );

        if (reduceMotion) {
            return;                         /* 減少動態：不動（CSS 也已 animation:none） */
        }

        function applyLive() {
            if (document.hidden) {
                root.classList.remove(LIVE_CLASS);
            } else {
                root.classList.add(LIVE_CLASS);
            }
        }

        function start() {
            applyLive();
            document.addEventListener('visibilitychange', applyLive);
        }

        if (typeof window.requestIdleCallback === 'function') {
            window.requestIdleCallback(start, { timeout: 1500 });
        } else {
            window.setTimeout(start, 300);
        }
    } catch (err) {
        if (window.console && console.warn) {
            console.warn('[bc-nbg] init failed:', err);
        }
    }
})();
