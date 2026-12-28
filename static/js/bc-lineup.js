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

   2026-12-26（使用者指示）：新增「LINE UP 大標」捲動 scrub（移植 beevrac.fr
   首頁 .slider-products 內 c-section-title.section-title；markup＝
   partials/bc_lineup_title.html、樣式＝bc-lineup.css 尾端 .bc-lineup-title 區塊、
   字型＝bc-fonts.css 的 Cubao／Primed）。原站是 GSAP + ScrollTrigger（scrub），
   本檔不用 GSAP ⇒ 原生 scroll(passive) + rAF → 寫每列 translate3d；
   進度換算／三段（進場 0–40%、停住 40–60%、離場 60–100%）見下方 setupTitle 註解。
   setupTitle 獨立於雙卡／字帶邏輯，在 init() 另外跑。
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

  /* 2026-12-26：大標 LINE UP（見檔頭） */
  var TITLE_SELECTOR = '[data-bc-lineup-title]';
  var TITLE_TEXT_SELECTOR = '[data-bc-lineup-title-text]';
  var TITLE_READY = 'data-lineup-title-ready';
  /* 原站 SectionTitle.js：每行字數上限 13、每 3 份一份實心（m） */
  var TITLE_LINE_CHARS = 13;
  var TITLE_MAIN_EVERY = 3;
  /* 2026-12-28 使用者：「速度太慢、幾乎在頁面頂端才觸發」⇒
     進場段改成「大標剛進畫面就開始、視口中段前跑完」：
     bottom 到 0.95 視口高 → 0.45 視口高（＝0.5 視口高的捲動距離；
     原站換算值為 0.85 視口高 → 底部越過視口頂再 20%h，約 0.89 視口高）。 */
  var TITLE_START_VH = 0.95;
  var TITLE_TRAVEL_VH = 0.5;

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

  /* ------------------------------------------------------------
     2026-12-26：大標 LINE UP（.bc-lineup-title）捲動 scrub
     ------------------------------------------------------------
     移植 beevrac.fr 的 SectionTitle（GSAP ScrollTrigger，scrub）。
     本專案不用 GSAP ⇒ 原生：scroll（passive）→ requestAnimationFrame
     → 寫每列 translate3d（值沒變就不寫 style）。

     原站 timeline（ease: power1.inOut ＝ 本檔 titleQuadInOut）換算成
     整條進度 0..1 後是 3 段：
       [a] 0→40%：x 由 dir*100vw → 0            （進場，由畫面外滑入）
       [b] 40→60%：x = 0                        （停住，中央實心字對正）
       [c] 60→100%：x 0 → -dir*100vw            （離場，滑出另一邊）
     dir：列索引偶數 → -1（左進、右出）；奇數 → +1（右進、左出）。
     原站觸發範圍（e＝大標、h＝高）：
       初始在視口下半（n=true ）：start「bottom → 85%」、end「bottom + 20%h → 0」
       初始在視口上半（n=false）：start「top - 50%h → 0」、end「bottom + 20%h → 5%」
     2026-12-28 使用者：「動畫速度太慢、幾乎在頁面頂端才觸發」⇒
       n=true 改成 bottom 0.95 視口高 → 0.45 視口高（TITLE_START_VH／
       TITLE_TRAVEL_VH，捲動距離 0.5vh，原本約 0.89vh）；位移量也改為
       「整數個實心週期」⇒ 跑完停在畫面上時實心字仍對正中央。
     n=false 時不跑 [a] 進場（元素已在畫面內）⇒ 整段就是 0 → dir 的離場。

     效能：IntersectionObserver（rootMargin 300px）進視口才掛 scroll
     listener、離開就拆；resize 150ms debounce 重算份數；
     prefers-reduced-motion ⇒ 只拆字、不位移（CSS transform 鎖 none，
     靜態置中，仍保留「中央實心＋兩側空心」外觀）。
     ------------------------------------------------------------ */
  function titleQuadInOut(p) {
    return p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
  }

  /* 原站斷行規則（每行上限 13 字）：① 純運算符詞併入下一個詞
     ② 相鄰詞合併到不超過 13 字 ③ 結尾純標點行併回上一行。
     本頁「LINE UP」→ ["LINE UP"]（單行；沿用原站演算法，日後改字不用改碼）。 */
  function titleSplitLines(text) {
    var words = String(text || '')
      .trim()
      .split(/\s+/);
    var tokens = [];
    var lines = [];
    var i;
    var w;
    var next;
    for (i = 0; i < words.length; i += 1) {
      w = words[i];
      next = words[i + 1];
      if (
        next &&
        /^[&+\-–]+$/.test(w) &&
        (w + ' ' + next).length <= TITLE_LINE_CHARS
      ) {
        tokens.push(w + ' ' + next);
        i += 1;
      } else {
        tokens.push(w);
      }
    }
    for (i = 0; i < tokens.length; i += 1) {
      w = tokens[i];
      if (!lines.length) {
        lines.push(w);
        continue;
      }
      var merged = lines[lines.length - 1] + ' ' + w;
      if (!/^[&+\-–]\s/.test(w) && merged.length <= TITLE_LINE_CHARS) {
        lines[lines.length - 1] = merged;
      } else {
        lines.push(w);
      }
    }
    if (lines.length > 1 && /^[.,;:!?…»]+$/.test(lines[lines.length - 1])) {
      var tail = lines.pop();
      lines[lines.length - 1] += ' ' + tail;
    }
    return lines.length ? lines : [String(text || '').trim()];
  }

  /* 一份字的步距＝字寬 + CSS column-gap（量不到 gap 就當 0）。
     字寬用 offsetWidth 而非 getBoundingClientRect：外層 .bc-lineup-title__title
     有 rotate(-1deg)，bbox 是旋轉後的軸對齊外框、會偏寬 ~3px（位移量跟著偏）。 */
  function titleStep(copy, row) {
    var cs = window.getComputedStyle(row);
    var gap = parseFloat(cs.columnGap);
    if (!(gap >= 0)) {
      gap = parseFloat(cs.gap) || 0;
    }
    return copy.offsetWidth + gap;
  }

  /* 原站 computeSpansPerSide：左右各 perSide 份，總共 2*perSide+1 份。
     perSide = ceil(視口寬 × 2.5 ÷ 步距 ÷ 2)，再向上取 3 的倍數
     （下限 3）⇒ 字列寬至少 2.5 個視口，滑動時不會露邊。 */
  function titleSpansPerSide(step) {
    if (!(step > 0)) {
      return TITLE_MAIN_EVERY;
    }
    var perSide = Math.ceil((window.innerWidth * 2.5) / step / 2);
    perSide = Math.ceil(perSide / TITLE_MAIN_EVERY) * TITLE_MAIN_EVERY;
    return Math.max(perSide, TITLE_MAIN_EVERY);
  }

  function setupTitle(root) {
    var titleEl = root.querySelector(TITLE_TEXT_SELECTOR);
    if (!titleEl || root.getAttribute(TITLE_READY) === '1') {
      return;
    }
    var raw = String(titleEl.textContent || '').trim();
    if (!raw) {
      return;
    }

    var rows = [];
    var lastX = [];
    /* 起／終位移（px）：整數個「實心週期」⇒ 兩端都停在實心字置中的相位 */
    var titleShift = 0;
    var reduced = prefersReducedMotion();
    var startBelow = false;
    var rafId = 0;
    var scrollBound = false;

    /* 建構：.bc-lineup-title__sr（讀屏原文字）＋每行複製 2*perSide+1 份，
       每 3 份一份 .is-main（正中央 i === perSide 一定是實心）。 */
    function buildTitle() {
      var lines = titleSplitLines(raw);
      titleEl.textContent = '';

      var sr = document.createElement('span');
      sr.className = 'bc-lineup-title__sr';
      sr.textContent = raw;
      titleEl.appendChild(sr);

      /* 量測列：拿「真實字型」的一份字寬＋CSS 的 gap（先量再整批複製，
         字型未就緒時由呼叫端等 document.fonts.ready 再進來） */
      var probeRow = document.createElement('span');
      probeRow.className = 'line';
      var probeCopy = document.createElement('span');
      probeCopy.textContent = lines[0];
      probeRow.appendChild(probeCopy);
      titleEl.appendChild(probeRow);
      var step = titleStep(probeCopy, probeRow);
      var perSide = titleSpansPerSide(step);
      /* 2026-12-28：位移由「一個視口寬」改為「整數個實心週期（步距 × 3）」最接近
         一個視口寬 ⇒ 動畫跑完（縮短後會停在畫面上）時實心字仍對正中央
         （原本位移 = vw ⇒ 收尾相位偏 165px@1440）。字列不夠寬就自動補份數，
         位移後才不會露邊。 */
      titleShift = step > 0
        ? Math.max(1, Math.round(window.innerWidth / (step * TITLE_MAIN_EVERY))) *
          step * TITLE_MAIN_EVERY
        : 0;
      while ((perSide * 2 + 1) * step < window.innerWidth + titleShift * 2) {
        perSide += TITLE_MAIN_EVERY;
      }
      titleEl.removeChild(probeRow);

      var total = perSide * 2 + 1;
      rows = [];
      lastX = [];
      lines.forEach(function (lineText) {
        var row = document.createElement('span');
        row.className = 'line';
        row.setAttribute('aria-hidden', 'true');
        for (var i = 0; i < total; i += 1) {
          var copy = document.createElement('span');
          copy.textContent = lineText;
          if (Math.abs(i - perSide) % TITLE_MAIN_EVERY === 0) {
            copy.className = 'is-main';
          }
          row.appendChild(copy);
        }
        titleEl.appendChild(row);
        rows.push(row);
      });

      /* 原站的 n：建構當時大標在視口下半？→ 只跑離場段 */
      startBelow = root.getBoundingClientRect().top >= window.innerHeight / 2;
      root.setAttribute(TITLE_READY, '1');
    }

    /* 原站 ScrollTrigger start/end 換算成的整體進度（可超出 0..1，外面夾住） */
    function titleProgress() {
      var rect = root.getBoundingClientRect();
      var vh = window.innerHeight;
      var h = rect.height || 1;
      var from;
      var to;
      if (startBelow) {
        /* 2026-12-28：起點 0.85vh → 0.95vh（剛進畫面就開始）、終點 -0.2h → 0.45vh
           （＝捲動距離 0.5vh；原約 0.89vh ⇒ 快了近一倍，跑完時大標還在視口中段）。 */
        from = vh * TITLE_START_VH; /* bottom → 視口 95% 高 */
        to = from - vh * TITLE_TRAVEL_VH; /* bottom → 視口 45% 高 */
        return (from - rect.bottom) / (from - to);
      }
      from = h * 0.5; /* top - 50%h → 0 */
      to = vh * 0.05 - h * 1.2; /* bottom + 20%h → 視口 5% */
      return (from - rect.top) / (from - to);
    }

    function applyTitle() {
      /* 偏好減少動態：不寫任何位移（CSS 也把 transform 鎖在 none ⇒ 靜態置中） */
      if (reduced) {
        return;
      }
      var p = titleProgress();
      p = p < 0 ? 0 : p > 1 ? 1 : p;
      var vw = titleShift > 0 ? titleShift : window.innerWidth;
      rows.forEach(function (row, i) {
        var dir = i % 2 ? 1 : -1;
        var x;
        if (startBelow) {
          if (p < 0.4) {
            x = dir * vw * (1 - titleQuadInOut(p / 0.4));
          } else if (p > 0.6) {
            x = -dir * vw * titleQuadInOut((p - 0.6) / 0.4);
          } else {
            x = 0;
          }
        } else {
          x = -dir * vw * titleQuadInOut(p);
        }
        x = Math.round(x * 10) / 10;
        if (lastX[i] !== x) {
          lastX[i] = x;
          row.style.transform = 'translate3d(' + x + 'px, 0, 0)';
        }
      });
    }

    function requestTitle() {
      if (rafId) {
        return;
      }
      rafId = window.requestAnimationFrame(function () {
        rafId = 0;
        applyTitle();
      });
    }

    function onTitleScroll() {
      requestTitle();
    }

    function bindScroll() {
      if (scrollBound) {
        return;
      }
      scrollBound = true;
      window.addEventListener('scroll', onTitleScroll, { passive: true });
      requestTitle();
    }

    function unbindScroll() {
      if (!scrollBound) {
        return;
      }
      scrollBound = false;
      window.removeEventListener('scroll', onTitleScroll);
    }

    var resizeTimer = 0;
    function onTitleResize() {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(function () {
        buildTitle();
        requestTitle();
      }, 150);
    }

    function startTitle() {
      buildTitle();
      requestTitle();
      window.addEventListener('resize', onTitleResize);
      /* 偏好減少動態：只拆字（CSS 把 transform 鎖 none ⇒ 靜態置中） */
      if (reduced) {
        return;
      }
      /* 沒有 IntersectionObserver 的老瀏覽器：直接常駐 scroll */
      if (typeof window.IntersectionObserver !== 'function') {
        bindScroll();
        return;
      }
      new window.IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              bindScroll();
            } else {
              unbindScroll();
            }
          });
        },
        { rootMargin: '300px 0px' }
      ).observe(root);
    }

    /* 等字型就緒才量寬（否則量到 fallback 寬 → 份數算錯）；不支援就立刻做 */
    if (
      document.fonts &&
      document.fonts.ready &&
      typeof document.fonts.ready.then === 'function'
    ) {
      document.fonts.ready.then(startTitle, startTitle);
    } else {
      startTitle();
    }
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
    Array.prototype.forEach.call(
      document.querySelectorAll(TITLE_SELECTOR),
      setupTitle
    );
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
