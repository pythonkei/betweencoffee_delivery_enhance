#!/usr/bin/env python3
"""CDP 驗證：/bean/<id>/ 頁尾「推薦其他咖啡豆」展開清單 .bc-bean-scroll（2026-12-17）。

移植 decathlonyestalgia.com 的 .c-footer-list（配色改品牌深底）；模組＝
static/css/bc-bean-scroll.css、static/js/bc-bean-scroll.js、
partials/bc_bean_scroll.html；資料 views.Bean 的 bean_recommends（隨機 4、排除本頁）。

驗證項目
  A. @1280：4 列互不重複、不含本頁、href=/bean/<n>/、初始只第 1 列展開（aria 同步）、
     標題字級統一且不溢出、media 450、inner 1100、展開列 content 高 == inner 高、
     其餘 0、media transition==none（不吃全域 a{transition:.3s all}）、留白 96、
     緊接 footer 前、無水平溢出、下捲 openIdx 單調 0→3 且全程只 1 列展開、
     點未展開標題不跳頁且展開、點已展開標題前往該豆頁。
  B. @390：4 列、media 180、字級統一不溢出、留白 96/160、無水平溢出、
     捲動換列（2026-12-18 起手機同桌機：openIdx 單調 0→3、換列後豆名上緣 ≥ topSafe
     124＝模糊帶 112＋12、整列落於視窗內、上捲遞減回 0）、點未展開標題展開且不跳頁。
  C. 連續 3 次載入順序不全相同。
依賴：websockets；CDP 9222 見 docs/verify/CDP_SETUP.md；Django 8081。
"""
import asyncio
import json
import urllib.request

import websockets

BEAN_ID = 7
URL_BEAN = f"http://localhost:8081/bean/{BEAN_ID}/"

JS_STATE = r"""
(function () {
  var sec = document.querySelector('[data-bc-bs]');
  if (!sec) { return { found: false }; }
  var items = [].slice.call(sec.querySelectorAll('[data-bc-bs-item]'));
  var g = function (sel) { return items.map(function (li) { return li.querySelector(sel); }); };
  var titles = g('[data-bc-bs-title]'), contents = g('[data-bc-bs-content]');
  var inners = g('[data-bc-bs-inner]');
  var media = sec.querySelector('.bc-bean-scroll__media');
  var rg = document.createRange();
  var tw = titles.map(function (t) {
    rg.selectNodeContents(t);
    return Math.round(rg.getBoundingClientRect().width);
  });
  var next = sec.nextElementSibling;
  return {
    found: true,
    has_js: sec.classList.contains('bc-bs--js'),
    n: items.length,
    names: titles.map(function (t) { return t.textContent.trim(); }),
    hrefs: titles.map(function (t) { return t.getAttribute('href'); }),
    open_idx: items.map(function (li) { return li.classList.contains('is-open'); }).indexOf(true),
    open_count: items.filter(function (li) { return li.classList.contains('is-open'); }).length,
    aria: titles.map(function (t) { return t.getAttribute('aria-expanded'); }),
    fs: titles.map(function (t) { return Math.round(parseFloat(getComputedStyle(t).fontSize) * 100) / 100; }),
    title_w: titles.map(function (t) { return t.clientWidth; }),
    text_w: tw,
    media_w: Math.round(media.getBoundingClientRect().width),
    media_tr: getComputedStyle(media).transition,
    inner_w: Math.round(inners[0].getBoundingClientRect().width),
    content_h: contents.map(function (c) { return Math.round(c.getBoundingClientRect().height); }),
    inner_h: inners.map(function (i) { return i.offsetHeight; }),
    label_op: getComputedStyle(sec.querySelector('.bc-bean-scroll__label')).opacity,
    space_top: getComputedStyle(sec).paddingTop,
    space_bottom: getComputedStyle(sec).paddingBottom,
    overflow_x: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    next_tag: next ? next.tagName : '',
    next_cls: next ? String(next.className) : '',
    blur_h: (function () {
      var b = document.querySelector('.bc-top-blur');
      return b ? Math.round(b.getBoundingClientRect().height) : 0;
    })()
  };
})()
"""

