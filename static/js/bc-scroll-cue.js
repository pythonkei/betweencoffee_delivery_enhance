/* ============================================================
   bc-scroll-cue.js — 首頁第一屏「SCROLL」提示：捲動 100px 後淡出
   2026-12-02 建立
   ------------------------------------------------------------------
   使用者指示：「當向下捲動 100px 後，bc-scroll 淡出 fade out」。

   本檔只做一件事：依 window.scrollY 進出 .is-out class，
   漸變（0.45s）與「淡出後不可點」都寫在 static/css/bc-scroll-cue.css。
   沒有本檔時提示仍會出現、只是不會淡出（CSS 端是 no-op），
   所以這是純加分層，不影響既有版面／hover／底線動畫。

   - 門檻：OUT_AT = 100（px）。scrollY > 100 → 加 .is-out；回到 ≤100 → 移除
     （使用者指示只要求「向下捲動後淡出」；捲回首屏時淡回比較自然）。
   - 以 passive scroll ＋ requestAnimationFrame 節流，且只有 class 真的
     需要改變時才寫 DOM（避免每 frame 都 touch classList）。
   - prefers-reduced-motion: reduce ⇒ 只做「立即切換」（不加 transition 也
     沒關係，CSS 仍會淡出，但沒有位移／不影響前庭敏感者）。
   - 模組不存在（about 等頁不載入本檔）或瀏覽器沒有
     requestAnimationFrame ⇒ 直接 return。
   ============================================================ */
(function () {
    'use strict';

    var ROOT_SELECTOR = '.bc-scroll-cue';
    var OUT_AT = 100;
    var OUT_CLASS = 'is-out';

    var cue = document.querySelector(ROOT_SELECTOR);
    if (!cue) {
        return;
    }

    var out = null;          /* 目前的狀態（null ＝ 尚未同步） */
    var ticking = false;

    function scrollY() {
        return window.pageYOffset ||
            (document.documentElement && document.documentElement.scrollTop) ||
            0;
    }

    function sync() {
        ticking = false;
        var next = scrollY() > OUT_AT;
        if (next === out) {
            return;
        }
        out = next;
        if (next) {
            cue.classList.add(OUT_CLASS);
        } else {
            cue.classList.remove(OUT_CLASS);
        }
    }

    function requestSync() {
        if (ticking) {
            return;
        }
        ticking = true;
        if (typeof window.requestAnimationFrame === 'function') {
            window.requestAnimationFrame(sync);
        } else {
            sync();
        }
    }

    /* 進場 0.8s ＋ 0.6s 動畫結束後第 1 次同步（避免動畫途中使用者已捲動
       而提示還掛著）；同時處理「重新整理時已在頁中段」的情況。 */
    window.addEventListener('scroll', requestSync, { passive: true });
    window.addEventListener('resize', requestSync);
    window.addEventListener('load', requestSync);
    requestSync();
    window.setTimeout(requestSync, 1400);
})();