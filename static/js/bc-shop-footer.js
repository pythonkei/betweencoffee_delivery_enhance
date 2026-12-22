/* ============================================================
   bc-shop-footer.js — 捲動式頁尾模組（.bc-sf；2026-12-09 起掛在 about.html 中段）
   2026-11-23 建立｜移植 https://seiwaceramics.com/ja
   .shopify-section-footer 的捲動互動（原站用 GSAP ScrollTrigger）
   ------------------------------------------------------------------
   掛載：about.html 的 content block（bc_blob_reveal 之後、bc-fujiya-photo 之前；
         2026-12-09 由 index.html 的 {% block bcc_footer %} 移入）
         模板 templates/betweencoffee_delivery/partials/bc_shop_footer.html
         樣式 static/css/bc-shop-footer.css
   原站做法：
     ScrollTrigger #1：trigger=.footer__container、endTrigger=.footer、
       end="bottom top+=<1 屏>"、pin:true、pinSpacing:false
       → onUpdate 把 progress 寫進 .footer 的 --progress
     ScrollTrigger #2：footer 最後 80px（手機 50px）
       → onUpdate 把 progress 寫進 .footer__logo 的 --offset（px）
         （2026-11-23 依指示移除右下 logo ⇒ 本站不做這一段）
   本檔以原生 JS 重寫（本站沒有 GSAP，也不為單一區塊引入）：
     1) pin      → 完全交給 CSS position:sticky（.bc-sf__stage），
                   JS 不碰版面，所以不需要 pin-spacer、不必重算 pin 距離
     2) progress → p = clamp01(-rect.top / (rect.height - innerHeight))
                   0＝footer 頂端貼齊視窗；1＝footer 底端貼齊視窗底
                   只寫一個變數（--bc-sf-p），所有位移在 CSS 用 calc() 算
                   ⇒ 每次 rAF 只讀 1 次 rect
     3) 回頂端   → [data-bc-sf-top] 點擊後平滑捲回頁面最上方
     4) 效能     → IntersectionObserver：footer 不在視窗內就不跑 rAF；
                   分頁隱藏（visibilitychange）同樣停掉
     5) 影片     → 2026-12-22（使用者指示「部分圖片改為影片容器」）：partial 內
                    3 格 <video>（preload="none"、無 autoplay）由本檔控制時機——
                    同一個 IntersectionObserver：footer 進到視窗才 play()、
                    捲離就 pause()；prefers-reduced-motion 一律不播（停在深色底）；
                    document 隱藏時 pause、回來且仍在視窗內才續播。
                    play() 被瀏覽器擋（省電模式等）時吞掉 rejection，不影響其他功能
   失敗處理：整段包 try/catch，只 console.warn；CSS 的 --bc-sf-p 預設 0
             ⇒ JS 掛掉時固定停在第一組照片（版面完整、不空白）。
   ============================================================ */
(function () {
    "use strict";

    var ROOT_SELECTOR = "[data-bc-sf]";

    function clamp01(v) {
        return v < 0 ? 0 : v > 1 ? 1 : v;
    }

    function create(root) {
        var reduceMotion = !!(
            window.matchMedia &&
            window.matchMedia("(prefers-reduced-motion: reduce)").matches
        );

        var rafId = 0;
        var inView = false;
        var lastProgress = -1;

        /* ---- 捲動進度 → --bc-sf-p ---- */
        function renderProgress() {
            rafId = 0;

            var rect = root.getBoundingClientRect();
            var vh = window.innerHeight || document.documentElement.clientHeight;

            var travel = rect.height - vh;
            var progress = travel > 0 ? clamp01(-rect.top / travel) : 0;
            if (Math.abs(progress - lastProgress) > 0.0005) {
                lastProgress = progress;
                root.style.setProperty("--bc-sf-p", progress.toFixed(4));
            }
        }

        function frame() {
            rafId = 0;
            renderProgress();
        }

        function requestFrame() {
            if (rafId || reduceMotion) return;
            rafId = window.requestAnimationFrame(frame);
        }

        /* ---- 影片（2026-12-22 起部分格位是 <video>）；進到視窗才播 ---- */
        var videos = root.querySelectorAll("video");

        function playVideos(play) {
            if (reduceMotion) play = false;
            for (var i = 0; i < videos.length; i++) {
                var v = videos[i];
                if (play) {
                    if (v.paused) {
                        var pr = v.play();
                        if (pr && pr.catch) pr.catch(function () {});
                    }
                } else if (!v.paused) {
                    v.pause();
                }
            }
        }

        function onScroll() {
            if (!inView) return;
            requestFrame();
        }

        function onResize() {
            lastProgress = -1;
            requestFrame();
        }

        function onVisibilityChange() {
            if (document.hidden) {
                playVideos(false);
            } else {
                requestFrame();
                if (inView) playVideos(true);
            }
        }

        /* ---- 回頂端 ---- */
        function onBacktopClick(ev) {
            ev.preventDefault();
            window.scrollTo({
                top: 0,
                left: 0,
                behavior: reduceMotion ? "auto" : "smooth",
            });
        }

        /* ---- 初始化 ---- */
        renderProgress();

        window.addEventListener("scroll", onScroll, { passive: true });
        window.addEventListener("resize", onResize);
        window.addEventListener("pageshow", onResize);
        document.addEventListener("visibilitychange", onVisibilityChange);

        var backtop = root.querySelector("[data-bc-sf-top]");
        if (backtop) backtop.addEventListener("click", onBacktopClick);

        if ("IntersectionObserver" in window) {
            var observer = new IntersectionObserver(
                function (entries) {
                    var entry = entries[0];
                    if (!entry) return;
                    inView = entry.isIntersecting;
                    playVideos(inView);
                    if (inView) requestFrame();
                },
                { root: null, rootMargin: "0px", threshold: 0 }
            );
            observer.observe(root);
        } else {
            inView = true;
            requestFrame();
            playVideos(true);
        }
    }

    function initShopFooter() {
        var roots = document.querySelectorAll(ROOT_SELECTOR);
        for (var i = 0; i < roots.length; i++) {
            create(roots[i]);
        }
    }

    function boot() {
        try {
            initShopFooter();
        } catch (err) {
            // 模組失敗不可影響頁面其他區塊：維持第一組靜態照片
            if (window.console && console.warn) {
                console.warn("[bc-shop-footer]", err);
            }
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", boot);
    } else {
        boot();
    }
})();