JS_SCROLL = r"""
(async function () {
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var its = function () { return [].slice.call(document.querySelectorAll('[data-bc-bs-item]')); };
  var probe = function () {
    var list = its(), oi = -1, c = 0;
    list.forEach(function (li, i) {
      if (li.classList.contains('is-open')) { oi = i; c++; }
    });
    var t = oi > -1 ? list[oi].querySelector('[data-bc-bs-title]') : null;
    var k = oi > -1 ? list[oi].querySelector('[data-bc-bs-content]') : null;
    var tr = t ? t.getBoundingClientRect() : null;
    var kr = k ? k.getBoundingClientRect() : null;
    return {
      oi: oi, c: c,
      tt: tr ? tr.top : null,                    // 展開列標題上緣
      tc: tr ? tr.top + tr.height / 2 : null,   // 展開列標題中心
      ct: kr ? kr.top : null,                    // 展開內容上緣
      cb: kr ? kr.bottom : null                  // 展開內容下緣
    };
  };
  var H = window.innerHeight;
  var seq = [], one = [], ev = [], up = [];
  var prev, s, q, step;
  // 換列「當下」的標題中心：60ms 輪詢會被 0.45s 動畫污染（已上移 ~28px），
  // 改用 MutationObserver 在 .is-open 剛加上（microtask、transition progress 0）時量。
  var trigs = [];
  var root = document.querySelector('[data-bc-bs]');
  var mo = new MutationObserver(function (muts) {
    muts.forEach(function (m) {
      var t = m.target;
      if (m.attributeName !== 'class' || !t.classList.contains('is-open')) { return; }
      if (!t.hasAttribute('data-bc-bs-item')) { return; }
      var tr = t.querySelector('[data-bc-bs-title]').getBoundingClientRect();
      trigs.push({ idx: its().indexOf(t), tc: Math.round(tr.top + tr.height / 2) });
    });
  });
  if (root) { mo.observe(root, { subtree: true, attributes: true, attributeFilter: ['class'] }); }
  var popTrig = function (idx) {
    for (var k = trigs.length - 1; k >= 0; k--) {
      if (trigs[k].idx === idx) { var v = trigs[k].tc; trigs.splice(k, 1); return v; }
    }
    return null;
  };

  window.scrollTo(0, 0);
  await wait(300);
  s = probe();
  seq.push(s.oi);
  one.push(s.c);
  prev = s.oi;
  // 16px 細步：換列落在「換列線」附近量測（80px 一步的溢量會把標題中心推離落點）
  // 一律用相對 scrollBy：換列後 JS 的 pin() 會補償捲動（把新列標題釘住），
  // 絕對 scrollTo 會把補償抵銷掉，量到的就不是使用者實際看到的位置。
  // 下捲（換列後要等 transition 0.45s ＋ pin 520ms 走完）
  var maxY = function () { return document.documentElement.scrollHeight - window.innerHeight; };
  for (step = 0; step < 600; step++) {
    window.scrollBy(0, 16);
    await wait(60);
    s = probe();
    if (s.oi !== prev) {
      var tj = popTrig(s.oi);
      ev.push({ y: Math.round(window.pageYOffset), idx: s.oi,
        tc_trig: tj === null ? Math.round(s.tc) : tj });
      await wait(700);                       // 等 0.45s 高度 transition ＋ pin 補償走完
      q = probe();
      ev[ev.length - 1].tt = Math.round(q.tt);
      ev[ev.length - 1].tc = Math.round(q.tc);
      ev[ev.length - 1].ct = Math.round(q.ct);
      ev[ev.length - 1].cb = Math.round(q.cb);
      ev[ev.length - 1].c = q.c;
      prev = q.oi;
      seq.push(q.oi);
      one.push(q.c);
    }
    if (window.pageYOffset >= maxY() - 2) { break; }
  }

  await wait(300);
  prev = probe().oi;
  for (step = 0; step < 600; step++) {
    window.scrollBy(0, -16);
    await wait(60);
    s = probe();
    if (s.oi !== prev) {
      var uj = popTrig(s.oi);
      up.push({ y: Math.round(window.pageYOffset), idx: s.oi,
        tc_trig: uj === null ? Math.round(s.tc) : uj });
      await wait(700);
      q = probe();
      up[up.length - 1].tt = Math.round(q.tt);
      up[up.length - 1].tc = Math.round(q.tc);
      up[up.length - 1].ct = Math.round(q.ct);
      up[up.length - 1].cb = Math.round(q.cb);
      up[up.length - 1].c = q.c;
      prev = q.oi;
      one.push(q.c);
    }
    if (window.pageYOffset <= 0) { break; }
  }

  mo.disconnect();
  return {
    H: H, max: maxY(), seq: seq, ev: ev, up: up,
    one_open_always: one.every(function (x) { return x === 1; })
  };
})()
"""

