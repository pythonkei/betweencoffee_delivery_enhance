/* ============================================================
   bc-lineup.js — 首頁「推薦頁面」雙卡互動
   2026-10-24 建立（原檔名 bc-recommended-pages.js）
   ------------------------------------------------------------------
   2026-11-22（使用者指示）：模組改名（與 bc-lineup.css 同批）——
   檔案 bc-recommended-pages.js → bc-lineup.js、選擇器 [data-bc-recommended-pages] →
   [data-bc-lineup]、.recommended-pages__link → .bc-lineup__link、
   .recommended-page__bg-video → .bc-lineup-page__bg-video、data-rp-ready →
   data-lineup-ready。行為未變。
   對應原站 union-tec.jp/capability 的 Alpine 元件
   Alpine.data('recommendedPages')（同一頁面的 index.js bundle）：
     - mouseenter：自己被 hover → is-hover-active，
                   其餘卡片 → is-hover-inactive
     - mouseleave：全部移除兩個 class
     - 桌機／行動版佈局切換（原站 watch $store.app.isPcLayout）
       → 清空 hover 狀態，避免殘留 2/3、1/3 寬度
   原站的 clip-path 形狀補間是 GSAP MorphSVG；本檔不重做補間
   —— 寬度／形狀的過渡全部由 bc-lineup.css 的
   transition（clip-path / width / opacity / transform）負責，
   JS 只切 class，行為與原站一致。

   2026-10-25：卡片背景 webp → <video class="bc-lineup-page__bg-video">；
   本檔另外負責「hover 播放、離開暫停」（clear/enter 內），
   以及接近視口才預載（preload 由 none 轉 auto），觸控裝置不下載。

   2026-12-07（使用者指示「bc-lineup section 內的影片，在手機與平板版面應
   自動播放，不需要像桌機版懸停狀態時播放」）：
     · 新增「自動播放模式」＝ 非桌機 hover 版面
       （寬度 < 64rem 的直向堆疊，或裝置不支援 hover 的觸控機）。
     · 該模式在 root 掛 data-lineup-autoplay="1"，CSS
       （bc-lineup.css 同名屬性選擇器）把影片固定在 opacity:1／scale:1，
       外觀等於桌機 hover 完成態；播放／預載改用 IntersectionObserver
       （rootMargin 600px）「進視口才載入＋播放、離開視口暫停」。
     · 桌機（≥64rem 且有 hover）行為完全不變：hover 播放、離開暫停。
     · 斷點／觸控能力改變（旋轉、外接滑鼠）時重新判斷模式（原本只 clear()）。

   2026-12-11（使用者指示）：新增「字帶」（LINE UP ＋ 膠囊照片跑馬燈，移植
   tochigi-nakamura.com 首頁 textSlide 字帶；markup＝partials/bc_lineup_band.html、
   樣式＝bc-lineup.css 尾端 .bc-lineup-band 區塊）。
   本檔只負責「進視口才跑」：IntersectionObserver（rootMargin 200px）切
   [data-bc-lineup-band] 的 .is-running（animation-play-state: paused ⇄ running）；
   prefers-reduced-motion: reduce 時不加 class（CSS 已把動畫整組關掉）。
   字帶雖然長在 [data-bc-lineup] 內，但與雙卡的 hover／影片邏輯無關 ⇒ 在 init() 獨立初始化。
   ============================================================ */
