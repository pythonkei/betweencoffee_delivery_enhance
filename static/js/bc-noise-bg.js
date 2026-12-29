/* ============================================================
   bc-noise-bg.js — 全頁雜訊覆蓋層（.bc-nbg）
   2026-12-23 第二版（使用者指示：「雜訊 noise 背景動態效果不是只加在頁尾，而是整個
   頁面都要調整」）。第一版的 bc-noise-footer.js 已刪。
   ------------------------------------------------------------------
   掛載：① index.html 的 bcc_footer（partials/bc_noise_bg.html）
         ② 2026-12-29 起：全頁選單內（partials/bc_menu.html，.bc-nbg--menu）
             ⇒ 本檔改吃 querySelectorAll（多實例），並由 base.html 全站載入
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

    /* 2026-12-29：改 querySelectorAll —— 頁面雜訊（index.html）與選單內雜訊
       （bc_menu.html）是兩個獨立實例，各自有自己的 SVG filter id 後綴。 */
    var roots = Array.prototype.slice.call(document.querySelectorAll(ROOT_SELECTOR));
    if (!roots.length) {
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
            roots.forEach(function (root) {
                if (document.hidden) {
                    root.classList.remove(LIVE_CLASS);
                } else {
                    root.classList.add(LIVE_CLASS);
                }
            });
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
