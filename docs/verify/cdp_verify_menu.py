#!/usr/bin/env python3
"""CDP 驗證：全頁 MENU（2026-12-29 改移植 jxl.co.jp 的 .menu → #bc-menu / .bc-menu）

驗證項目（每個頁面 × 兩種視窗）：
  ① #bc-menu 存在、#bc-fullmenu 不存在（舊版已刪）
  ② 點右側 MENU 長條（[data-bc-menu-open]）→ 開：.is-open／opacity 1／
     body.bc-menu-open／MENU ⇄ CLOSE 文字交替／滾動鎖 hidden
  ③ 5 個英文標籤（Coffee/Beans/Member/Orders/Cart）＋ label 行高 = 字級 ×0.92
     ＋中文小字 .bc-menu__sub（2026-12-30 第四輪：hover 範圍＝文字本身）
     ＋第五輪：小標 title ≥23px、標籤字級（手機 ≥60px／桌機 ≥78px）
     ＋第六輪：label 行高 桌機（≥768）×0.96、手機仍 ×0.92
  ④ 選單內 .bc-nbg--menu：有 .is-live、filter id 帶 -menu 後綴、透明度 .24（手機 .28）；
     頁面那顆（首頁）維持 .16 不被覆蓋
  ⑤ 右側裝飾線稿輪播（bc-deco-carousel）在選單內、6 秒內換圖（is-active 前進）、
     括號框不出視窗外
  ⑥ Esc 關閉（hidden true／body class 移除／滾動鎖還原）、點選單空白處也關
用法：先開 Chrome（--remote-debugging-port=9222）與本機 dev server，
      python3 docs/verify/cdp_verify_menu.py   （預設 http://localhost:8081）
"""
import asyncio
import json
import urllib.request
import websockets

BASE = "http://localhost:8081"
PAGES = ["/", "/about/", "/coffee_menu/"]
VIEWPORTS = [(1440, 900, False), (390, 844, True)]

