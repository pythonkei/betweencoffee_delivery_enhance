#!/usr/bin/env python3
"""CDP 驗證：浮動購物車 2026-09-21 改版

檢查項目（每個斷點 × 首頁／咖啡詳情頁）：
 1. 首頁 .bc-yama .header-bot（購物車 [ n ] 列）已隱藏
 2. #bc-floating-cart 貼在 .bc-attract-buy 正上方（底緣貼齊按鈕盒上緣）
 3. 中心線對齊（圓心 x == 按鈕盒中心 x）
 4. 僅圖示：border-width 0、border-radius 0、無底色、無陰影
 5. 圖示尺寸依斷點 37 / 34 / 31px（2026-11-11 起圖示＝span.bc-fc-icon ＋ onlineshop-cart.svg
      的 CSS mask：高度＝字級×0.735（0.735em，原 1.05em 縮小 30%）、寬度＝字級×60/36
      （1.225em），盒寬不再等於字級但按鈕佔位仍為 44×44）
 5b. 數字（.bc-floating-cart-badge）：無底色／無圓角、白色字、水平對齊圖示中心（dx ≤ 1px）、
     垂直上移 6px（dy = −6 ± 1.5px，2026-11-11 使用者指示「向上移動 6px」）
 5c. 空車向下箭頭（.bc-fc-arrow，2026-12-25 使用者指示「在圖示中央加入向下箭頭，若購物車為空時」）：
     mask＝onlineshop-cart-arrow.svg（細柄 stroke 1.6＋實心三角頭，2026-12-25「太粗，換一個」
     改版）、盒＝圖示盒（dx/dy ≤ 1px、同寬高）、僅空車（.is-empty）顯示
 5d. 切換：_updateBadge(3) → 箭頭 none＋數字顯示（移除 is-empty）；
     _updateBadge(0) → 箭頭 block＋數字隱藏（補回 is-empty），量完還原
 6. 點擊命中：elementFromPoint(圖示中心) 命中浮動鈕（不被 Buy 按鈕熱區蓋住）
 6b. 間距：浮動鈕↔Order 長條 == --bc-fc-gap（桌面/平板 18px、手機 10px）；
     長條↔個人圓鈕 == --bc-buy-profile-gap（14px，2026-11-11 使用者指示「加大間隔 6px」）
 7. 無水平溢出；兩個圖示字型可用
"""
import asyncio, json, urllib.request
import websockets

BASE = "http://127.0.0.1:8081"
VIEWPORTS = [(1440, 900, False), (1024, 800, False), (768, 1024, True), (390, 844, True), (320, 640, True)]
PAGES = [("index", "/"), ("about", "/about/"), ("coffee4", "/coffee/4/"),
         ("bean1", "/bean/1/"), ("coffee_menu", "/coffee_menu/")]
# 2026-09-21（使用者指示）：
#   · 浮動購物車「所有模板位置和 index 一樣」→ 全站（含本清單每頁）浮動鈕盒上緣
#     都對齊 navbar-brand 頂邊；下方另做「跨頁位置一致性」與「對齊基準」檢查。
#   · .weather 全站隱藏、僅 about 頁顯示（bc-weather.js 於 about ＋ index 載入；
#     2026-10-14 起因首頁 hero 的 #bc-stage-clock 也用同一顆天氣元件）。
#   · /coffee/4/、/bean/1/、/coffee_menu/：.bc-attract-nav 被 display:none →
#     浮動鈕單獨對齊 navbar-brand 頂邊（不再退回 CSS 的垂直置中退化值）。
#   （註：舊版含 /cart/，但購物車為空時該網址 302 → /coffee_menu/，故改測 /coffee_menu/ 本身）

