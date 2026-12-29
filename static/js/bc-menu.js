/**
 * bc-menu.js — Between Coffee 全頁 MENU 覆蓋層（#bc-menu / .bc-menu）
 * 2026-12-29 改版（jxl.co.jp 的 .menu 設計；取代 2026-11-24 的 bc-fullmenu.js）
 *
 * 依賴：無（純 Vanilla JS，ES6 class；與 bc-slideout-cart.js 同風格）
 * 搭配：
 *   templates/betweencoffee_delivery/partials/bc_menu.html → 標記
 *   static/css/bc-menu.css                                 → 版面與開關淡入淡出
 *
 * 使用方式：
 *   const menu = new BCMenu();
 *   menu.open();  menu.close();  menu.toggle();
 *   任何元素加 data-bc-menu-open 即成為開關鈕（本專案＝右側 .bc-attract-buy__link）
 *
 * 與舊版（BCFullMenu）差異：
 *   · 沒有自製的圓形關閉鈕（jxl 的 menuButton／closeButton 不移植）→ 少一條 closeBtn 綁定
 *   · 沒有入場 stagger ⇒ 不需要 .is-entering 計時器（jxl 是 opacity/visibility .04s linear）
 *   · 淡出只 0.04s ⇒ 關閉後 hidden 的計時 360ms → 80ms
 *   · 其餘（互斥購物車、滾動鎖補償、inert、focus trap、Esc、bfcache 還原）原封沿用
 * 內容（標籤、右側線稿輪播）的捲動／輪播由 bc-deco-carousel.js 自行負責。
 */
class BCMenu {
  constructor(options = {}) {
    this.options = {
      rootSelector: '#bc-menu',
      toggleSelector: '[data-bc-menu-open]',
      pageSelector: '.bc-page-content',
      ...options,
    };

    this.root = document.querySelector(this.options.rootSelector);
    if (!this.root) return;

    this.toggleBtns = Array.from(document.querySelectorAll(this.options.toggleSelector));

    this.isOpen = false;
    this._lastFocus = null;
    this._closeTimer = null;
    this._prevOverflow = '';
    this._prevPaddingRight = '';

    this._inertTargets = [
      document.querySelector(this.options.pageSelector),
      document.querySelector('#ftco-navbar'),
      document.querySelector('.bc-navbar-brand-fixed'),
      // 購物車抽屜在 DOM 末端（不在 .bc-page-content 內），關著時仍在 a11y 樹裡
      // → 選單開啟期間一起 inert，焦點才不會跑到看不見的抽屜按鈕
      document.querySelector('#bc-cart-drawer'),
      document.querySelector('#bc-cart-overlay'),
    ].filter(Boolean);

    this._bindEvents();
  }

  // ===== 公開方法 =====

