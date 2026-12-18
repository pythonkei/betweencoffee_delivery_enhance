/* ============================================================
   bc-coffee-scroll.js — /coffee/<id>/ 頁尾「推薦其他咖啡」跑馬列
   2026-12-15 建立（bc-coffee-scroll.css 搭配檔）
   ------------------------------------------------------------------
   來源：iwatetown-sdgs.jp 的 .js-text-scroll（preload.js → Ws()，
         2026-12-15 解讀）。原站是 Web Animations API 無限平移 ＋
         把單筆複製到填滿 2 × 視窗寬 ＋ hover 暫停 ＋ 進出視窗 play/pause；
         本檔照同一套邏輯重寫成獨立小模組（不引入任何函式庫）。

   [流程] 每一列（.bc-coffee-scroll__row）：
     ① 量單筆寬（getBoundingClientRect，含 padding-right）→ 往右複製到
        「總寬 ≥ 視窗寬 + 單筆寬」（軌道扣掉一個循環位移量後仍蓋得滿整列；
        原站寫 2 × 視窗寬，但單筆比 2 × 視窗寬時（手機）會只複製 1 份而露空）；
        複本 aria-hidden="true"、內部連結 tabindex="-1"
     ② WAAPI：位移量＝單筆寬（原站的 f），translate3d(0 → -單筆寬)
        （.is-reverse 列改 margin-left -單筆寬 ＋ 0 → +單筆寬）；
        duration = 單筆寬 / 0.04 ms（＝ 40px/s，同原站 e=.04）、linear、
        iterations Infinity、delay = 列序 × 50ms、fill backwards
     ③ 滑鼠移入列 → pause、移出 → play（僅可 hover 裝置）
     ④ IntersectionObserver：列離開視窗 pause、進入 play
     ⑤ 滑鼠位置決定填色層方向（CSS 的 .is-fill-top）：滑鼠在列的上半 →
        由下往上長（移除）、下半 → 由上往下長（加上）；同原站「對側長出」
     ⑥ resize（400ms debounce）→ 拆掉複本與動畫後重建（原站同為 resize 重建）
   [退化] prefers-reduced-motion: reduce 或沒有 WAAPI → 完全不做動畫，
         維持 CSS 靜態顯示的一筆（連結可點、hover 填色仍由 CSS 負責）。
   [注意] 複本以 baseHTML 字串重建，故內容不可帶 id、也不綁事件。
   [範圍] 找不到 .bc-coffee-scroll__row（其他頁面）→ 直接 return。
   ============================================================ */