JS = r"""
(function(){
  function rect(el){ if(!el) return null; var r=el.getBoundingClientRect();
    return {x:+r.x.toFixed(1), y:+r.y.toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1),
            fromRight:+(window.innerWidth-r.right).toFixed(1), cx:+(r.left+r.width/2).toFixed(1)}; }
  var out={};
  var fc = document.getElementById('bc-floating-cart');
  var btn = document.getElementById('bc-floating-cart-btn');
  var icon = btn ? btn.querySelector('.material-icons, .material-symbols-outlined, .bc-fc-icon') : null;
  var buy = document.querySelector('.bc-attract-buy');

  /* 1. 首頁 yama 購物車列 */
  var bot = document.querySelector('.bc-yama .header-bot');
  var botRow = document.querySelector('.bc-yama .header-bot .account li.cart');
  out.yama_header_bot_display = bot ? getComputedStyle(bot).display : 'no-yama-on-page';
  out.yama_cart_row_rect = rect(botRow);

  /* 1b. weather 顯示範圍 ＋ 對齊基準（2026-09-21：weather 全站隱藏、僅 about 顯示） */
  var wEl = document.querySelector('#ftco-navbar .weather');
  var brandEl = document.querySelector('#ftco-navbar .navbar-brand');
  var togglerEl = document.querySelector('#ftco-navbar .navbar-toggler');
  var scrollTop = window.pageYOffset || document.documentElement.scrollTop || 0;
  out.weather = {
    visibility: wEl ? getComputedStyle(wEl).visibility : 'no-weather',
    has_visible_class: !!(wEl && wEl.classList.contains('weather--visible')),
    script_loaded: !!document.querySelector('script[src*="bc-weather.js"]')
  };
  /* 浮動鈕的對齊基準＝navbar-brand 頂邊的「文件座標」（與 bc-attract-place.js 同算法）
     2026-09-21：weather 可見（about 頁）時，整組會再往下讓開 weather 下緣 8px
     2026-09-21 追加：手機/平板整組上移 --bc-attract-lift（桌面 0、≤991.98 8px） */
  out.navbar_brand_top = brandEl ? +(brandEl.getBoundingClientRect().top + scrollTop).toFixed(1) : null;
  out.attract_lift = (function () {
    var navEl = document.querySelector('.bc-attract-nav');
    if (!navEl) return 0;
    var v = parseFloat(getComputedStyle(navEl).getPropertyValue('--bc-attract-lift'));
    return isFinite(v) ? v : 0;
  })();
  var wBottomDoc = null;
  if (wEl && getComputedStyle(wEl).visibility === 'visible') {
    var _wr = wEl.getBoundingClientRect();
    if (_wr.height) wBottomDoc = +(_wr.bottom + scrollTop + 8).toFixed(1);
  }
  out.weather_bottom_doc = wBottomDoc;
  /* 與 bc-attract-place.js 的 anchorTop() 完全同算法：
     base = brand 頂邊 − lift；若 weather 讓位值較低則用之；上移後再以 weather 讓位值為下限 */
  out.expected_cart_top = (out.navbar_brand_top === null)
    ? null : +(out.navbar_brand_top - out.attract_lift).toFixed(1);
  if (wBottomDoc !== null && out.navbar_brand_top !== null) {
    if (wBottomDoc > out.navbar_brand_top) {
      out.expected_cart_top = wBottomDoc;
    } else if (out.expected_cart_top !== null && out.expected_cart_top < wBottomDoc) {
      out.expected_cart_top = wBottomDoc;
    }
  }
  out.attract_pending = document.documentElement.classList.contains('bc-attract-pending');
  out.attract_ready = !!document.querySelector('.bc-attract-nav.bc-attract-ready');
  /* 2026-09-21（使用者指示「在全端隱藏右上角的選單」）：navbar 漢堡選單必須全站隱藏 */
  var menuEl = document.querySelector('#ftco-navbar .bc-attract-menu');
  out.toggler_display = togglerEl ? getComputedStyle(togglerEl).display : 'no-toggler';
  out.menu_rect_w = menuEl ? +menuEl.getBoundingClientRect().width.toFixed(1) : null;
  out.menu_hidden = !menuEl || out.menu_rect_w === 0;

  /* 1c. 初始（未強制顯示）狀態：2026-09-21 使用者指示「空車也顯示圖示、只隱藏數字圓圈」 */
  if (fc) {
    var initBadge = fc.querySelector('.bc-floating-cart-badge');
    out.initial_state = {
      cart_display: getComputedStyle(fc).display,
      cart_visible: getComputedStyle(fc).display !== 'none',
      badge_display: initBadge ? getComputedStyle(initBadge).display : null,
      badge_text: initBadge ? initBadge.textContent.trim() : null,
      badge_hidden: !!(initBadge && getComputedStyle(initBadge).display === 'none')
    };
  }

  /* 2. 讓浮動鈕可見後量測（DOM 層模擬，不需真實購物車商品） */
  if (fc) {
    fc.style.display = '';
    fc.classList.add('show','no-anim');
    if (window.bcCart && window.bcCart._placeFloatingCart) window.bcCart._placeFloatingCart();
  }
  var cs = fc ? getComputedStyle(fc) : null;
  out.css_vars = cs ? {size: cs.getPropertyValue('--bc-fc-size').trim(),
                       right: cs.getPropertyValue('--bc-fc-right').trim(),
                       top: cs.getPropertyValue('--bc-fc-top').trim()} : null;
  out.cart_wrapper = rect(fc);
  out.cart_btn = rect(btn);
  /* 2026-09-21：全站改為與 index 相同的「頂部對齊」後，確認沒蓋到 navbar 的 logo／漢堡選單 */
  if (out.cart_wrapper) {
    var hitRect = function (a, b) {
      return !!(a && b && a.x < b.x + b.w - 0.5 && a.x + a.w > b.x + 0.5 &&
                a.y < b.y + b.h - 0.5 && a.y + a.h > b.y + 0.5);
    };
    out.overlaps_brand = hitRect(out.cart_wrapper, rect(brandEl));
    out.overlaps_toggler = hitRect(out.cart_wrapper, rect(togglerEl));
    /* 2026-09-21：about 頁 weather 可見 → 不可與浮動鈕重疊（bc-attract-place.js 會讓開其下緣） */
    out.overlaps_weather = hitRect(out.cart_wrapper, rect(wEl));
    if (wEl) {
      out.weather_display = getComputedStyle(wEl).visibility;
    }
    if (togglerEl && getComputedStyle(togglerEl).display !== 'none') {
      var _tr = togglerEl.getBoundingClientRect();
      var _hit = document.elementFromPoint(_tr.left + _tr.width / 2, _tr.top + _tr.height / 2);
      out.toggler_clickable = !!(_hit && (togglerEl === _hit || togglerEl.contains(_hit)));
    } else {
      out.toggler_clickable = true;   /* 桌機（navbar-expand-lg）漢堡不存在 → 不適用 */
    }
  }
  var bcs = btn ? getComputedStyle(btn) : null;
  out.btn_style = bcs ? {borderWidth: bcs.borderTopWidth, borderStyle: bcs.borderTopStyle,
                         borderRadius: bcs.borderTopLeftRadius,
                         backgroundImage: bcs.backgroundImage, backgroundColor: bcs.backgroundColor,
                         boxShadow: bcs.boxShadow, fontSize: bcs.fontSize} : null;
  out.icon_font_size = icon ? getComputedStyle(icon).fontSize : null;
  /* 2026-11-09：圖示改 inline SVG；2026-11-11 再改為「外部 SVG ＋ CSS mask」（span.bc-fc-icon）
     → 沒有字形文字；class 用 getAttribute 讀（SVG 的 className 是 SVGAnimatedString，序列化會壞掉） */
  out.icon_is_svg = !!(icon && icon.tagName.toLowerCase() === 'svg');
  var _ics = icon ? getComputedStyle(icon) : null;
  out.icon_mask = _ics ? (_ics.maskImage || _ics.webkitMaskImage || 'none') : null;
  out.icon_is_mask = !!(out.icon_mask && out.icon_mask.indexOf('onlineshop-cart.svg') !== -1);
  out.icon_glyph = icon && !out.icon_is_svg ? icon.textContent.trim() : (out.icon_is_svg ? 'svg' : null);
  out.icon_class = icon ? (out.icon_is_svg ? icon.getAttribute('class') : icon.className) : null;
  if (icon) {
    var _ir = icon.getBoundingClientRect();
    var _fs = parseFloat(getComputedStyle(icon).fontSize) || 0;
    out.icon_rect_w = +_ir.width.toFixed(1);
    out.icon_rect_h = +_ir.height.toFixed(1);
    if (out.icon_is_mask) {
      /* mask 版（2026-11-11）：改驗「有尺寸」＋「寬高比 = 60/36」（字型缺字偵測不適用）
         2026-11-11 追加（使用者指示「縮小 30%」）：高度須 ≈ 字級 × 0.735（原 1.05） */
      var _ratio = _ir.height > 0 ? _ir.width / _ir.height : 0;
      out.icon_ratio = +_ratio.toFixed(3);
      out.icon_glyph_ok = _ir.width > 0 && _ir.height > 0 && Math.abs(_ratio - 60 / 36) < 0.08;
      out.icon_h_expect = +(_fs * 0.735).toFixed(1);
      out.icon_h_ok = _fs > 0 && Math.abs(_ir.height - _fs * 0.735) <= 1.5;
    } else {
      /* 字型圖示：字形寬度應 ≈ 字級（1em）；缺字會退回多字文字 → 寬度遠大於字級 */
      out.icon_glyph_ok = _ir.width > 0 && _fs > 0 && _ir.width <= _fs * 1.35;
    }
  }

  /* 5b. 數字（2026-11-11 新規格：無圓圈／白字／置中於圖示中心）
     空車時 badge 是 display:none（量不到 rect）→ 暫時顯示並補一個值，量完還原。 */
  out.badge = (function () {
    var b = fc ? fc.querySelector('.bc-floating-cart-badge') : null;
    if (!b) return { exists: false };
    var bs2 = getComputedStyle(b);
    var o = { exists: true, bg: bs2.backgroundColor, radius: bs2.borderTopLeftRadius,
              border: bs2.borderTopWidth, color: bs2.color };
    var prevText = b.textContent, prevDisp = b.style.display;
    b.style.display = '';
    if (!prevText.trim()) { b.textContent = '1'; }
    var br2 = b.getBoundingClientRect();
    var ir2 = icon ? icon.getBoundingClientRect() : null;
    o.text_w = +br2.width.toFixed(1);
    o.text_h = +br2.height.toFixed(1);
    if (ir2 && ir2.width > 0 && br2.width > 0) {
      o.dx = +((br2.left + br2.width / 2) - (ir2.left + ir2.width / 2)).toFixed(1);
      o.dy = +((br2.top + br2.height / 2) - (ir2.top + ir2.height / 2)).toFixed(1);
    }
    b.textContent = prevText;
    b.style.display = prevDisp;
    return o;
  })();

  /* 5c. 空車向下箭頭（2026-12-25 使用者指示「在圖示中央加入向下箭頭，若購物車為空時（沒有數量）」）
     · 元素 .bc-fc-arrow：外部 SVG ＋ CSS mask（onlineshop-cart-arrow.svg，與圖示同 60×36 盒）
     · 只在 .bc-floating-cart.is-empty（空車）時 display:block；有數量時 none（改顯示數字）
     · 盒＝圖示盒（同寬高、同中心）⇒ 箭頭自動落在袋身中央 */
  out.arrow = (function () {
    var a = btn ? btn.querySelector('.bc-fc-arrow') : null;
    if (!a) return { exists: false };
    var as = getComputedStyle(a);
    var o = { exists: true, display: as.display, bg: as.backgroundColor,
              mask: (as.maskImage || as.webkitMaskImage || 'none'),
              container_is_empty: !!(fc && fc.classList.contains('is-empty')) };
    var ar = a.getBoundingClientRect(), ir3 = icon ? icon.getBoundingClientRect() : null;
    o.w = +ar.width.toFixed(1);
    o.h = +ar.height.toFixed(1);
    if (ir3 && ir3.width > 0 && ar.width > 0) {
      o.dx = +((ar.left + ar.width / 2) - (ir3.left + ir3.width / 2)).toFixed(1);
      o.dy = +((ar.top + ar.height / 2) - (ir3.top + ir3.height / 2)).toFixed(1);
      o.size_ok = Math.abs(ar.width - ir3.width) <= 0.6 && Math.abs(ar.height - ir3.height) <= 0.6;
    }
    return o;
  })();

  /* 5d. 狀態切換（_updateBadge 同步 .is-empty）：暫時改成「有數量」再改回空車，量完還原 */
  out.arrow_toggle = (function () {
    if (!fc || !window.bcCart || typeof window.bcCart._updateBadge !== 'function') return null;
    var aEl = fc.querySelector('.bc-fc-arrow'), bEl = fc.querySelector('.bc-floating-cart-badge');
    if (!aEl || !bEl) return null;
    var prevText = bEl.textContent, prevDisp = bEl.style.display;
    window.bcCart._updateBadge(3);
    var has = { cls_empty: fc.classList.contains('is-empty'),
                arrow: getComputedStyle(aEl).display,
                badge: getComputedStyle(bEl).display };
    window.bcCart._updateBadge(0);
    var none = { cls_empty: fc.classList.contains('is-empty'),
                 arrow: getComputedStyle(aEl).display,
                 badge: getComputedStyle(bEl).display };
    /* 還原（測試環境購物車為空車：text 0／display none／有 is-empty） */
    bEl.textContent = prevText;
    bEl.style.display = prevDisp;
    return { has: has, none: none };
  })();

  var bar = document.querySelector('.bc-attract-buy__link');   /* 使用者實際看到的長條 */
  var profile = document.querySelector('.bc-attract-profile');
  var buyVisible = !!(buy && getComputedStyle(buy).display !== 'none' && buy.getBoundingClientRect().width > 0);
  out.buy_display = buy ? getComputedStyle(buy).display : 'no-buy';
  /* 2026-09-21：尺寸斷言用「外盒」（.bc-attract-buy 本體）；
     .bc-attract-buy__link 因 .c-attract 的 --attract padding 會比外盒寬，不適合比對尺寸 */
  out.buy_box = buy ? rect(buy) : null;
  out.bar = (bar && buyVisible) ? rect(bar) : null;
  out.profile = (profile && buyVisible) ? rect(profile) : null;
  /* 2026-11-11：可見圓鈕＝.bc-attract-profile__link（內層 .c-attract 有 margin:-24 位移，
     與 Order 長條的 .bc-attract-buy__link 同一個 −24px 視覺層）→ 量間距要用這一層 */
  var profileLink = profile ? profile.querySelector('.bc-attract-profile__link') : null;
  out.profile_link = (profileLink && buyVisible) ? rect(profileLink) : null;
  if (out.bar && out.cart_wrapper) {
    out.center_diff_px = +(out.cart_wrapper.cx - out.bar.cx).toFixed(1);
    out.cart_top_ok = out.cart_wrapper.y >= -0.5;                       /* 不可被推到畫面外 */
    out.overlaps_bar = (out.cart_wrapper.y < (out.bar.y + out.bar.h) - 0.5)
                    && ((out.cart_wrapper.y + out.cart_wrapper.h) > out.bar.y + 0.5);
    out.placement = ((out.cart_wrapper.y + out.cart_wrapper.h) <= out.bar.y + 1) ? 'above-bar' : 'below-cluster';
    /* 2026-09-21：與 Buy 按鈕的間距（使用者指示「增加間距」；CSS 定義 --bc-fc-gap：
       桌面/平板 18px、手機（≤767.98）10px——
       2026-09-21 使用者追加「手機端縮小間距」、2026-11-11 再指示「縮小間隔 2px」） */
    out.gap_px = +(out.bar.y - (out.cart_wrapper.y + out.cart_wrapper.h)).toFixed(1);
    out.fc_gap_css = (function () {
      var v = parseFloat(getComputedStyle(fc).getPropertyValue('--bc-fc-gap'));
      return isFinite(v) ? v : null;
    })();
    /* 2026-09-21（使用者指示「全端 bc-attract-buy and profile 和 index 一樣」）：
       所有頁面的 Buy／個人圓鈕都要可見，且圓鈕在長條下方（＝index 的堆疊順序） */
    out.buy_visible = !!(buy && buy.getBoundingClientRect().width > 0);
    out.profile_visible = !!(profile && profile.getBoundingClientRect().width > 0);
    out.profile_below_bar = !!(out.bar && out.profile && out.profile.y >= out.bar.y + out.bar.h - 1);
    /* 2026-11-11（使用者指示「bc-attract-buy and bc-attract-profile 加大間隔 6px」）：
       個人圓鈕上緣 − Order 長條下緣 應等於 CSS 變數 --bc-buy-profile-gap（現 14px）。 */
    out.profile_gap_css = (function () {
      var navEl2 = document.querySelector('.bc-attract-nav');
      var v = navEl2 ? parseFloat(getComputedStyle(navEl2).getPropertyValue('--bc-buy-profile-gap')) : NaN;
      return isFinite(v) ? v : null;
    })();
    out.profile_gap_px = (out.bar && out.profile_link)
      ? +(out.profile_link.y - (out.bar.y + out.bar.h)).toFixed(1) : null;
  }

  /* 3. 點擊命中 */
  if (out.cart_btn) {
    var cx = out.cart_btn.x + out.cart_btn.w/2, cy = out.cart_btn.y + out.cart_btn.h/2;
    var hit = document.elementFromPoint(cx, cy);
    out.hit_at_center = hit ? (hit.id || hit.tagName) + '.' + (hit.getAttribute('class')||'').split(' ').slice(0,2).join('.') : null;
    out.hit_is_cart = !!(hit && (hit === btn || btn.contains(hit) || hit === icon));
  }
  out.no_overflow = document.documentElement.scrollWidth <= window.innerWidth + 1;
  out.font_icons_ready = document.fonts.check('52px "Material Icons"')
    || !!document.querySelector('#bc-floating-cart .bc-fc-icon');   /* 2026-11-09 起改 SVG/mask 版 → 不需字型 */
  out.font_symbols_ready = document.fonts.check('52px "Material Symbols Outlined"');
  return out;
})()
"""

