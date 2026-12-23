/* ============================================================
   bc-noise-footer.js — 雜訊動態頁尾模組（.bc-nf）
   2026-12-23 建立｜使用者指示：「soles-gaufrette.com 內雜訊 noise 背景動態效果，
   加入到 index.html 內，換成新的頁尾」
   ------------------------------------------------------------------
   掛載：index.html 的 {% block bcc_footer %}（partials/bc_noise_footer.html）
         樣式 static/css/bc-noise-footer.css

   本檔只做兩件事（顆粒本身與流動全在 CSS／SVG filter，沒有 GSAP）：
     1) 何時流動：CSS 預設 `.bc-nf:not(.is-live) .bc-nf__grain{animation-play-state:paused}`
        ⇒ 本檔用 IntersectionObserver 判斷頁尾是否在視窗內，在就加 .is-live、
        不在就拿掉；分頁隱藏（visibilitychange）同樣拿掉、回來且仍在視窗才加回。
        prefers-reduced-motion:reduce ⇒ 一律不加（CSS 也把 animation 關掉）。
        沒有 IntersectionObserver 的舊瀏覽器 ⇒ 直接加 .is-live（照樣會動）。
     2) 回頂端：點 [data-bc-nf-top] 平滑捲回頁面最上方（reduced-motion 用瞬移）。
   失敗處理：整段包 try/catch，只 console.warn；沒有本檔時雜訊停在靜態
            （版面完整、按鈕仍可用），不影響既有頁面。
   ============================================================ */
(function () {
    'use strict';

    var ROOT_SELECTOR = '[data-bc-nf]';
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

        /* ---- 1) 進到視窗才讓雜訊流動 ---- */
        var inView = false;

        function applyLive() {
            if (reduceMotion) {
                return;
            }
            var live = inView && !document.hidden;
            if (live) {
                root.classList.add(LIVE_CLASS);
            } else {
                root.classList.remove(LIVE_CLASS);
            }
        }

        if (reduceMotion) {
            /* 減少動態：不動（CSS 也已 animation:none） */
        } else if (typeof window.IntersectionObserver === 'function') {
            var io = new window.IntersectionObserver(function (entries) {
                inView = !!entries[0].isIntersecting;
                applyLive();
            }, { rootMargin: '100px 0px' });
            io.observe(root);
        } else {
            inView = true;
            applyLive();
        }

        document.addEventListener('visibilitychange', applyLive);

        /* ---- 2) 回頂端 ---- */
        var top = root.querySelector('[data-bc-nf-top]');
        if (top) {
            top.addEventListener('click', function (ev) {
                ev.preventDefault();
                var behavior = reduceMotion ? 'auto' : 'smooth';
                try {
                    window.scrollTo({ top: 0, behavior: behavior });
                } catch (err) {
                    window.scrollTo(0, 0);      /* 不吃 options 的舊瀏覽器 */
                }
            });
        }
    } catch (err) {
        if (window.console && console.warn) {
            console.warn('[bc-nf] init failed:', err);
        }
    }
})();
