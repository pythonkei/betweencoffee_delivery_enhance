/* ============================================================
   bc-mask-hero.js — 首頁頁尾「窗口拼貼」主視覺（.bc-mh）
   2026-11-23 建立｜移植 https://seiwaceramics.com/ja 首頁 .index__hero
   ------------------------------------------------------------------
   掛載：index.html（`/`）頁尾 `.bc-page-content` 之後的 <footer class="bc-mh-footer">
         模板 templates/betweencoffee_delivery/partials/bc_mask_hero.html
         樣式 static/css/bc-mask-hero.css
         （2026-12-12 使用者指示「將 about.html .bc-mh section 移至 index.html
           改成頁尾 footer」⇒ 自 about.html 搬移，程式邏輯未變）
   原站做法：GSAP ScrollTrigger pin 住 .index__hero__meta 一屏，
             onUpdate 把 --fvScrollProgress 寫進 hero，三層遮罩的 img
             translateY = 係數 × progress；每 7s 切 .slide 的 data-position
             （進場層 2.5s 由下往上、離場層往上離場）。
   本檔以原生 JS 重寫（本站沒有 GSAP，也不為單一區塊引入）：
     1) pin      → 完全交給 CSS position:sticky（.bc-mh__meta），
                   JS 不碰版面，所以不需要 spacer／不需重算 pin 距離
     2) progress → rect = hero.getBoundingClientRect()
                   p = clamp01(-rect.top / (rect.height - innerHeight))
                   0＝hero 頂端貼齊視窗；1＝sticky 的 meta 剛好被推到底
                   只寫一個變數 --bmh-p，位移量在 CSS 用 calc() 算
                   （不逐層寫 style，滾動時只有一次 rect 讀取）
                   （≤767px hero＝100svh ⇒ travel 0，p 恆為 0：
                     手機只做 7s 換圖、不做視差，避免一屏內硬位移）
     3) 換圖     → 7000ms 切 data-position（0 ↔ 1）；離開視窗／分頁隱藏
                   暫停並記住剩餘時間；prefers-reduced-motion 不自動換圖
     4) 文字進場 → IntersectionObserver 掛 .is-in（可視 15% 才播），
                   完全離開後移除 ⇒ 再捲回來會重播
     5) 按鈕     → 有 data-bmh-target="top"（index 頁尾模式，2026-12-12 起）時
                   回頁面頂端；否則捲到下一個同層 section（bc_home_service）
   失敗處理：整段包 try/catch，僅 console.warn；data-position="0" 寫在
             markup，JS 掛掉時仍固定顯示第一張（不會兩張疊在一起）。
   ============================================================ */
