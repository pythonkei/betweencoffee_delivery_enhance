/* ============================================================
   static/js/bc-bean-scroll.js
   /bean/<id>/ 頁尾「推薦其他咖啡豆」捲動展開清單（2026-12-17 建立）
   移植：decathlonyestalgia.com 的 .c-footer-list bg-beige（使用者指定；
         原站標記／量測整理在 static/css/bc-bean-scroll.css 檔頭）
   ------------------------------------------------------------
   流程：
     ① 掛載：找 [data-bc-bs]（partials/bc_bean_scroll.html）→ 對話池 items／
        titles／contents／inners → 加 .bc-bs--js（CSS 才把展開區鎖 height:0）
     ② fitTitles：以 CSS 基準字級（≥1024：14vw／≤1023：62px）量每列標題的文字
        渲染寬，取「最長那列」的超出倍率 → 全部列同一字級縮到
        容器寬 × FIT_RATIO（0.68，留邊白；1＝撐滿）內（原站 condensed 字庫本站沒有，
        故用等比縮字代替；Range 量到的寬已含 text-transform: uppercase）
     ③ activate(index)：只開這一列、其餘關（同原站「一次一列 .is-open」）：
        · open ：content 高度 = __inner 的實際高（原站 N.to(height: 前一個子元素高)）
        · close：content 高度 = 0
        高度動畫交給 CSS transition（0.6s；曲線見 CSS 的 --bc-bs-ease）
      ④ 全尺寸（≤767 手機自 2026-12-18 起也比照桌機捲動換列；原站 isMobile 不做，
        使用者 2026-12-18「手機版上，整個區域捲動效果沒作用」→ 解除限制）：
        scroll + rAF 節流 → 取「標題中心 ≤ 換列線」的最後一列為 active。
        換列線 settleY＝讓「整塊（標題＋展開區）」在**整個視窗**垂直置中的標題中心：
          line = (innerHeight − (標題高 + 展開高)) / 2 + 標題高 / 2
        再夾在「標題上緣 ≥ topSafe()（.bc-top-blur 高 ＋ 12px；桌機 156／手機 124）」～
        「照片下緣不出視窗」之間。
        2026-12-17 依使用者回饋五次調整：
          ① 下限由「標題上緣 8px＋遲滯」→ TOP_SAFE（否則名稱埋在模糊帶底下）。
          ② 觸發線 0.70 → 0.50（「豆名在頁面中間就生效」）。
          ③ 50% 觸發時落點＝觸發位置−展開高 → 照片只能 ≤140px（「照片太小了」）→
             加 ⑧ pin() 補償捲動。
          ④ 「偏中間、位置太低」→ 改成整塊在安全區（156～視窗底）置中（標題中心 280）。
          ⑤ 「還是有點低」＋「照片再大一點」＋「豆名小一點」→ 置中對象改成整個視窗
             （上緣被 TOP_SAFE 夾住）、FIT_RATIO 0.68→0.56（字 81→67px）、
             豆照 50vh−90 → 50vh−20（720 高 270→340）、pin() 改成吸附到換列線。
        換完列（720 高）：標題上緣 156（TOP_SAFE 夾住）、標題中心 ≈ 184、標題高 ≈ 56、
        豆照 340（228→568）→ 整塊 156~568 垂直置中於視窗、下方留白 ≈ 152。
        上捲門檻再 + 標題高 − 16px 遲滯，且換列方向夾住（下捲只往後、上捲只往前）
        → 換完列後落點附近 ±8px 抖動不會來回跳（CDP 驗證）。
        標題盒尺寸不隨展開改變 → 不震盪。回捲可重開前面的列（同原站 data-scroll-repeat）。
     ⑤ 手機（≤767）：同 ④ 吃捲動換列（只差 FIT_RATIO_MOBILE 0.68 與 topSafe() 124）；
        點標題展開的行為兩種尺寸都保留。
     ⑥ 點標題（兩種尺寸都套用）：未展開 → preventDefault 並展開該列（第一次點擊
        只開不跳頁，同原站 onItemClick）；已展開 → 照連結前往該豆詳情頁。
     ⑦ resize（100ms debounce，同原站 0.1s）：重算 isMobile → fitTitles →
        重新量目前展開列的高度（照片是固定 px，視窗寬度變才需重算）
   [退化] prefers-reduced-motion: reduce → 仍切換列，但 CSS transition 已關（見 CSS）。
   [範圍] 找不到 [data-bc-bs]（其他頁面）→ 直接 return。
   [初始] 立刻開第一列（原站 delayedCall(3) 3 秒後才開；本站直接開避免 CLS）。
   ============================================================ */
