/* ============================================================
   bc-blob-motion.js — baron.bar 首頁兩組 SVG 動畫（taste／pulse）播放控制
   2026-12-28 建立（使用者指示：套到 about.html，位置＝who 段下方）
   ------------------------------------------------------------------
   掛載：about.html extra_scripts（?v=20261228b）
         ＋ partials/bc_blob_motion.html（.bc-bm／[data-bc-bm]）
   原站怎麼做：baron.bar 是 Next.js＋framer-motion，taste SVG 用
     onViewportEnter → 才把 SMIL animateMotion 掛進 DOM（離開就卸下）；
     其餘（脈動圈／果凍／呼吸）是 framer-motion 的 infinite tween。
   本檔只做一件事＝播放控制（不動任何幾何／數值）：
     1) SMIL（6 隻小 blob 沿路徑游）：SVG 一進 DOM 就會自己跑 ⇒ 先
        svg.pauseAnimations()，進視口才 unpauseAnimations()
     2) CSS keyframes（脈動圈／果凍／呼吸）：CSS 預設 paused，進視口時
        對 section 加 .is-in 才跑
     3) IntersectionObserver（threshold 0.15）＝原站 onViewportEnter／
        onViewportLeave 的等價物：離開視口就停，畫面外不重繪
     4) prefers-reduced-motion: reduce ⇒ 收檔即 return，全程不播
        （CSS 同媒體查詢會把圈圈藏起來）
   效能：沒有 rAF、沒有 scroll listener，只有一份觀察器；
         不要在捲動時另外量 rect（本模組不需要）。
   ============================================================ */
(function () {
  'use strict';

  var root = document.querySelector('[data-bc-bm]');
  if (!root) {
    return;
  }

  var svgs = root.querySelectorAll('svg');
  var reduce = window.matchMedia
    ? window.matchMedia('(prefers-reduced-motion: reduce)')
    : null;

  function playSvgs(playing) {
    for (var i = 0; i < svgs.length; i++) {
      var svg = svgs[i];
      if (typeof svg.pauseAnimations !== 'function') {
        continue;
      }
      if (playing) {
        svg.unpauseAnimations();
      } else {
        svg.pauseAnimations();
      }
    }
  }

  // 減少動態：SMIL 停在第 0 格、CSS 動畫保持 paused（永不 .is-in）
  function reduced() {
    return !!(reduce && reduce.matches);
  }

  function start() {
    if (reduced()) {
      stop();
      return true;
    }
    root.classList.add('is-in');
    playSvgs(true);
    return true;
  }

  function stop() {
    root.classList.remove('is-in');
    playSvgs(false);
  }

  // SVG 解析完就開始跑 SMIL ⇒ 先停住，等進視口再放
  stop();

  if (!('IntersectionObserver' in window)) {
    if (!reduced()) {
      start();
    }
    return;
  }

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        start();
      } else {
        stop();
      }
    });
  }, { threshold: 0.15 });

  observer.observe(root);

  // 地雷：SVG 一進 DOM 就 pauseAnimations() 的第一拍有時會被「document 時間軸
  // 開始」蓋掉（實測 reduced-motion 下 3.5s 後仍是 unlocked）⇒ load 後再壓一次。
  // 非 reduced 的情況 observer 的首次回呼已經會 stop()，這裡只補保險。
  if (window.addEventListener) {
    window.addEventListener('load', function () {
      if (!root.classList.contains('is-in')) {
        playSvgs(false);
      }
    });
  }
})();