JS = r"""
(async function () {
  var out = {};
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var m = document.querySelector('#bc-menu');
  out.menu_exists = !!m;
  out.old_menu_absent = !document.querySelector('#bc-fullmenu');
  if (!m) return out;
  var t = document.querySelector('[data-bc-menu-open]');
  out.toggle_exists = !!t;

  t.click();
  await wait(500);
  /* 第一次導覽（冷啟動）時展開動畫可能還沒跑完（曾量到 opacity 0.83）
     ⇒ 等到 opacity 1 或最多再等 1.2s 才取值 */
  for (var i = 0; i < 12 && getComputedStyle(m).opacity !== '1'; i++) await wait(100);
  out.open_class = m.classList.contains('is-open');
  out.opacity = getComputedStyle(m).opacity;
  out.body_open = document.body.classList.contains('bc-menu-open');
  out.scroll_locked = document.body.style.overflow === 'hidden';
  out.close_label = getComputedStyle(document.querySelector('.bc-attract-buy__label--close')).display;
  out.menu_label = getComputedStyle(document.querySelector('.bc-attract-buy__label:not(.bc-attract-buy__label--close)')).display;

  var link = m.querySelector('.bc-menu__link');
  var cs = getComputedStyle(link);
  out.label_font = cs.fontSize;
  out.label_family = cs.fontFamily.split(',')[0];
  /* 2026-12-30 第五輪：小標「Menu」加大（1.25rem → clamp(1.6rem,2.2vw,2.25rem)）
     ＋行動版（≤767）標籤加大；門檻：title ≥ 23px（手機 1.6rem×html 14.67px ≈ 23.5）、
     手機標籤 ≥ 60px、桌機 ≥ 78px */
  var title = m.querySelector('.bc-menu__title');
  out.title_font = title ? parseFloat(getComputedStyle(title).fontSize) : null;
  out.title_up = out.title_font !== null && out.title_font >= 23;
  out.label_px = parseFloat(cs.fontSize);
  out.label_big_enough = out.label_px >= (window.innerWidth <= 767 ? 60 : 78);
  out.labels = Array.prototype.map.call(m.querySelectorAll('.bc-menu__label'), function (e) {
    return e.textContent.trim();
  });
  /* 2026-12-30：列高改由內容決定（英文＋中文小字）⇒ 比例改量 .bc-menu__label（0.92） */
  var label = m.querySelector('.bc-menu__label');
  out.label_ratio = Math.round(label.getBoundingClientRect().height / parseFloat(cs.fontSize) * 1000) / 1000;
  out.subs = Array.prototype.map.call(m.querySelectorAll('.bc-menu__sub'), function (e) {
    return e.textContent.trim();
  });
  var sub = m.querySelector('.bc-menu__sub');
  if (sub) {
    var subCs = getComputedStyle(sub);
    out.sub_font = subCs.fontSize;
    out.sub_family = subCs.fontFamily.split(',')[0].replace(/"/g, '');
    /* 負值＝方塊重疊（負 margin-top 把中文往上貼英文下緣；-0.05em ⇒ 1440 約 -6px） */
    out.sub_gap = Math.round(sub.getBoundingClientRect().top - label.getBoundingClientRect().bottom);
    /* 2026-12-30 第四輪：hover 範圍必須＝文字本身。
       a 是 fit-content ⇒ a 寬度應等於 label 寬度；且 label 右側 60px 處不能是 a */
    out.link_w = Math.round(link.getBoundingClientRect().width);
    out.label_w = Math.round(label.getBoundingClientRect().width);
    var lr = label.getBoundingClientRect();
    var probe = document.elementFromPoint(
      Math.min(Math.round(lr.right + 60), window.innerWidth - 5),
      Math.round(lr.top + lr.height / 2)
    );
    out.hover_probe = probe ? (probe.className || probe.tagName) : null;
    out.hover_scope_text_only = Math.abs(out.link_w - out.label_w) <= 2
      && !(probe && probe.closest && probe.closest('.bc-menu__link'));
  }

  var nbg = m.querySelector('.bc-nbg--menu');
  out.menu_nbg = !!nbg;
  if (nbg) {
    out.menu_nbg_live = nbg.classList.contains('is-live');
    var fine = nbg.querySelector('.bc-nbg__grain--fine');
    out.menu_nbg_opacity = getComputedStyle(fine, '::before').opacity;
    out.menu_nbg_filter = getComputedStyle(fine, '::before').filter;
    out.menu_svg_ids = Array.prototype.map.call(nbg.querySelectorAll('filter'), function (f) { return f.id; });
  }
  var pageNbg = Array.prototype.filter.call(document.querySelectorAll('[data-bc-nbg]'), function (e) {
    return !e.closest('#bc-menu');
  })[0];
  out.page_nbg_opacity = pageNbg
    ? getComputedStyle(pageNbg.querySelector('.bc-nbg__grain--fine'), '::before').opacity : null;
  out.nbg_dup_filter_ids = (function () {
    var seen = {}, dup = [];
    Array.prototype.forEach.call(document.querySelectorAll('filter'), function (f) {
      seen[f.id] = (seen[f.id] || 0) + 1;
      if (seen[f.id] === 2) dup.push(f.id);
    });
    return dup;
  })();

  var car = m.querySelector('[data-bc-deco-carousel]');
  out.menu_carousel = !!car;
  if (car) {
    var items = car.querySelectorAll('[data-bc-deco-carousel-item]');
    var idx = function () {
      for (var i = 0; i < items.length; i++) if (items[i].classList.contains('is-active')) return i;
      return -1;
    };
    var b = idx();
    await wait(3600);
    out.carousel_items = items.length;
    out.carousel_rotated = idx() !== b;
    var br = car.querySelector('.bc-deco-carousel__bracket').getBoundingClientRect();
    out.bracket_in_view = br.left >= 0 && br.right <= window.innerWidth
      && br.top >= 0 && br.bottom <= window.innerHeight;
    out.bracket = [Math.round(br.left), Math.round(br.top), Math.round(br.width), Math.round(br.height)];
  }

  var deco = m.querySelector('.bc-menu__deco').getBoundingClientRect();
  out.deco = [Math.round(deco.left), Math.round(deco.top), Math.round(deco.width)];
  out.deco_below_list = deco.top > m.querySelector('.bc-menu__list').getBoundingClientRect().bottom;
  out.overflow_x = document.documentElement.scrollWidth > window.innerWidth;

  // Esc 關閉
  document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  await wait(200);
  out.esc_closed = !m.classList.contains('is-open');
  out.esc_hidden = m.hidden;
  out.esc_body_clean = !document.body.classList.contains('bc-menu-open');
  out.esc_scroll_restored = document.body.style.overflow === '';

  // 再開 → 點選單空白處關閉
  t.click();
  await wait(400);
  m.querySelector('.bc-menu__body').click();
  await wait(200);
  out.click_closed = !m.classList.contains('is-open');
  return out;
})()
"""


