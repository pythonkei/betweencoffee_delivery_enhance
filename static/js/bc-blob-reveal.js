/* ============================================================
   bc-blob-reveal.js — union-tec.jp「homeCompanyOfficeRecruit」移植
   2026-11-22 建立（使用者指示：同設計效果＋互動效果套用到 about.html，
                        位置＝.bc-fujiya-photo 正上方）
   ------------------------------------------------------------------
   掛載：about.html extra_scripts（?v=20261122a）
         ＋ partials/bc_blob_reveal.html（class 全部 .bc-br__*）
   原站是什麼：
     Alpine component「homeCompanyOfficeRecruit」＋ Lenis 平滑捲動 ＋
     GSAP（clip-path scale／fade-in-lr）＋ IntersectionObserver。
     本檔以原生 JS 重寫，不引入 Alpine／Lenis／GSAP。
   本模組做四件事（數值全部取自原站 bundle，非估算）：
     1) 膠囊 clip-path 收合
        p = (vh − 區塊top) / (區塊高 + vh)        ← 原站 ScrollPosition「p」
        clipP = clamp01(invLerp(−0.5, 0.25, p))
        scale = maxCover × (1 − clipP)           ← 原站 scaleRange {maxCover → 0}
        maxCover：64 次二分搜尋 + SVGPathElement.isPointInFill
                   （路徑四角都被填滿時的最小 scale；任何視窗比例都「剛好滿版」）
        transform = translate(0 0) translate(.5 .5) scale(k, k×yFactor)
                    translate(−.5 −.5) scale(1/463, 1/320)
     2) 黑遮罩與背景照
        cover.opacity  = 1 − clamp01(invLerp(−0.5, −0.25, p))    （70% → 0）
        bgImg.scale    = 1 + clipP × 0.2                        （1 → 1.2）
        背景層 .is-in  = p > −0.75（原站 C6 / COR_THRESHOLD，0.5s opacity）
     3) 兩顆巨型膠囊連結：−0.5 < p < −0.2 才顯示，首次進場逐顆遞延 80ms 加 .is-in
     4) 三張膠囊照輪播：4000ms 一輪、650ms 交接
        next.add(is-in, is-appearing) → cur.remove(is-in).add(is-out)
        → 650ms 後 cur.remove(is-out)、next.remove(is-appearing)
        （原站 m0 timer + setTimeout(e=650)；離開視窗／分頁隱藏會暫停並記住剩餘時間）
   效能：rAF 只在捲動中跑、收斂即停；尺寸變更（resize）才重算 maxCover。
   ============================================================ */