(function () {
  'use strict';

  var ROW_SELECTOR = '.bc-coffee-scroll__row';
  var TRACK_SELECTOR = '.bc-coffee-scroll__track';
  var ITEM_SELECTOR = '.bc-coffee-scroll__item';
  var REVERSE = 'is-reverse';
  var FILL_TOP = 'is-fill-top';
  /* 原站常數：速度 0.04px/ms、列序延遲 50ms */
  var SPEED = 0.04;
  var DELAY_STEP = 50;
  var RESIZE_DEBOUNCE = 400;

  var rows = document.querySelectorAll(ROW_SELECTOR);
  if (!rows.length) {
    return;
  }

  var reduceMotion =
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var canAnimate =
    typeof window.Element !== 'undefined' &&
    typeof window.Element.prototype.animate === 'function';

  if (reduceMotion || !canAnimate) {
    return; /* 靜態一筆即可 */
  }

  var finePointer =
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  var state = [];

  for (var i = 0; i < rows.length; i++) {
    initRow(rows[i], i);
  }

  function initRow(row, index) {
    var track = row.querySelector(TRACK_SELECTOR);
    if (!track || !track.querySelector(ITEM_SELECTOR)) {
      return;
    }

    var item = {
      row: row,
      track: track,
      baseHTML: track.innerHTML,
      index: index,
      anim: null,
      visible: true,
      pauseHover: false
    };

    state.push(item);

    bindPointer(item);
    observe(item);
    setup(item);
  }

  /* ── 量單筆寬（含 padding-right：getBoundingClientRect 為 border-box） ── */
  function measureUnit(track) {
    var items = track.querySelectorAll(ITEM_SELECTOR);
    var unit = 0;
    for (var i = 0; i < items.length; i++) {
      var rect = items[i].getBoundingClientRect();
      if (!rect.width) {
        return 0; /* 尚未 layout（例如祖先 display:none）→ 留待 resize 再試 */
      }
      unit += Math.round(rect.width);
    }
    return unit;
  }

  function teardown(item) {
    if (item.anim) {
      item.anim.cancel();
      item.anim = null;
    }
    item.track.innerHTML = item.baseHTML;
    item.track.style.marginLeft = '';
  }

  function setup(item) {
    teardown(item);

    var track = item.track;
    var unit = measureUnit(track);
    if (!unit) {
      return;
    }

    var need = window.innerWidth + unit;
    var copies = 1;
    while (unit * copies < need) {
      track.insertAdjacentHTML('beforeend', item.baseHTML);
      copies++;
    }

    /* 複本對讀屏與 Tab 隱藏（同原站） */
    var items = track.children;
    for (var i = 1; i < items.length; i++) {
      items[i].setAttribute('aria-hidden', 'true');
      var link = items[i].querySelector('a');
      if (link) {
        link.setAttribute('tabindex', '-1');
      }
    }

    var step = unit; /* 循環一次的位移量＝單筆寬（原站的 f；不是整條總寬） */
    var reverse = track.classList.contains(REVERSE);
    var from;
    var to;

    if (reverse) {
      /* 反向列（同原站 .is-reverse）：margin-left 先左移「單筆寬」，
         動畫 translate3d(0) → translate3d(+單筆寬) ⇒ 視覺上往右跑一格；
         內容已複製到 ≥ 2 × 視窗寬，故整段過程都蓋得滿整列。
         ※ 位移量用總寬會讓軌道起點落到 [-總寬, 0]、整列變空白。 */
      track.style.marginLeft = '-' + step + 'px';
      from = 'translate3d(0,0,0)';
      to = 'translate3d(' + step + 'px,0,0)';
    } else {
      from = 'translate3d(0,0,0)';
      to = 'translate3d(-' + step + 'px,0,0)';
    }

    item.anim = track.animate(
      [{ transform: from }, { transform: to }],
      {
        duration: Math.max(step / SPEED, 1),
        delay: item.index * DELAY_STEP,
        easing: 'linear',
        iterations: Infinity,
        fill: 'backwards'
      }
    );

    sync(item);
  }

  /* ── 只有「在視窗內且沒被 hover」才播放 ── */
  function sync(item) {
    if (!item.anim) {
      return;
    }
    if (item.visible && !item.pauseHover) {
      item.anim.play();
    } else {
      item.anim.pause();
    }
  }

  function observe(item) {
    if (!('IntersectionObserver' in window)) {
      return;
    }
    var observer = new IntersectionObserver(function (entries) {
      for (var e = 0; e < entries.length; e++) {
        item.visible = entries[e].isIntersecting;
      }
      sync(item);
    });
    observer.observe(item.row);
  }

  /* ── 滑鼠：hover 暫停 ＋ 決定填色層從上或下長出 ── */
  function bindPointer(item) {
    var row = item.row;

    row.addEventListener('mouseenter', function (event) {
      if (finePointer) {
        item.pauseHover = true;
        sync(item);
      }
      setFillOrigin(item, event);
    });

    row.addEventListener('mousemove', function (event) {
      setFillOrigin(item, event);
    });

    row.addEventListener('mouseleave', function () {
      item.pauseHover = false;
      sync(item);
    });
  }

  function setFillOrigin(item, event) {
    var rect = item.row.getBoundingClientRect();
    var isBottomHalf = event.clientY > rect.top + rect.height / 2;
    /* 下半 → 由「上」往下長（原站 .is-top → transform-origin: left top） */
    item.row.classList.toggle(FILL_TOP, isBottomHalf);
  }

  /* ── resize 重建（尺寸、複本數、總寬都會變） ── */
  var resizeTimer = null;

  window.addEventListener('resize', function () {
    if (resizeTimer) {
      window.clearTimeout(resizeTimer);
    }
    resizeTimer = window.setTimeout(function () {
      for (var s = 0; s < state.length; s++) {
        setup(state[s]);
      }
    }, RESIZE_DEBOUNCE);
  });
})();