(function () {
  'use strict';

  var ROOT_SELECTOR = '[data-bc-lineup]';
  var LINK_SELECTOR = '.bc-lineup__link';
  var VIDEO_SELECTOR = '.bc-lineup-page__bg-video';
  var ACTIVE = 'is-hover-active';
  var INACTIVE = 'is-hover-inactive';
  var AUTOPLAY_ATTR = 'data-lineup-autoplay';

  /* 2026-12-11：字帶（見檔頭） */
  var BAND_SELECTOR = '[data-bc-lineup-band]';
  var BAND_READY = 'data-lineup-band-ready';
  var REDUCED_QUERY = '(prefers-reduced-motion: reduce)';

  /* 2026-10-25：卡片背景由 webp 圖改為 WebM 影片。<video> 標記為
     preload="none"，接近視口（rootMargin 600px）才由 warmVideo 轉 auto
     並 load()，避免一進站就下載 0.8MB＋2.2MB。

     2026-12-07：hover 播放只在「桌機版面 ＋ 真的有 hover 的裝置」使用；
     其餘（手機／平板直向堆疊、觸控機）走自動播放模式，
     預載與播放都由 IntersectionObserver 控制（見 startAuto）。 */
  var DESKTOP_QUERY = '(min-width: 64rem)';
  var CAN_HOVER =
    typeof window.matchMedia === 'function'
      ? window.matchMedia('(hover: hover) and (pointer: fine)').matches
      : true;

  function videosOf(link) {
    return Array.prototype.slice.call(link.querySelectorAll(VIDEO_SELECTOR));
  }

  function warmVideo(video) {
    if (video.getAttribute('preload') === 'none') {
      video.setAttribute('preload', 'auto');
      video.load();
    }
  }

  function playVideo(video) {
    warmVideo(video);
    video.muted = true;
    var playing = video.play();
    /* 自動播放被政策擋掉時不要讓 promise rejection 變成 console error */
    if (playing && typeof playing.catch === 'function') {
      playing.catch(function () {});
    }
  }

  function setup(root) {
    if (root.getAttribute('data-lineup-ready') === '1') {
      return;
    }
    root.setAttribute('data-lineup-ready', '1');

    var links = Array.prototype.slice.call(
      root.querySelectorAll(LINK_SELECTOR)
    );
    if (!links.length) {
      return;
    }

    var videos = Array.prototype.slice.call(
      root.querySelectorAll(VIDEO_SELECTOR)
    );

    /* 版面斷點（與 bc-lineup.css 的 @media (min-width: 64rem) 同步）；
       不支援 matchMedia 的老瀏覽器視為「非桌機」→ 走自動播放。 */
    var mq =
      typeof window.matchMedia === 'function'
        ? window.matchMedia(DESKTOP_QUERY)
        : null;

    /* 2026-12-07：自動播放模式＝非桌機 hover 版面（見檔頭） */
    function shouldAutoplay() {
      if (!CAN_HOVER) {
        return true;
      }
      return !(mq && mq.matches);
    }

    var autoplay = shouldAutoplay();
    var autoIO = null;
    var warmIO = null;

    function clearHoverClasses() {
      links.forEach(function (link) {
        link.classList.remove(ACTIVE, INACTIVE);
      });
    }

    function pauseAll() {
      videos.forEach(function (video) {
        video.pause();
      });
    }

    /* 桌機 hover：進入卡片才播放該卡、其餘暫停 */
    function enter(current) {
      links.forEach(function (link) {
        var isCurrent = link === current;
        link.classList.toggle(ACTIVE, isCurrent);
        link.classList.toggle(INACTIVE, !isCurrent);
        videosOf(link).forEach(function (video) {
          if (isCurrent) {
            playVideo(video);
          } else {
            video.pause();
          }
        });
      });
    }

    function clear() {
      clearHoverClasses();
      /* 自動播放模式下 mouseleave 不能把影片停掉 */
      if (!autoplay) {
        pauseAll();
      }
    }

    /* 自動播放模式：卡片接近視口（600px）才 preload＋play，
       離開視口暫停 —— 手機一次載兩支影片，不讓它們在頁面下方空轉。 */
    function startAuto() {
      if (autoIO || !videos.length) {
        return;
      }
      if (typeof window.IntersectionObserver !== 'function') {
        videos.forEach(playVideo);
        return;
      }
      autoIO = new window.IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          var list = videosOf(entry.target);
          if (entry.isIntersecting) {
            list.forEach(playVideo);
          } else {
            list.forEach(function (video) {
              video.pause();
            });
          }
        });
      }, { rootMargin: '600px 0px' });
      links.forEach(function (link) {
        autoIO.observe(link);
      });
    }

    function stopAuto() {
      if (!autoIO) {
        return;
      }
      autoIO.disconnect();
      autoIO = null;
    }

    /* 桌機 hover 模式的預載（同 #58 bc-steps-rive 的延遲載入做法） */
    function warmUp() {
      videos.forEach(warmVideo);
    }

    function startHoverWarmUp() {
      if (!videos.length) {
        return;
      }
      if (typeof window.IntersectionObserver !== 'function') {
        warmUp();
        return;
      }
      warmIO = new window.IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            warmUp();
            stopHoverWarmUp();
          }
        });
      }, { rootMargin: '600px 0px' });
      warmIO.observe(root);
    }

    function stopHoverWarmUp() {
      if (!warmIO) {
        return;
      }
      warmIO.disconnect();
      warmIO = null;
    }

    /* 模式切換：載入時、斷點變化（旋轉／外接螢幕）、hover 能力變化 */
    function sync() {
      autoplay = shouldAutoplay();
      if (autoplay) {
        root.setAttribute(AUTOPLAY_ATTR, '1');
        clearHoverClasses();
        stopHoverWarmUp();
        startAuto();
      } else {
        root.removeAttribute(AUTOPLAY_ATTR);
        stopAuto();
        pauseAll();
        startHoverWarmUp();
      }
    }

    links.forEach(function (link) {
      link.addEventListener('mouseenter', function () {
        if (autoplay) {
          return;
        }
        enter(link);
      });
      link.addEventListener('mouseleave', function () {
        if (autoplay) {
          return;
        }
        clear();
      });
    });

    /* 原站 $watch('$store.app.isPcLayout')：斷點切換時重置
       （2026-12-07 起改為 sync()：切到手機／平板版面就直接開始自動播放） */
    if (mq) {
      if (typeof mq.addEventListener === 'function') {
        mq.addEventListener('change', sync);
      } else if (typeof mq.addListener === 'function') {
        mq.addListener(sync);
      }
    }

    sync();
  }

  /* 2026-12-11：字帶只管「跑不跑」——CSS 預設 animation-play-state: paused，
     進視口（前後各留 200px）才加 .is-running 讓 25s 橫移＋5s 滾字跑起來，
     離開視口移除 ⇒ 使用者停在頁面上方時，下方 10 個 item 不會空轉。 */
  function prefersReducedMotion() {
    return (
      typeof window.matchMedia === 'function' &&
      window.matchMedia(REDUCED_QUERY).matches
    );
  }

  /* 字帶的圖片在 markup 是 loading="lazy"，但 .bc-lineup-band 是 overflow:hidden，
     被裁切在可視範圍外的 item（第 4、5 張）intersection 永遠是空 ⇒ 瀏覽器不會載入，
     直到橫移動畫把它們推進來才補圖（會看到灰底膠囊一閃）。
     做法：字帶接近視口時（同一個 observer）把場內 <img> 轉成 eager，並用 new Image()
     預熱 HTTP 快取；預熱後真正進畫面時直接命中快取。 */
  function warmBandImages(band) {
    Array.prototype.forEach.call(band.querySelectorAll('img'), function (img) {
      if (img.getAttribute('loading') === 'lazy') {
        img.setAttribute('loading', 'eager');
      }
      if (!img.getAttribute('data-band-warmed')) {
        img.setAttribute('data-band-warmed', '1');
        var warm = new window.Image();
        warm.src = img.currentSrc || img.src;
      }
    });
  }

  function setupBand(band) {
    if (band.getAttribute(BAND_READY) === '1') {
      return;
    }
    band.setAttribute(BAND_READY, '1');

    /* 偏好減少動態：CSS 的 @media 已 animation: none ⇒ 不加 class（靜止顯示） */
    if (prefersReducedMotion()) {
      return;
    }

    /* 沒有 IntersectionObserver 的老瀏覽器：直接長跑，不做視口判斷 */
    if (typeof window.IntersectionObserver !== 'function') {
      band.classList.add('is-running');
      warmBandImages(band);
      return;
    }

    var io = new window.IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        entry.target.classList.toggle('is-running', entry.isIntersecting);
        if (entry.isIntersecting) {
          warmBandImages(entry.target);
        }
      });
    }, { rootMargin: '200px 0px' });
    io.observe(band);
  }

  function init() {
    Array.prototype.forEach.call(
      document.querySelectorAll(ROOT_SELECTOR),
      setup
    );
    Array.prototype.forEach.call(
      document.querySelectorAll(BAND_SELECTOR),
      setupBand
    );
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