# 量測前的前置步驟：讓浮動鈕可見 + 明確要求載入圖示字型。
# 原因：咖啡選單等頁面購物車初始為 display:none，瀏覽器不會為其載入圖示字型，
# 一旦被強制顯示會先渲染成文字（實測寬 346px = "shopping_bag" 12 字）→ 假失敗。
PREP_JS = (
    "(async function(){"
    "var fc=document.getElementById('bc-floating-cart');"
    "if(fc){fc.style.display='';}"
    "if(document.fonts&&document.fonts.load){"
    "try{await document.fonts.load('37px \"Material Icons\"');"
    "await document.fonts.load('34px \"Material Icons\"');"
    "await document.fonts.load('31px \"Material Icons\"');}catch(e){}}"
    "return true;})()"
)


async def main():
    req = urllib.request.Request("http://127.0.0.1:9222/json/new?about:blank", method="PUT")
    tab = json.loads(urllib.request.urlopen(req).read().decode())
    async with websockets.connect(tab["webSocketDebuggerUrl"], max_size=None) as ws:
        mid = 1

        def msg(m, p=None):
            nonlocal mid
            r = {"id": mid, "method": m, "params": p or {}}
            mid += 1
            return r

        async def send(m):
            await ws.send(json.dumps(m))
            while True:
                r = json.loads(await ws.recv())
                if r.get("id") == m["id"]:
                    return r.get("result", {})

        await send(msg("Page.enable"))
        await send(msg("Runtime.enable"))
        await send(msg("Network.enable"))
        await send(msg("Page.setCacheDisabled", {"cacheDisabled": True}))
        await send(msg("Network.setCacheDisabled", {"cacheDisabled": True}))

        async def eval_js(expr):
            r = await send(msg("Runtime.evaluate", {"expression": expr, "returnByValue": True}))
            return r.get("result", {}).get("value")

        async def wait_ready(timeout=15.0):
            """等「頁面完成 + 浮動購物車節點存在 + bcCart 就緒 + 字型載入完成」。
            2026-09-21：原本固定 sleep 3s，在慢頁面（重導、圖示字型）會量到
            「字型未載入→圖示退回文字」與大量 null 的假失敗。"""
            t0 = asyncio.get_event_loop().time()
            while True:
                ok = await eval_js(
                    "(document.readyState === 'complete')"
                    " && !!document.getElementById('bc-floating-cart')"
                    " && !!window.bcCart"
                    " && (document.fonts ? document.fonts.status === 'loaded' : true)")
                if ok:
                    return True
                if asyncio.get_event_loop().time() - t0 > timeout:
                    return False
                await asyncio.sleep(0.4)

        expected_size = {1440: 37, 1024: 37, 768: 34, 390: 31, 320: 31}   # 2026-09-21 三度縮小：37/34/31（再 −15%）
        # 2026-09-21（使用者指示「手機端平板端 bc-attract-buy 與個人圓鈕放大一點，桌面不動」）：
        #   buy 外盒 40×150（桌機，不變）／40×136（平板）／34×112（≤767）／30×96（≤575）
        #   個人圓鈕 50（桌機，不變）／48／42／36
        expected_buy = {1440: (40, 150), 1024: (40, 150), 768: (40, 136), 390: (30, 96), 320: (30, 96)}
        expected_profile = {1440: 50, 1024: 50, 768: 48, 390: 36, 320: 36}
        fails = []
        pos_map = {}   # {(w): {page: cart_y}} → 跨頁位置一致性（2026-09-21 使用者指示）

        for w, h, mobile in VIEWPORTS:
            await send(msg("Emulation.setDeviceMetricsOverride",
                           {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": mobile}))
            for name, path in PAGES:
                # 2026-09-21：每次導航加一次性參數——瀏覽器會對 HTML 做 heuristic 快取
                # （實測 390 那輪拿到舊版 HTML → 連帶舊 ?v= 的 CSS/JS，量到舊尺寸/舊 gap 的假失敗）
                sep = "&" if "?" in path else "?"
                await send(msg("Page.navigate", {"url": f"{BASE}{path}{sep}bcv={int(asyncio.get_event_loop().time() * 1000)}"}))
                ready = await wait_ready()
                if not ready:
                    # 慢速或重導頁面再試一次（強制忽略快取）
                    await send(msg("Page.reload", {"ignoreCache": True}))
                    ready = await wait_ready()
                r = await send(msg("Runtime.evaluate", {"expression": JS, "returnByValue": True}))
                v = r.get("result", {}).get("value", {})
                v["_ready"] = ready
                if not v.get("icon_glyph_ok"):
                    # 先讓浮動鈕可見並等圖示字型真正載入後再量一次（見 PREP_JS 說明）
                    await send(msg("Runtime.evaluate", {"expression": PREP_JS,
                                                        "awaitPromise": True, "returnByValue": True}))
                    await asyncio.sleep(0.5)
                    r = await send(msg("Runtime.evaluate", {"expression": JS, "returnByValue": True}))
                    v = r.get("result", {}).get("value", {})
                    v["_ready"] = ready
                    v["_after_font_prep"] = True
                print(f"=== {w}x{h} / {name} ===")
                print(json.dumps(v, ensure_ascii=False))

                tag = f"{w}/{name}"
                if not v.get("_ready"):
                    fails.append(f"{tag}: 頁面未就緒（逾時，量測可能不完整）")
                if v.get("icon_font_size") != f"{expected_size[w]}px":
                    fails.append(f"{tag}: 圖示尺寸 {v.get('icon_font_size')} != {expected_size[w]}px")
                bs = v.get("btn_style") or {}
                if bs.get("borderWidth") not in ("0px", None):
                    fails.append(f"{tag}: 仍有邊框 {bs.get('borderWidth')}")
                if bs.get("borderRadius") not in ("0px", None):
                    fails.append(f"{tag}: 仍有圓角 {bs.get('borderRadius')}")
                if bs.get("backgroundImage") not in ("none", None):
                    fails.append(f"{tag}: 仍有背景圖 {bs.get('backgroundImage')}")
                if bs.get("backgroundColor") not in ("rgba(0, 0, 0, 0)", "transparent", None):
                    fails.append(f"{tag}: 仍有底色 {bs.get('backgroundColor')}")
                if v.get("bar"):
                    if abs(v.get("center_diff_px", 99)) > 1:
                        fails.append(f"{tag}: 中心線偏差 {v.get('center_diff_px')}px（vs 可見長條）")
                    if not v.get("cart_top_ok"):
                        fails.append(f"{tag}: 圖示被推出畫面外 y={(v.get('cart_wrapper') or {}).get('y')}")
                    if v.get("overlaps_bar"):
                        fails.append(f"{tag}: 圖示與 Buy 長條重疊")
                    # 2026-09-21（使用者指示「手機端縮小浮動購物車間距」）：
                    #   間距期望值改讀 CSS 變數 --bc-fc-gap（桌面/平板 20px、手機 12px）
                    exp_gap = v.get("fc_gap_css")
                    if exp_gap is None:
                        exp_gap = 20
                    if v.get("placement") == "above-bar" and abs(v.get("gap_px", -99) - exp_gap) > 1:
                        fails.append(f"{tag}: 與 Buy 間距 {v.get('gap_px')}px != {exp_gap}px（--bc-fc-gap）")
                ist = v.get("initial_state") or {}
                if ist and not ist.get("cart_visible"):
                    fails.append(f"{tag}: 初始狀態未顯示浮動鈕圖示（display={ist.get('cart_display')}）")
                if ist and ist.get("badge_text") == "0" and not ist.get("badge_hidden"):
                    fails.append(f"{tag}: 數量 0 時仍顯示數字圓圈")
                if not v.get("hit_is_cart"):
                    fails.append(f"{tag}: 點擊中心未命中浮動鈕（{v.get('hit_at_center')}）")
                if not v.get("icon_glyph_ok"):
                    fails.append(f"{tag}: 圖示尺寸異常（寬 {v.get('icon_rect_w')}×高 {v.get('icon_rect_h')}"
                                 f"／比例 {v.get('icon_ratio')}／字級 {v.get('icon_font_size')}）")
                if not v.get("icon_is_mask"):
                    fails.append(f"{tag}: 圖示不是 onlineshop-cart.svg 的 mask（mask-image={v.get('icon_mask')}）")
                # 2026-11-11（使用者指示「onlineshop-cart.svg 縮小 30%」）：高度＝字級 × 0.735
                if v.get("icon_is_mask") and not v.get("icon_h_ok"):
                    fails.append(f"{tag}: 圖示高 {v.get('icon_rect_h')}px != 字級×0.735"
                                 f"（預期 {v.get('icon_h_expect')}px；原 1.05em 縮小 30%）")
                # 2026-11-11（使用者指示「數量移除圓圈、白字、對齊 SVG 中心點」）
                bd = v.get("badge") or {}
                if bd.get("exists"):
                    if bd.get("bg") not in ("rgba(0, 0, 0, 0)", "transparent"):
                        fails.append(f"{tag}: 數字仍有底色 {bd.get('bg')}（應為無圓圈）")
                    if bd.get("radius") not in ("0px", None):
                        fails.append(f"{tag}: 數字仍有圓角 {bd.get('radius')}")
                    if bd.get("border") not in ("0px", None):
                        fails.append(f"{tag}: 數字仍有邊框 {bd.get('border')}")
                    if bd.get("color") != "rgb(255, 255, 255)":
                        fails.append(f"{tag}: 數字顏色 {bd.get('color')} != rgb(255, 255, 255)")
                    if bd.get("dx") is None or abs(bd.get("dx")) > 1:
                        fails.append(f"{tag}: 數字未水平置中於圖示（dx={bd.get('dx')}px）")
                    # 2026-11-11：使用者指示「向上移動 6px」⇒ dy 應為 −6px（容差 ±1.5px）
                    if bd.get("dy") is None or abs(bd.get("dy") - (-6.0)) > 1.5:
                        fails.append(
                            f"{tag}: 數字垂直偏移不符（dy={bd.get('dy')}px，應為 −6±1.5px）"
                        )
                else:
                    fails.append(f"{tag}: 找不到浮動鈕數字 .bc-floating-cart-badge")
                # 2026-12-25（使用者指示「在圖示中央加入向下箭頭，若購物車為空時」）：
                #   空車 → .bc-fc-arrow 顯示（mask＝onlineshop-cart-arrow.svg、盒同圖示盒）；
                #   _updateBadge(3) → 箭頭隱藏、數字顯示；_updateBadge(0) → 還原
                aw = v.get("arrow") or {}
                if not aw.get("exists"):
                    fails.append(f"{tag}: 找不到空車箭頭 .bc-fc-arrow")
                else:
                    if "onlineshop-cart-arrow.svg" not in (aw.get("mask") or ""):
                        fails.append(f"{tag}: 箭頭不是 onlineshop-cart-arrow.svg 的 mask（{aw.get('mask')}）")
                    if aw.get("display") != "block":
                        fails.append(f"{tag}: 空車時箭頭未顯示（display={aw.get('display')}）")
                    if aw.get("dx") is None or abs(aw.get("dx")) > 1:
                        fails.append(f"{tag}: 箭頭未水平置中於圖示（dx={aw.get('dx')}px）")
                    if aw.get("dy") is None or abs(aw.get("dy")) > 1:
                        fails.append(f"{tag}: 箭頭盒未與圖示盒對齊（dy={aw.get('dy')}px）")
                    if not aw.get("size_ok"):
                        fails.append(f"{tag}: 箭頭盒 {aw.get('w')}×{aw.get('h')} 與圖示盒不一致")
                    if not aw.get("container_is_empty"):
                        fails.append(f"{tag}: 空車時容器缺少 .is-empty")
                tg = v.get("arrow_toggle") or {}
                if tg:
                    if (tg.get("has") or {}).get("arrow") != "none" \
                            or (tg.get("has") or {}).get("badge") == "none" \
                            or (tg.get("has") or {}).get("cls_empty"):
                        fails.append(f"{tag}: 有數量時箭頭未收起（{tg.get('has')}）")
                    if (tg.get("none") or {}).get("arrow") != "block" \
                            or (tg.get("none") or {}).get("badge") != "none" \
                            or not (tg.get("none") or {}).get("cls_empty"):
                        fails.append(f"{tag}: 回到空車時箭頭未恢復（{tg.get('none')}）")
                else:
                    fails.append(f"{tag}: 無法驗證空車／有數量的切換（_updateBadge 不可用？）")
                if name == "index" and v.get("yama_header_bot_display") != "none":
                    fails.append(f"{tag}: header-bot 未隱藏（{v.get('yama_header_bot_display')}）")
                # 2026-09-21（使用者指示）：
                #   · .weather 全站隱藏、僅 about 頁顯示
                #   · 浮動購物車全站位置與 index 相同（盒上緣對齊 navbar-brand 頂邊）
                # 2026-10-14：bc-weather.js 改為 about ＋ index 都載入（首頁 hero 的
                #   #bc-stage-clock 也要同一顆天氣元件）→ 下方斷言由「非 about 一律未載入」
                #   改為「index/about 需載入、其餘頁面未載入」。
                wx = v.get("weather") or {}
                if name == "about":
                    if wx.get("visibility") != "visible":
                        fails.append(f"{tag}: about 頁 weather 應可見（目前 {wx.get('visibility')}）")
                    if not wx.get("has_visible_class"):
                        fails.append(f"{tag}: about 頁缺少 .weather--visible")
                    if not wx.get("script_loaded"):
                        fails.append(f"{tag}: about 頁未載入 bc-weather.js")
                else:
                    if wx.get("visibility") != "hidden":
                        fails.append(f"{tag}: weather 應隱藏（目前 {wx.get('visibility')}）")
                    if wx.get("has_visible_class"):
                        fails.append(f"{tag}: 非 about 頁卻有 .weather--visible")
                    if name == "index":
                        # 2026-10-14：首頁 hero 的 #bc-stage-clock 內也有天氣元件 → 需載入
                        if not wx.get("script_loaded"):
                            fails.append(f"{tag}: index 頁未載入 bc-weather.js")
                    elif wx.get("script_loaded"):
                        fails.append(f"{tag}: 非 about/index 頁不應載入 bc-weather.js")
                anchor = v.get("navbar_brand_top")
                exp_top = v.get("expected_cart_top")
                cw = v.get("cart_wrapper") or {}
                if exp_top is not None and abs((cw.get("y") if cw.get("y") is not None else -999) - exp_top) > 1:
                    fails.append(f"{tag}: 浮動鈕 top {cw.get('y')} 未對齊預期基準 {exp_top}"
                                 f"（navbar-brand {anchor}／weather 讓位）")
                if v.get("overlaps_weather") and (v.get("weather") or {}).get("visibility") == "visible":
                    fails.append(f"{tag}: 浮動鈕與 weather 天氣元件重疊")
                if not v.get("menu_hidden"):
                    fails.append(f"{tag}: 右上角漢堡選單未隱藏"
                                 f"（toggler display={v.get('toggler_display')}／menu 寬 {v.get('menu_rect_w')}）")
                if v.get("bar"):
                    eb = expected_buy[w]
                    barv = v.get("buy_box") or v.get("bar") or {}
                    if abs((barv.get("w") or 0) - eb[0]) > 1 or abs((barv.get("h") or 0) - eb[1]) > 1:
                        fails.append(f"{tag}: Buy 外盒 {barv.get('w')}×{barv.get('h')} != {eb[0]}×{eb[1]}"
                                     f"（手機/平板加大、桌面不動）")
                    pv = v.get("profile") or {}
                    if abs((pv.get("w") or 0) - expected_profile[w]) > 1:
                        fails.append(f"{tag}: 個人圓鈕 {pv.get('w')}×{pv.get('h')}"
                                     f" != {expected_profile[w]}×{expected_profile[w]}")
                    if not v.get("buy_visible"):
                        fails.append(f"{tag}: bc-attract-buy 不可見（應與 index 相同）")
                    if not v.get("profile_visible"):
                        fails.append(f"{tag}: bc-attract-profile 不可見（應與 index 相同）")
                    if v.get("placement") == "above-bar" and not v.get("profile_below_bar"):
                        fails.append(f"{tag}: 個人圓鈕不在 Order 長條下方（堆疊順序與 index 不符）")
                    # 2026-11-11（使用者指示「bc-attract-buy and bc-attract-profile 加大間隔 6px」）：
                    #   間距期望值讀 CSS 變數 --bc-buy-profile-gap（現 14px）
                    exp_pg = v.get("profile_gap_css")
                    if exp_pg is None:
                        exp_pg = 14
                    if v.get("profile_gap_px") is not None and abs(v.get("profile_gap_px") - exp_pg) > 1:
                        fails.append(f"{tag}: 長條↔個人圓鈕間距 {v.get('profile_gap_px')}px"
                                     f" != {exp_pg}px（--bc-buy-profile-gap）")
                if v.get("attract_pending"):
                    fails.append(f"{tag}: .bc-attract-pending 未移除（整組可能仍隱藏）")
                if v.get("overlaps_brand"):
                    fails.append(f"{tag}: 浮動鈕與 navbar logo 重疊")
                if v.get("toggler_clickable") is False:
                    fails.append(f"{tag}: 漢堡選單被浮動鈕蓋住（無法點擊）")
                # 跨頁一致性只比「weather 隱藏」的頁面（about 因讓開天氣會略低，另以 expected_cart_top 驗）
                pos_map.setdefault(w, {})[name] = (cw.get("y") if wx.get("visibility") == "hidden" else None)
                if not v.get("no_overflow"):
                    fails.append(f"{tag}: 水平溢出")
                if not v.get("font_icons_ready"):
                    fails.append(f"{tag}: Material Icons 字型未就緒")

        # 2026-09-21（使用者指示）：浮動鈕在「所有模板」的位置必須一致（＝與 index 相同）
        for w, per in sorted(pos_map.items()):
            ys = {k: val for k, val in per.items() if val is not None}
            if len(ys) > 1 and len({round(val) for val in ys.values()}) > 1:
                fails.append(f"{w}px：浮動鈕位置跨頁不一致 {ys}")

        print("\n=== 檢查結果 ===")
        if fails:
            print(f"✗ {len(fails)} 項未通過：")
            for f in fails:
                print("  - " + f)
        else:
            print("✓ 全部通過（尺寸／無框無底／中心線貼齊／點擊命中／yama 隱藏／無溢出／字型"
                  "／weather 顯示範圍／跨頁位置一致／不遮 navbar）")

        try:
            urllib.request.urlopen("http://127.0.0.1:9222/json/close/" + tab["id"])
        except Exception:
            pass


if __name__ == "__main__":
    asyncio.run(main())