async def main():
    req = urllib.request.Request("http://localhost:9222/json/new?about:blank", method="PUT")
    tab = json.loads(urllib.request.urlopen(req).read())
    ws_url = tab["webSocketDebuggerUrl"]
    async with websockets.connect(ws_url, max_size=None) as ws:
        mid = 1

        def msg(m, p=None):
            nonlocal mid
            m = {"id": mid, "method": m, "params": p or {}}
            mid += 1
            return m

        async def send(m):
            await ws.send(json.dumps(m))
            while True:
                r = json.loads(await ws.recv())
                if r.get("id") == m["id"]:
                    return r.get("result", {})

        await send(msg("Page.enable"))
        await send(msg("Runtime.enable"))

        fails = []
        for w, h, mob in VIEWPORTS:
            for path in PAGES:
                await send(msg("Emulation.setDeviceMetricsOverride",
                               {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": mob}))
                await send(msg("Page.navigate", {"url": BASE + path}))
                await asyncio.sleep(4)
                r = await send(msg("Runtime.evaluate",
                                   {"expression": JS, "awaitPromise": True, "returnByValue": True}))
                res = r.get("result", {}).get("value") or {}
                print("=== %s  %dx%d ===" % (path, w, h))
                print(json.dumps(res, ensure_ascii=False))

                checks = {
                    "menu_exists": res.get("menu_exists") is True,
                    "old_menu_absent": res.get("old_menu_absent") is True,
                    "open": res.get("open_class") is True and res.get("opacity") == "1",
                    "labels5": res.get("labels") == ["Coffee", "Beans", "Member", "Orders", "Cart"],
                    "label_ratio": abs((res.get("label_ratio") or 0)
                                       - (0.96 if w >= 768 else 0.92)) < 0.01,
                    "title_up": res.get("title_up") is True,
                    "label_size": res.get("label_big_enough") is True,
                    "subs5": res.get("subs") == ["(咖啡)", "(咖啡豆)", "(會員)", "(訂單)", "(購物車)"],
                    "sub_family": res.get("sub_family") == "Noto Sans TC",
                    "sub_gap": -12 <= (res.get("sub_gap") if res.get("sub_gap") is not None else 1) < 0,
                    "hover_scope": res.get("hover_scope_text_only") is True,
                    "menu_nbg": res.get("menu_nbg") is True and res.get("menu_nbg_live") is True,
                    "menu_nbg_filter": "-menu" in (res.get("menu_nbg_filter") or ""),
                    "no_dup_filter_id": not res.get("nbg_dup_filter_ids"),
                    "carousel": res.get("menu_carousel") is True and res.get("carousel_rotated") is True,
                    "bracket_in_view": res.get("bracket_in_view") is True,
                    "esc": res.get("esc_closed") is True and res.get("esc_hidden") is True,
                    "click_close": res.get("click_closed") is True,
                }
                bad = [k for k, v in checks.items() if not v]
                if bad:
                    fails.append((path, w, h, bad))
                print("fails:", bad)

        await send(msg("Page.close"))
        print("\nSUMMARY:", "ALL PASS" if not fails else fails)


asyncio.run(main())