JS_CLICK_CLOSED = r"""
(async function () {
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var items = [].slice.call(document.querySelectorAll('[data-bc-bs-item]'));
  var idx = -1;
  items.forEach(function (li, i) { if (idx < 0 && !li.classList.contains('is-open')) { idx = i; } });
  if (idx < 0) { return { clicked: -1 }; }
  items[idx].querySelector('[data-bc-bs-title]').click();
  await wait(900);
  var open = items.map(function (li) { return li.classList.contains('is-open'); }).indexOf(true);
  var h = Math.round(items[open].querySelector('[data-bc-bs-content]').getBoundingClientRect().height);
  return {
    clicked: idx, open: open, h: h, url: location.pathname,
    href: items[idx].querySelector('[data-bc-bs-title]').getAttribute('href')
  };
})()
"""

JS_JITTER = r"""
(async function () {
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var oi = function () {
    var list = [].slice.call(document.querySelectorAll('[data-bc-bs-item]'));
    return list.map(function (li) { return li.classList.contains('is-open'); }).indexOf(true);
  };
  window.scrollTo(0, 0);
  await wait(250);
  var max = document.documentElement.scrollHeight - window.innerHeight;
  var hit = -1;
  // 16px 細步（同 JS_SCROLL）：字級縮小後相鄰兩次換列只差 ~titleH（<69px），
  // 80px 粗步的 hit 可能已越過下一次換列門檻 → ±8px 就會踩到
  for (var step = 0; step < 600; step++) {
    window.scrollBy(0, 16);
    await wait(60);
    if (oi() === 1) { hit = Math.round(window.pageYOffset); break; }
    if (window.pageYOffset >= max - 2) { break; }
  }
  if (hit < 0) { return { hit: -1 }; }
  await wait(700);                          // 等 transition 0.45s ＋ pin 補償走完
  hit = Math.round(window.pageYOffset);     // 補償後的實際落點（pin 會把捲動位置往回帶）
  var base = oi();
  var offs = [-4, 4, -1, 1, -2, 2, -8, 8];
  var o = [];
  for (var i = 0; i < offs.length; i++) {
    window.scrollTo(0, hit + offs[i]);
    await wait(140);
    o.push(oi());
  }
  return { hit: hit, base: base, o: o };
})()
"""


def _num(px):
    return float(str(px).replace("px", "").strip())