(function () {
  'use strict';

  var FIT_RATIO = 0.56;     // 桌機標題 fit-to-width 目標：最長那列只佔容器寬 56%（12-17 使用者：0.80→0.68→0.56）
  var FIT_RATIO_MOBILE = 0.68; // 手機維持 0.68（使用者只要求桌機縮小；0.56 → 390 寬只剩 18px 太小）
  var TOP_SAFE_FALLBACK = 156; // .bc-top-blur 量不到時的後備（桌機 144px ＋ 12px 留白）
  var SETTLE_PAD = 8;       // 展開列照片下緣留白（safety clamp）
  var HYSTERESIS = 16;      // 上捲門檻再 +（標題高 − 16）＋方向夾住 → 不來回跳
  var PIN_MS = 520;         // 換列後「釘住」新列標題的補償捲動時間（＝CSS --bc-bs-dur 0.45s ＋ 餘裕）
  var MOBILE_MAX = 767;     // 斷點：≤767 視為手機（只切 FIT_RATIO_MOBILE；捲動換列照做）
  var RESIZE_DELAY = 100;   // 原站 debounce 0.1s

  /* 安全區上緣＝固定模糊帶 .bc-top-blur 的高度 ＋ 12px 留白
     （桌機 144＋12＝156；手機 ≤767 是 112＋12＝124）→ 豆名不被模糊帶蓋住。 */
  function topSafe() {
    var el = document.querySelector('.bc-top-blur');
    var h = el ? Math.round(el.getBoundingClientRect().height) : 0;
    return h > 0 ? h + 12 : TOP_SAFE_FALLBACK;
  }

  function BeanScroll(root) {
    this.root = root;
    this.items = Array.prototype.slice.call(root.querySelectorAll('[data-bc-bs-item]'));
    if (!this.items.length) {
      return;
    }
    this.titles = this.map('[data-bc-bs-title]');
    this.contents = this.map('[data-bc-bs-content]');
    this.inners = this.map('[data-bc-bs-inner]');
    this.active = -1;
    this.lastY = window.pageYOffset || 0;
    this.rafId = null;
    this.resizeTimer = null;
    this.pinRaf = null;
    this.pinTitle = null;
    this.pinAnchor = 0;
    this.pinFrom = 0;
    this.pinT0 = 0;
    this.pinUntil = 0;
    this.isMobile = window.matchMedia('(max-width: ' + MOBILE_MAX + 'px)').matches;

    root.classList.add('bc-bs--js');
    this.fitTitles();
    this.bind();
    this.activate(0, true);   // 初始：第一列展開（instant，不做進場動畫）
  }

  BeanScroll.prototype.map = function (selector) {
    return this.items.map(function (item) {
      return item.querySelector(selector);
    });
  };

  /* ② 標題 fit-to-width：全部列共用同一字級（原站同一斷點只有一種字級） */
  BeanScroll.prototype.fitTitles = function () {
    var i, t, w, avail, ratio, worst = 1, base, size;
    var range = document.createRange();

    // 先清掉上次寫的 inline 字級 → 回到 CSS 基準字級（14vw／62px）再量
    for (i = 0; i < this.titles.length; i++) {
      this.titles[i].style.fontSize = '';
    }

    for (i = 0; i < this.titles.length; i++) {
      t = this.titles[i];
      if (!t || t.clientWidth <= 0) {
        continue;
      }
      // 用 Range 量文字實際渲染寬（text-align:center 的溢出不會反映在 scrollWidth）
      range.selectNodeContents(t);
      w = range.getBoundingClientRect().width;
      // 目標寬 = 容器寬 × FIT_RATIO（不是撐滿）；超過就等比縮（2026-12-17 使用者：字縮小）
      avail = t.clientWidth * (this.isMobile ? FIT_RATIO_MOBILE : FIT_RATIO);
      if (w > avail) {
        ratio = w / avail;
        if (ratio > worst) {
          worst = ratio;
        }
      }
    }

    if (worst > 1) {
      base = parseFloat(window.getComputedStyle(this.titles[0]).fontSize);
      size = Math.max(12, Math.floor(base / worst) - 1);
      for (i = 0; i < this.titles.length; i++) {
        this.titles[i].style.fontSize = size + 'px';
      }
    }
  };

  /* ③ 一次只開一列（同原站：只有一列帶 .is-open） */
  BeanScroll.prototype.activate = function (index, instant) {
    var i;
    if (index === this.active) {
      return;
    }
    for (i = 0; i < this.items.length; i++) {
      if (i === index) {
        this.open(i, instant);
      } else {
        this.close(i, instant);
      }
    }
    this.active = index;
    if (!instant) {
      this.pin(index);
    }
  };

  BeanScroll.prototype.now = function () {
    return window.performance && window.performance.now
      ? window.performance.now() : Date.now();
  };

  /* ⑧ 換列後把新列標題「吸」到換列線：高度動畫（.45s）進行時，上方收合的展開高會把
     新列整列往上拉 → 每 frame 讀標題位置、用 window.scrollBy 把捲動補回來，標題就
     停在換列線。沒有這段補償，落點只能是「觸發位置 − 展開高」，照片就必須壓到
     ≤140px 才不會被推到頂部模糊帶底下（2026-12-17 使用者：照片太小）。
     落點是「換列線」而不是「觸發瞬間的位置」：滑鼠滾輪一步 100px 時，觸發位置
     可能比換列線高 100px → 落點會隨捲動步幅亂跑；改成從 pinFrom easeOutCubic
     滑到 pinAnchor（＝換列線 − 標題高/2），慢捲（差 0px）與快捲都收在同一位置。
     上捲換列時新列在舊列上方、收合在它下方 → 位移 0，但同樣會被吸到線（略往下）。
     動畫結束即停止（PIN_MS 520 ≥ CSS --bc-bs-dur 0.45s）。 */
  BeanScroll.prototype.pin = function (index) {
    var title = this.titles[index];
    if (!title) {
      return;
    }
    this.pinTitle = title;
    this.pinFrom = title.getBoundingClientRect().top;
    this.pinAnchor = this.settleY() - title.getBoundingClientRect().height / 2;
    this.pinT0 = this.now();
    this.pinUntil = this.pinT0 + PIN_MS;
    if (!this.pinRaf) {
      this.startPin();
    }
  };

  BeanScroll.prototype.startPin = function () {
    var self = this;
    var step = function () {
      var p, target, top, d;
      if (!self.pinTitle || self.now() > self.pinUntil) {
        self.pinRaf = null;
        self.pinTitle = null;
        return;
      }
      p = Math.min(1, (self.now() - self.pinT0) / PIN_MS);
      target = self.pinFrom + (self.pinAnchor - self.pinFrom) * (1 - Math.pow(1 - p, 3));
      top = self.pinTitle.getBoundingClientRect().top;
      d = target - top;                  // >0：標題被往上拉走了 → 捲動位置往回補
      if (Math.abs(d) > 0.5) {
        window.scrollBy(0, -d);
      }
      self.pinRaf = window.requestAnimationFrame(step);
    };
    this.pinRaf = window.requestAnimationFrame(step);
  };

  /* 寫展開區高度（原站 content.style.height = 0 ↔ 前一個子元素實際高度） */
  BeanScroll.prototype.applyHeight = function (index, height, instant) {
    var content = this.contents[index];
    if (instant) {
      content.style.transition = 'none';
    }
    content.style.height = height + 'px';
    if (instant) {
      void content.offsetHeight;   // 強制 reflow，讓 transition:none 生效
      content.style.transition = '';
    }
  };

  BeanScroll.prototype.open = function (index, instant) {
    this.items[index].classList.add('is-open');
    if (this.titles[index]) {
      this.titles[index].setAttribute('aria-expanded', 'true');
    }
    this.applyHeight(index, this.inners[index].offsetHeight, instant);
  };

  BeanScroll.prototype.close = function (index, instant) {
    this.items[index].classList.remove('is-open');
    if (this.titles[index]) {
      this.titles[index].setAttribute('aria-expanded', 'false');
    }
    this.applyHeight(index, 0, instant);
  };

  /* ④ 換列線＝「整塊（豆名＋展開區）在**整個視窗**垂直置中」的標題中心：
       line = (innerHeight − 整塊高) / 2 + 標題高 / 2
     夾在「標題上緣 ≥ topSafe()（.bc-top-blur 高 ＋ 12px；桌機 156／手機 124）」～
     「照片下緣不出視窗（SETTLE_PAD 8）」之間。
     2026-12-17 五次調整：① 下限 8px → TOP_SAFE 156；② 觸發線 0.70 → 0.50；
     ③ 加 pin() 補償捲動讓照片可從 140 → 270px；④ 改成整塊在「安全區」置中（標題
     中心 287）；⑤ 使用者「還是有點低」→ 置中對象由安全區改成整個視窗（整塊往上
     約 70px，上緣被 TOP_SAFE 夾住）＋ 豆照放大（50vh−20）＋ 豆名縮小（0.56）。 */
  BeanScroll.prototype.settleY = function () {
    var h = window.innerHeight;
    var titleH = this.titles[0].getBoundingClientRect().height;
    var contentH = this.active > -1 ? this.inners[this.active].offsetHeight : 0;
    var blockH = titleH + contentH;
    var target = (h - blockH) / 2 + titleH / 2;
    var min = titleH / 2 + topSafe();
    var max = h - titleH / 2 - contentH - SETTLE_PAD;
    return Math.max(min, Math.min(target, max));
  };

  /* ④ 取「標題中心 ≤ 換列線」的最後一列
     · 下捲（預設）：因為換列後 pin() 會把新列標題吸到換列線，直接用當下的 center
       判斷（不用再扣展開高）⇒ 豆名捲到換列線就換列、換完停在線上
     · 上捲：門檻再 +（標題高 − 16px）遲滯
     · 方向夾住（下捲只往後、上捲只往前）：換完列後落點附近的 1px 位移不會來回跳
       （CDP 驗證：落點 ±8px 抖動 openIdx 不變）
     標題盒尺寸不隨展開改變 → 不會震盪。 */
  BeanScroll.prototype.update = function (dir) {
    var active = this.active;
    var titleH = this.titles[0].getBoundingClientRect().height;
    var line = this.settleY();
    var index = -1;
    var i, rect, center;

    if (dir === 'up') {
      // 遲滯至少半個標題高：手機標題只有 ~19px，titleH − 16 只剩 3px → 落點附近會抖
      line += Math.max(titleH - HYSTERESIS, titleH * 0.5);
    }

    for (i = 0; i < this.items.length; i++) {
      rect = this.titles[i].getBoundingClientRect();
      if (rect.width === 0 && rect.height === 0) {
        continue;
      }
      center = rect.top + rect.height / 2;
      if (center <= line) {
        index = i;
      } else {
        break;   // 列由上都下遞增；後面的列中心只會更大
      }
    }

    if (index < 0) {
      return;
    }
    if (active > -1) {
      index = dir === 'up' ? Math.min(index, active) : Math.max(index, active);
    }
    this.activate(index);
  };

  BeanScroll.prototype.onScroll = function () {
    var self = this;
    if (this.rafId) {
      return;
    }
    this.rafId = window.requestAnimationFrame(function () {
      var y = window.pageYOffset;
      var dy = y - self.lastY;
      self.rafId = null;
      if (!dy) {
        return;
      }
      self.lastY = y;
      self.update(dy > 0 ? 'down' : 'up');
    });
  };

  /* 重算字級與目前展開列的高度（resize／字型載入完成共用） */
  BeanScroll.prototype.refresh = function () {
    this.fitTitles();
    if (this.active > -1) {
      this.applyHeight(this.active, this.inners[this.active].offsetHeight, true);
    }
  };

  /* ⑦ resize：重算斷點 → 字級 → 目前展開列的高度（100ms debounce） */
  BeanScroll.prototype.onResize = function () {
    var self = this;
    window.clearTimeout(this.resizeTimer);
    this.resizeTimer = window.setTimeout(function () {
      self.isMobile = window.matchMedia('(max-width: ' + MOBILE_MAX + 'px)').matches;
      self.refresh();
    }, RESIZE_DELAY);
  };

  /* ⑤⑥ 事件：卷動（全尺寸，含手機）＋ 點標題（未展開先展開、已展開照連結跳頁） */
  BeanScroll.prototype.bind = function () {
    var self = this;

    this.titles.forEach(function (title, i) {
      title.addEventListener('click', function (event) {
        if (!self.items[i].classList.contains('is-open')) {
          event.preventDefault();
          self.activate(i);
        }
      });
    });

    window.addEventListener('scroll', function () {
      self.onScroll();
    }, { passive: true });

    window.addEventListener('resize', function () {
      self.onResize();
    });
  };

  function init() {
    var roots = document.querySelectorAll('[data-bc-bs]');
    Array.prototype.forEach.call(roots, function (root) {
      var instance = new BeanScroll(root);
      if (!instance.titles) {
        return;
      }
      instance.update();   // 重新載入／捲軸還原時同步目前位置
      // 字型（Akzidenz／Josefin Sans）載入完成後字寬會變 → 重算 fit-to-width 與高度
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(function () {
          instance.refresh();
        }).catch(function () {});
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