  open() {
    if (this.isOpen) return;
    // 與購物車抽屜互斥：兩個覆蓋層同時開會互搶滾動鎖、z-index 也打架
    if (window.bcCart && window.bcCart.isOpen) window.bcCart.close();

    clearTimeout(this._closeTimer);
    this.isOpen = true;
    this._lastFocus = document.activeElement;

    this.root.hidden = false;
    this.root.removeAttribute('aria-hidden');
    document.body.classList.add('bc-menu-open');
    this._setInert(true);
    this._lockScroll();
    this._setExpanded(true);

    // 兩帧後才掛 class：確保「初始狀態」已套用，0.04s 的淡入才會真的跑
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        if (!this.isOpen) return;
        this.root.classList.add('is-open');
      });
    });

    // 焦點移入對話框本體（不直接落在巨大的標籤上，避免開場就有焦點外框）
    this.root.focus({ preventScroll: true });
  }

  close() {
    if (!this.isOpen) return;
    this.isOpen = false;

    this.root.classList.remove('is-open');
    document.body.classList.remove('bc-menu-open');
    this._setExpanded(false);
    this._unlockScroll();
    this._setInert(false);

    // 等淡出（0.04s）結束再收起來；期間若又被開啟則不動
    clearTimeout(this._closeTimer);
    this._closeTimer = setTimeout(() => {
      if (this.isOpen) return;
      this.root.hidden = true;
      this.root.setAttribute('aria-hidden', 'true');
    }, 80);

    // 焦點還原：原本聚焦的元素若已消失、或只是 body（程式化點擊常見）→ 回到開關鈕
    const last = this._lastFocus;
    const back =
      last && last !== document.body && last !== document.documentElement && last.isConnected
        ? last
        : this.toggleBtns[0];
    if (back && typeof back.focus === 'function') back.focus({ preventScroll: true });
    this._lastFocus = null;
  }

  toggle() {
    this.isOpen ? this.close() : this.open();
  }

  // ===== 事件 =====

  _bindEvents() {
    this.toggleBtns.forEach((btn) => {
      // 開關鈕本身是 <a href>（JS 失效時仍可回咖啡選單）→ 一律攔成開關
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        this.toggle();
      });
    });

    // 點選單內任一處＝關閉。標籤是 <a href>，導覽照常發生；「購物車」那顆的
    // data-bc-cart-open 由 bc-slideout-cart.js 先開抽屜，這裡再關選單 →
    // _unlockScroll 會偵測 body.bc-cart-open 而把滾動鎖讓給購物車。
    // （右側線稿輪播 pointer-events:none，不會擋這個點擊）
    this.root.addEventListener('click', () => {
      if (this.isOpen) this.close();
    });

    document.addEventListener('keydown', (e) => {
      if (!this.isOpen) return;
      if (e.key === 'Escape') {
        e.preventDefault();
        this.close();
        return;
      }
      if (e.key === 'Tab') this._trapFocus(e);
    });

    // bfcache／跨頁還原：body 可能還掛著 bc-menu-open（選單其實沒開）→ 清掉
    window.addEventListener('pageshow', () => {
      if (this.isOpen) return;
      this.root.classList.remove('is-open');
      document.body.classList.remove('bc-menu-open');
      this.root.hidden = true;
      this.root.setAttribute('aria-hidden', 'true');
      this._setInert(false);
      this._unlockScroll();
    });
  }

  /** 焦點圈：右側 MENU 長條 → 5 個標籤 */
  _focusables() {
    const inside = Array.from(
      this.root.querySelectorAll('a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])')
    ).filter((el) => el.getClientRects().length > 0);
    const outside = this.toggleBtns.filter((el) => el.getClientRects().length > 0);
    return outside.concat(inside);
  }

  _trapFocus(e) {
    const list = this._focusables();
    if (!list.length) return;
    const first = list[0];
    const last = list[list.length - 1];
    const active = document.activeElement;

    if (e.shiftKey) {
      if (active === first || active === this.root || !this.root.contains(active)) {
        e.preventDefault();
        last.focus();
      }
      return;
    }
    if (active === last) {
      e.preventDefault();
      first.focus();
    }
  }

  // ===== 狀態輔助 =====

  _setExpanded(on) {
    this.toggleBtns.forEach((btn) => btn.setAttribute('aria-expanded', on ? 'true' : 'false'));
  }

  _setInert(on) {
    this._inertTargets.forEach((el) => {
      if (on) el.setAttribute('inert', '');
      else el.removeAttribute('inert');
    });
  }

  /** 鎖滾動：overflow hidden ＋ 補償捲軸寬度（同 bc-slideout-cart.js 的做法） */
  _lockScroll() {
    this._prevOverflow = document.body.style.overflow;
    this._prevPaddingRight = document.body.style.paddingRight;
    const scrollbarWidth = window.innerWidth - document.documentElement.clientWidth;
    document.body.style.overflow = 'hidden';
    if (scrollbarWidth > 0) document.body.style.paddingRight = scrollbarWidth + 'px';
  }

  /** 解鎖滾動：若購物車抽屜接手（body.bc-cart-open）就不動，避免解除它的鎖定 */
  _unlockScroll() {
    if (document.body.classList.contains('bc-cart-open')) return;
    document.body.style.overflow = this._prevOverflow || '';
    document.body.style.paddingRight = this._prevPaddingRight || '';
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.bcMenu = new BCMenu();
});