async def main():
    req = urllib.request.Request("http://localhost:9222/json/new?about:blank", method="PUT")
    tab = json.loads(urllib.request.urlopen(req).read())
    ws_url = tab["webSocketDebuggerUrl"]

    fails, notes, npass = [], [], 0

    async with websockets.connect(ws_url, max_size=80 * 1024 * 1024) as ws:
        mid = 1

        def msg(m, p=None):
            nonlocal mid
            out = {"id": mid, "method": m, "params": p or {}}
            mid += 1
            return out

        async def send(m):
            await ws.send(json.dumps(m))
            while True:
                r = json.loads(await ws.recv())
                if r.get("id") == m["id"]:
                    return r.get("result", {})

        async def ev(expr):
            r = await send(msg("Runtime.evaluate", {
                "expression": expr, "returnByValue": True, "awaitPromise": True}))
            if "exceptionDetails" in r:
                return {"__error__": json.dumps(r["exceptionDetails"])[:300]}
            res = r.get("result", {})
            if res.get("subtype") == "error":
                return {"__error__": res.get("description")}
            return res.get("value")

        def chk(cond, label, detail=""):
            nonlocal npass
            if cond:
                print(f"  \033[32mPASS\033[0m {label}")
                npass += 1
            else:
                print(f"  \033[31mFAIL\033[0m {label} {detail}")
                fails.append(f"{label} {detail}")

        async def goto(url, w, h, mob, sleep=3.0):
            await send(msg("Emulation.setDeviceMetricsOverride",
                           {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": mob}))
            await send(msg("Page.navigate", {"url": url}))
            await asyncio.sleep(sleep)
            await ev("window.scrollTo(0,0)")
            await asyncio.sleep(0.3)

        await send(msg("Page.enable"))
        await send(msg("Runtime.enable"))

        # ================= A. @1280 =================
        print("\n===== /bean/<id>/ @ 1280px =====")
        await goto(URL_BEAN, 1280, 720, False)
        st = await ev(JS_STATE)
        if not st or st.get("__error__") or not st.get("found"):
            chk(False, "找到 .bc-bean-scroll", str(st)[:200])
            return 1
        chk(st["has_js"], "section 有 .bc-bs--js（JS 已接管）")
        chk(st["n"] == 4, "清單 4 列", st["n"])
        chk(len(set(st["names"])) == st["n"], "4 列互不重複", st["names"])
        chk(all(h.startswith("/bean/") and h != f"/bean/{BEAN_ID}/" for h in st["hrefs"]),
            "href 皆 /bean/<n>/ 且不含本頁", st["hrefs"])
        chk(st["open_count"] == 1 and st["open_idx"] == 0, "初始只有第 1 列展開",
            (st["open_count"], st["open_idx"]))
        chk(len(set(st["fs"])) == 1, "4 列標題字級統一", st["fs"])
        chk(all(tw <= w for w, tw in zip(st["title_w"], st["text_w"])),
            "標題文字不溢出（fit-to-width）", list(zip(st["title_w"], st["text_w"])))
        exp_media = round(min(450, max(180, 0.50 * 720 - 20)))   # 340
        chk(st["media_w"] == exp_media,
            f"豆照寬 {exp_media}（min(450px, max(180px, 50vh−20px)) @720）", st["media_w"])
        chk(st["media_w"] >= 330, "豆照 ≥ 330（12-17 使用者：270 再大一點）", st["media_w"])
        # 每次隨機抽 4 個豆名：抽到的都短 → 不需縮字（維持基準 81px@1280）；
        # 重點是最長那列 ≤ 容器寬 × 0.56（FIT_RATIO）
        ratio = max(st["text_w"]) / float(st["title_w"][0])
        chk(ratio <= 0.58 and st["fs"][0] <= 81,
            "最長標題 ≤ 容器寬 0.56（FIT_RATIO；短名不縮字，維持 81px）",
            (max(st["text_w"]), st["title_w"][0], round(ratio, 3), st["fs"][0]))
        chk(st["inner_w"] == 1100, "展開區內層寬 1100（2026-12-17 加寬放兩側文字）", st["inner_w"])
        chk(st["content_h"][0] == st["inner_h"][0] and st["content_h"][0] > 0,
            "展開列 content 高 == inner 高", (st["content_h"][0], st["inner_h"][0]))
        chk(all(h == 0 for h in st["content_h"][1:]), "其餘列 content 高 0", st["content_h"])
        chk(st["aria"][0] == "true" and all(a == "false" for a in st["aria"][1:]),
            "aria-expanded 與展開狀態一致", st["aria"])
        chk(st["media_tr"] == "none", "豆照 <a> 不吃全域 a{transition:.3s all}", st["media_tr"])
        chk(_num(st["label_op"]) == 1, "展開列 label opacity 1", st["label_op"])
        chk(_num(st["space_top"]) == 180, "區塊上方留白 180px（≥1024）", st["space_top"])
        chk(_num(st["space_bottom"]) == 280, "區塊與 footer 間留白 280px（≥1024）", st["space_bottom"])
        chk(st["next_tag"] == "FOOTER" or "footer" in st["next_cls"].lower(),
            "section 緊接 footer 之前", (st["next_tag"], st["next_cls"][:40]))
        chk(st["overflow_x"] <= 0, "無水平溢出", st["overflow_x"])
        notes.append(f"@1280: fs={st['fs'][0]}px, text_w={st['text_w']}, title_w={st['title_w'][0]}")

        sc = await ev(JS_SCROLL)
        if sc.get("__error__"):
            chk(False, "捲動換列探測", sc["__error__"])
        else:
            H = sc["H"]
            idxs = sc["seq"]
            chk(sc["one_open_always"], "捲動全程只有 1 列展開", sc["seq"])
            chk(idxs == sorted(idxs) and idxs[0] == 0 and idxs[-1] == len(st["names"]) - 1,
                "下捲 openIdx 單調 0→3", idxs)
            evs = sc["ev"]
            chk(len(evs) == len(st["names"]) - 1 and all(e["idx"] == k + 1 for k, e in enumerate(evs)),
                "下捲逐列換一次（共 3 次）", [(e["idx"], e["y"]) for e in evs])
            # 換列線＝整塊（豆名＋豆照）在整個視窗垂直置中，上緣夾 TOP_SAFE 156：
            #   line = max(156 + 標題高/2, (H − (標題高 + 展開高)) / 2 + 標題高 / 2)

            def _line(e):
                th = 2 * (e["tc"] - e["tt"])      # 標題高 ＝（中心 − 上緣）×2
                ch = e["cb"] - e["ct"]            # 展開高
                return max(156 + th / 2, (H - (th + ch)) / 2 + th / 2)

            chk(all(e["tc_trig"] >= 156 for e in evs),
                "下捲：豆名中心捲到安全區內就換列（不被 .bc-top-blur 144px 蓋住）",
                [e["tc_trig"] for e in evs])
            chk(all(e["c"] == 1 for e in evs), "換列後仍只有 1 列展開",
                [e["c"] for e in evs])
            chk(all(e["tc"] >= 0 and e["ct"] >= 0 and e["cb"] <= H for e in evs),
                "下捲換列後（標題＋豆照）完整落在視窗內",
                [(e["tc"], e["ct"], e["cb"], H) for e in evs])
            chk(all(abs(e["tc_trig"] - _line(e)) <= 24 for e in evs),
                "下捲換列線＝整塊在視窗置中線（上緣夾 TOP_SAFE；12-17：太低→置中整個視窗）",
                [(e["tc_trig"], round(_line(e))) for e in evs])
            chk(all(e["tc"] <= H * 0.50 - 24 for e in evs),
                "換完列豆名在視窗上半（< 50%）", [(e["tc"], round(H * 0.50)) for e in evs])
            # pin() 補償捲動 → 換完列標題仍停在觸發位置，照片才能放大
            chk(all(abs(e["tc"] - e["tc_trig"]) <= 24 for e in evs),
                "換列後豆名停在觸發位置（pin 補償捲動）",
                [(e["tc"], e["tc_trig"]) for e in evs])
            chk(all(abs((e["tt"] + e["cb"]) / 2 - H / 2) <= 30 for e in evs),
                "換完列：整塊（豆名上緣～照片下緣）中心 ≈ 視窗中心（偏高由 TOP_SAFE 夾住）",
                [(round((e["tt"] + e["cb"]) / 2), H // 2) for e in evs])
            # 目標 ≥ 156（TOP_SAFE）；掃描 16px 步進的溢量可讓落點再高最多 16px
            chk(all(e["tt"] >= 152 for e in evs),
                "換列後標題上緣 ≥ 152px（= TOP_SAFE 156；不被固定 .bc-top-blur 144px 蓋住）",
                [e["tt"] for e in evs])
            ups = sc["up"]
            upids = [e["idx"] for e in ups]
            chk(bool(upids) and upids == sorted(upids, reverse=True) and upids[-1] == 0,
                "上捲 openIdx 逐列遞減回 0", upids)
            chk(all(e["c"] == 1 and e["tc"] >= 0 and e["ct"] >= 0 and e["cb"] <= H for e in ups),
                "上捲換列後（標題＋豆照）完整落在視窗內",
                [(e["tc"], e["ct"], e["cb"], H) for e in ups])
            chk(all(e["tt"] >= 152 for e in ups),
                "上捲換列後標題上緣 ≥ 152px（= TOP_SAFE 156）", [e["tt"] for e in ups])
            notes.append(f"@1280 H={H} down={evs}")
            notes.append(f"@1280 up={ups}")

        jt = await ev(JS_JITTER)
        if jt.get("__error__") or jt.get("hit", -1) < 0:
            chk(False, "落點附近抖動不換列", str(jt)[:200])
        else:
            chk(jt["base"] == 1 and all(x == 1 for x in jt["o"]),
                "換列落點 ±8px 抖動不來回換列", jt)
            notes.append(f"@1280 jitter hit={jt['hit']} o={jt['o']}")

        await ev("window.scrollTo(0, 0)")
        await asyncio.sleep(0.3)
        cl = await ev(JS_CLICK_CLOSED)
        if cl.get("__error__") or cl.get("clicked", -1) < 0:
            chk(False, "點未展開標題", str(cl)[:200])
        else:
            chk(cl["url"] == f"/bean/{BEAN_ID}/", "點未展開標題不跳頁", cl["url"])
            chk(cl["open"] == cl["clicked"] and cl["h"] > 0, "點未展開標題 → 該列展開",
                (cl["clicked"], cl["open"], cl["h"]))

        href = cl.get("href") if isinstance(cl, dict) else None
        if href:
            await ev(
                "document.querySelectorAll('[data-bc-bs-item]')["
                + str(cl["open"]) + "].querySelector('[data-bc-bs-title]').click()")
            await asyncio.sleep(2.5)
            now = await ev("location.pathname")
            chk(now == href, "點已展開標題 → 前往該豆頁", (now, href))

        # ================= B. @390 =================
        print("\n===== /bean/<id>/ @ 390px =====")
        await goto(URL_BEAN, 390, 844, True)
        st = await ev(JS_STATE)
        if not st or st.get("__error__") or not st.get("found"):
            chk(False, "找到 .bc-bean-scroll", str(st)[:200])
            return 1
        chk(st["n"] == 4 and st["open_count"] == 1, "4 列＋初始 1 列展開",
            (st["n"], st["open_count"]))
        chk(st["media_w"] == 180, "豆照寬 180", st["media_w"])
        chk(len(set(st["fs"])) == 1 and all(tw <= w for w, tw in zip(st["title_w"], st["text_w"])),
            "標題字級統一且不溢出", list(zip(st["title_w"], st["text_w"])))
        chk(st["fs"][0] >= 20, "手機標題字級 ≥ 20px（FIT_RATIO_MOBILE 0.68，未跟著桌機縮小）", st["fs"])
        chk(st["content_h"][0] == st["inner_h"][0] and all(h == 0 for h in st["content_h"][1:]),
            "展開高度 == inner、其餘 0", (st["content_h"], st["inner_h"][0]))
        chk(_num(st["space_top"]) == 96, "區塊上方留白 96px（≤1023）", st["space_top"])
        chk(_num(st["space_bottom"]) == 160, "區塊與 footer 間留白 160px（≤1023）", st["space_bottom"])
        chk(st["overflow_x"] <= 0, "無水平溢出", st["overflow_x"])
        notes.append(f"@390: fs={st['fs'][0]}px, title_w={st['title_w'][0]}, text_w={st['text_w']}")

        # 手機自 2026-12-18 起也吃捲動換列（使用者：手機版整個區域捲動效果沒作用）
        blur_h = st["blur_h"]                       # 112（≧768 才是 144）
        tsafe = blur_h + 12                         # 124
        chk(blur_h == 112, "手機 .bc-top-blur 高 112", st["blur_h"])
        scm = await ev(JS_SCROLL)
        if scm.get("__error__"):
            chk(False, "手機捲動換列探測", scm["__error__"])
        else:
            Hm = scm["H"]
            mids = scm["seq"]
            chk(scm["one_open_always"], "手機捲動全程只有 1 列展開", scm["seq"])
            chk(mids == sorted(mids) and mids[0] == 0 and mids[-1] == len(st["names"]) - 1,
                "手機下捲 openIdx 單調 0→3", mids)
            mev = scm["ev"]
            chk(len(mev) == len(st["names"]) - 1 and all(e["idx"] == k + 1 for k, e in enumerate(mev)),
                "手機下捲逐列換一次（共 3 次）", [(e["idx"], e["y"]) for e in mev])
            chk(all(e["c"] == 1 for e in mev), "手機換列後仍只有 1 列展開", [e["c"] for e in mev])
            chk(all(e["tc"] >= 0 and e["ct"] >= 0 and e["cb"] <= Hm for e in mev),
                "手機換列後（豆名＋豆照）完整落在視窗內",
                [(e["tc"], e["ct"], e["cb"], Hm) for e in mev])
            chk(all(e["tt"] >= tsafe - 4 for e in mev),
                f"手機換列後豆名上緣 ≥ {tsafe - 4}（topSafe＝模糊帶 112＋12）",
                [e["tt"] for e in mev])
            chk(all(e["tc"] <= Hm * 0.5 for e in mev),
                "手機換完列豆名在視窗上半（< 50%）", [(e["tc"], round(Hm * 0.5)) for e in mev])
            chk(all(abs(e["tc"] - e["tc_trig"]) <= 24 for e in mev),
                "手機換列後豆名停在觸發位置（pin 補償捲動）",
                [(e["tc"], e["tc_trig"]) for e in mev])
            mups = scm["up"]
            mupids = [e["idx"] for e in mups]
            chk(bool(mupids) and mupids == sorted(mupids, reverse=True) and mupids[-1] == 0,
                "手機上捲 openIdx 逐列遞減回 0", mupids)
            chk(all(e["c"] == 1 and e["tc"] >= 0 and e["ct"] >= 0 and e["cb"] <= Hm for e in mups),
                "手機上捲換列後完整落在視窗內",
                [(e["tc"], e["ct"], e["cb"], Hm) for e in mups])
            notes.append(f"@390 H={Hm} down={mev}")
            notes.append(f"@390 up={mups}")

        await ev("window.scrollTo(0, 0)")
        await asyncio.sleep(0.3)
        cl = await ev(JS_CLICK_CLOSED)
        if cl.get("__error__") or cl.get("clicked", -1) < 0:
            chk(False, "手機點未展開標題", str(cl)[:200])
        else:
            chk(cl["url"] == f"/bean/{BEAN_ID}/", "手機點標題不跳頁", cl["url"])
            chk(cl["open"] == cl["clicked"] and cl["h"] > 0, "手機點標題 → 展開",
                (cl["clicked"], cl["open"], cl["h"]))

        # ================= C. 隨機順序 =================
        print("\n===== 隨機順序（3 次載入）=====")
        orders = []
        for _ in range(3):
            await send(msg("Page.navigate", {"url": URL_BEAN}))
            await asyncio.sleep(2.5)
            s = await ev(JS_STATE)
            if isinstance(s, dict) and s.get("names"):
                orders.append(tuple(s["names"]))
        chk(len(orders) == 3 and len(set(orders)) >= 2, "3 次載入順序不全相同", orders)
        notes.append(f"orders={[list(o) for o in orders]}")

        await send(msg("Page.close"))

    print("\n=== notes ===")
    for n in notes:
        print(" ", n)
    print(f"\n=== 結果：PASS {npass} / FAIL {len(fails)}"
          f" → {'全部通過' if not fails else '有失敗'} ===")
    for f in fails:
        print("  FAIL", f)
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