(function () {
    "use strict";

    var ROOT_SELECTOR = "[data-bc-mh]";
    var CYCLE_DURATION = 7000; // 換圖間隔（原站 7s）
    var MIN_REMAIN = 800; // 暫停後至少再顯示這麼久，避免一恢復就立刻跳
    var IN_RATIO = 0.15; // 文字進場門檻（hero 可視比例）

    function clamp01(v) {
        return v < 0 ? 0 : v > 1 ? 1 : v;
    }

    function create(root) {
        var reduceMotion = !!(
            window.matchMedia &&
            window.matchMedia("(prefers-reduced-motion: reduce)").matches
        );

        var position = root.getAttribute("data-position") === "1" ? 1 : 0;
        var rafId = 0;
        var tickHandle = 0;
        var tickRemaining = CYCLE_DURATION;
        var tickStartedAt = 0;
        var inView = false;
        var lastProgress = -1;

        /* ---- 1) 捲動進度 → --bmh-p ---- */
        function renderProgress() {
            var rect = root.getBoundingClientRect();
            var travel = rect.height - window.innerHeight;
            var progress = travel > 0 ? clamp01(-rect.top / travel) : 0;
            if (Math.abs(progress - lastProgress) < 0.0005) return;
            lastProgress = progress;
            root.style.setProperty("--bmh-p", progress.toFixed(4));
        }

        function frame() {
            rafId = 0;
            renderProgress();
        }

        function requestFrame() {
            if (rafId || reduceMotion) return;
            rafId = window.requestAnimationFrame(frame);
        }

        /* ---- 2) 換圖（CSS 依 data-position 決定哪張顯示、哪張進／離場） ---- */
        function toggle() {
            // 一律以 markup 上的 data-position 為準（外部若直接改屬性也不會不同步）
            var next = root.getAttribute("data-position") === "1" ? 0 : 1;
            position = next;
            root.setAttribute("data-position", String(next));
        }

        function pauseTicker() {
            if (!tickHandle) return;
            window.clearTimeout(tickHandle);
            tickHandle = 0;
            tickRemaining = Math.max(
                MIN_REMAIN,
                tickRemaining - (Date.now() - tickStartedAt)
            );
        }

        function resumeTicker() {
            if (tickHandle || !inView || document.hidden || reduceMotion) return;
            tickStartedAt = Date.now();
            tickHandle = window.setTimeout(function () {
                tickHandle = 0;
                tickRemaining = CYCLE_DURATION;
                toggle();
                resumeTicker();
            }, tickRemaining);
        }

        /* ---- 3) 事件 ---- */
        function onScroll() {
            requestFrame();
        }

        function onVisibilityChange() {
            if (document.hidden) pauseTicker();
            else resumeTicker();
        }

        function onScrollClick(ev) {
            ev.preventDefault();
            // 頁尾模式：下方已無內容 ⇒ 回頁面頂端
            if (root.getAttribute("data-bmh-target") === "top") {
                window.scrollTo({
                    top: 0,
                    behavior: reduceMotion ? "auto" : "smooth",
                });
                return;
            }
            var target = root.nextElementSibling;
            if (!target) return;
            target.scrollIntoView({
                behavior: reduceMotion ? "auto" : "smooth",
                block: "start",
            });
        }

        /* ---- 4) 初始化 ---- */
        root.classList.add("is-armed"); // 先掛才會有進場過渡（JS 失效時文字仍可見）
        renderProgress();

        window.addEventListener("scroll", onScroll, { passive: true });
        window.addEventListener("resize", onScroll);
        document.addEventListener("visibilitychange", onVisibilityChange);

        var scrollButton = root.querySelector("[data-bmh-scroll]");
        if (scrollButton) scrollButton.addEventListener("click", onScrollClick);

        if ("IntersectionObserver" in window) {
            var observer = new IntersectionObserver(
                function (entries) {
                    var entry = entries[0];
                    if (!entry) return;

                    if (entry.intersectionRatio >= IN_RATIO) {
                        root.classList.add("is-in");
                    } else if (!entry.isIntersecting) {
                        root.classList.remove("is-in");
                    }

                    if (entry.isIntersecting === inView) return;
                    inView = entry.isIntersecting;
                    if (inView) {
                        resumeTicker();
                        requestFrame();
                    } else {
                        pauseTicker();
                    }
                },
                { root: null, rootMargin: "0px", threshold: [0, IN_RATIO] }
            );
            observer.observe(root);
        } else {
            // 沒有 IntersectionObserver：直接進場、輪播照跑
            inView = true;
            root.classList.add("is-in");
            resumeTicker();
        }
    }

    function initMaskHero() {
        var roots = document.querySelectorAll(ROOT_SELECTOR);
        for (var i = 0; i < roots.length; i++) {
            create(roots[i]);
        }
    }

    function boot() {
        try {
            initMaskHero();
        } catch (err) {
            // 模組失敗不可影響頁面其他區塊：維持第一張靜態海報
            if (window.console && console.warn) {
                console.warn("[bc-mask-hero]", err);
            }
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", boot);
    } else {
        boot();
    }
})();