(function () {
    "use strict";

    var ROOT_SELECTOR = "[data-bc-blob-reveal]";
    var SVG_NS = "http://www.w3.org/2000/svg";

    // 原站 L6：膠囊路徑座標尺寸
    var PATH_SIZE = { width: 463, height: 320 };

    // 原站時間軸（homeCompanyOfficeRecruit.init 內的門檻）
    var ACTIVE_FROM = -0.75; // 背景層 is-in
    var LINK_FROM = -0.5; // 連結淡入窗起點
    var LINK_TO = -0.2; // 連結淡入窗終點
    var COVER_FROM = -0.5; // 黑遮罩 70% → 0
    var COVER_TO = -0.25;
    var CLIP_FROM = -0.5; // 膠囊 maxCover → 0
    var CLIP_TO = 0.25;
    var PIC_MAX_SCALE = 0.2; // 背景照 1 → 1.2
    var LINK_STAGGER = 80; // 原站 R6
    var ROTATE_DURATION = 4000; // 原站 m0 duration
    var APPEAR_DELAY = 650; // 原站 e

    // ---- 數學 ----
    function clamp01(v) {
        return v < 0 ? 0 : v > 1 ? 1 : v;
    }
    function invLerp(a, b, v) {
        return a === b ? 0 : (v - a) / (b - a);
    }

    // 原站 ScrollPosition「p」：區塊頂端碰到視窗底（0）→ 完全離開（1）；可為負值
    function elementProgress(el) {
        var vh = window.innerHeight || 1;
        var rect = el.getBoundingClientRect();
        var h = rect.height || 1;
        return (vh - rect.top) / (h + vh);
    }


    /* ------------------------------------------------------------
       clip-path 控制器（對應原站 Cn + P4 + M6 + so + S6 + A4）
       ------------------------------------------------------------ */
    function createClipController(pathEl, viewportEl) {
        var ghostSvg = document.createElementNS(SVG_NS, "svg");
        ghostSvg.style.cssText =
            "position:absolute;width:0;height:0;overflow:hidden;pointer-events:none;";
        var ghostPath = document.createElementNS(SVG_NS, "path");
        ghostSvg.appendChild(ghostPath);
        document.body.appendChild(ghostSvg);

        var maxCover = 1;
        var lastK = null;

        function yFactor(vw, vh) {
            return (vw * PATH_SIZE.height) / (Math.max(vh, 1) * PATH_SIZE.width);
        }

        // 四個角都被填滿的最小 scale（原站 M6：先倍增找上界，再 64 次二分）
        function computeMaxCover(vw, vh) {
            var W = PATH_SIZE.width;
            var H = PATH_SIZE.height;
            var yf = yFactor(vw, vh);
            var corners = [[0, 0], [1, 0], [1, 1], [0, 1]];

            function covers(k) {
                if (!(k > 0)) return false;
                for (var i = 0; i < corners.length; i++) {
                    var px = W * ((corners[i][0] - 0.5) / k + 0.5);
                    var py = H * ((corners[i][1] - 0.5) / (k * yf) + 0.5);
                    var inside = false;
                    try {
                        inside = ghostPath.isPointInFill(new DOMPoint(px, py));
                    } catch (e) {
                        inside = false;
                    }
                    if (!inside) return false;
                }
                return true;
            }

            var hi = 1e-6;
            var guard = 0;
            while (!covers(hi) && hi < 1e9 && guard++ < 48) hi *= 2;
            if (!covers(hi)) return hi;
            var lo = 1e-9;
            if (covers(lo)) return lo;
            for (var n = 0; n < 64; n++) {
                var mid = (lo + hi) / 2;
                if (covers(mid)) hi = mid;
                else lo = mid;
            }
            return hi;
        }

        function refresh() {
            ghostPath.setAttribute("d", pathEl.getAttribute("d") || "");
            var vw = viewportEl.clientWidth || window.innerWidth;
            var vh = viewportEl.clientHeight || window.innerHeight;
            maxCover = Math.max(computeMaxCover(vw, vh), 1);
            lastK = null;
        }

        // k = 膠囊寬度 / 視窗寬度（1.27 ≈ 剛好滿版；0 = 消失）
        function applyScale(k) {
            var vw = viewportEl.clientWidth || window.innerWidth;
            var vh = viewportEl.clientHeight || window.innerHeight;
            var scale = k > 0 ? k : 0;
            if (lastK !== null && Math.abs(scale - lastK) < 0.0005) return;
            lastK = scale;
            var yf = yFactor(vw, vh);
            pathEl.setAttribute(
                "transform",
                "translate(0 0) translate(0.5 0.5) scale(" +
                    scale +
                    " " +
                    scale * yf +
                    ") translate(-0.5 -0.5) scale(" +
                    1 / PATH_SIZE.width +
                    " " +
                    1 / PATH_SIZE.height +
                    ")"
            );
        }

        refresh();
        return {
            refresh: refresh,
            applyScale: applyScale,
            getMaxCover: function () {
                return maxCover;
            }
        };
    }

    /* ------------------------------------------------------------
       初始化
       ------------------------------------------------------------ */
    function initBlobReveal() {
        var root = document.querySelector(ROOT_SELECTOR);
        if (!root) return;

        var el = {
            stage: root.querySelector("[data-br-stage]"),
            bg: root.querySelector("[data-br-bg]"),
            bgImg: root.querySelector("[data-br-bg-img]"),
            cover: root.querySelector("[data-br-cover]"),
            links: root.querySelector("[data-br-links]"),
            linkItems: root.querySelectorAll("[data-br-link]"),
            feature: root.querySelector("[data-br-feature]"),
            media: root.querySelectorAll("[data-br-media]"),
            clipPath: root.querySelector("[data-br-clip-path]")
        };
        if (!el.stage || !el.bg || !el.bgImg || !el.cover) return;
        if (!el.links || !el.feature || !el.clipPath) return;
        if (el.media.length < 2 || !el.linkItems.length) return;

        var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        var controller = createClipController(el.clipPath, el.stage);

        var staggered = false;
        var inView = false;
        var rafId = 0;
        var lastCover = -1;
        var lastBgScale = -1;

        // ---- 輪播（原站 m0：loop / duration 4000 / onComplete 換圖） ----
        var index = 0;
        var tickHandle = 0;
        var tickRemaining = ROTATE_DURATION;
        var tickStartedAt = 0;
        var lastCycleAt = 0;

        function cycleTo(next) {
            // 防連發：暫停／恢復時剩餘時間可能趨近 0，最短間隔＝交接時間
            var now = performance.now();
            if (now - lastCycleAt < APPEAR_DELAY) return;
            lastCycleAt = now;

            var cur = el.media[index];
            var nxt = el.media[next];
            if (!cur || !nxt) return;

            // 原站：下一張若還掛著 is-out，先拔掉並強制 reflow，進場動畫才會重播
            if (nxt.classList.contains("is-out")) {
                nxt.classList.remove("is-out");
                void nxt.offsetWidth;
            }
            cur.classList.remove("is-in");
            cur.classList.add("is-out");
            nxt.classList.add("is-in", "is-appearing");
            window.setTimeout(function () {
                cur.classList.remove("is-out");
                nxt.classList.remove("is-appearing");
            }, APPEAR_DELAY);
            index = next;
        }

        function scheduleTick(ms) {
            window.clearTimeout(tickHandle);
            tickRemaining = Math.max(0, ms);
            tickStartedAt = performance.now();
            tickHandle = window.setTimeout(function () {
                tickHandle = 0;
                cycleTo((index + 1) % el.media.length);
                scheduleTick(ROTATE_DURATION);
            }, tickRemaining);
        }

        function pauseTicker() {
            if (!tickHandle) return;
            window.clearTimeout(tickHandle);
            tickHandle = 0;
            tickRemaining = Math.max(0, tickRemaining - (performance.now() - tickStartedAt));
        }

        function resumeTicker() {
            if (reduceMotion || tickHandle) return;
            scheduleTick(tickRemaining || ROTATE_DURATION);
        }

        function render() {
            var p = elementProgress(el.feature);

            // 1) 背景層出現（p > −0.75）
            el.bg.classList.toggle("is-in", p > ACTIVE_FROM);

            // 2) 兩顆巨型膠囊連結（−0.5 < p < −0.2；首次進場逐顆遞延 80ms）
            var inLinkWindow = p > LINK_FROM && p < LINK_TO;
            el.links.classList.toggle("is-in", inLinkWindow);
            if (inLinkWindow && !staggered) {
                staggered = true;
                for (var i = 0; i < el.linkItems.length; i++) {
                    (function (node, delay) {
                        window.setTimeout(function () {
                            node.classList.add("is-in");
                        }, delay);
                    })(el.linkItems[i], i * LINK_STAGGER);
                }
            }

            // 3) 黑遮罩 70% → 0（照片變亮）
            var coverOpacity = 1 - clamp01(invLerp(COVER_FROM, COVER_TO, p));
            if (Math.abs(coverOpacity - lastCover) > 0.002) {
                lastCover = coverOpacity;
                el.cover.style.opacity = String(coverOpacity);
            }

            // 4) 膠囊 scale maxCover → 0；背景照同時 1 → 1.2 倍
            var clipP = clamp01(invLerp(CLIP_FROM, CLIP_TO, p));
            controller.applyScale(controller.getMaxCover() * (1 - clipP));
            var bgScale = 1 + clipP * PIC_MAX_SCALE;
            if (Math.abs(bgScale - lastBgScale) > 0.002) {
                lastBgScale = bgScale;
                el.bgImg.style.transform = "translate3d(0, 0, 0) scale(" + bgScale + ")";
            }
        }

        function frame() {
            rafId = 0;
            render();
        }

        function requestFrame() {
            if (!rafId) rafId = window.requestAnimationFrame(frame);
        }

        /* ---- 事件：捲動 / resize / 可視範圍 / 分頁隱藏 ---- */
        function onScroll() {
            requestFrame();
            // 輪播只在區塊可見時跑（原站同樣由 IntersectionObserver 控制起停）
            if (inView) resumeTicker();
        }

        var resizeHandle = 0;
        function onResize() {
            window.clearTimeout(resizeHandle);
            resizeHandle = window.setTimeout(function () {
                controller.refresh();
                render();
            }, 120);
        }

        function onVisibilityChange() {
            if (document.hidden) {
                pauseTicker();
                return;
            }
            if (inView) resumeTicker();
            requestFrame();
        }

        // 可視範圍：區塊進入 → 開始輪播；離開 → 暫停（原站同邏輯）
        if (typeof window.IntersectionObserver === "function") {
            var observer = new IntersectionObserver(
                function (entries) {
                    var entry = entries[0];
                    inView = !!(entry && entry.isIntersecting);
                    if (inView) {
                        resumeTicker();
                        render();
                    } else {
                        pauseTicker();
                    }
                },
                { root: null, rootMargin: "0px", threshold: 0 }
            );
            observer.observe(el.feature);
        } else {
            inView = true;
            resumeTicker();
        }

        window.addEventListener("scroll", onScroll, { passive: true });
        window.addEventListener("resize", onResize);
        document.addEventListener("visibilitychange", onVisibilityChange);

        // JS 啟動後才把連結交給 .is-in 接管（JS 沒跑 → 連結維持可見）
        root.classList.add("is-live");
        if (el.media[0]) el.media[0].classList.add("is-in");
        render();
    }

    function boot() {
        try {
            initBlobReveal();
        } catch (err) {
            // 模組失敗不可影響整頁：僅記錄，畫面維持 clipPath 的靜態 fallback
            if (window.console && console.warn) console.warn("[bc-blob-reveal]", err);
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", boot);
    } else {
        boot();
    }
})();
