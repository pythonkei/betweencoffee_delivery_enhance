#!/usr/bin/env python3
"""CDP 驗證：首頁大標 .bc-lineup-title（beevrac section-title 移植，2026-12-26）

前置：headful Chrome@9222（見 docs/verify/CDP_SETUP.md）＋ Django dev @8081。
用法：python3 docs/verify/cdp_verify_lineup_title.py
檢查：ready 屬性、份數／實心數、字級／gap／stroke、全出血、無橫向溢出、
      hold 區間中央實心字對正視口中線、scrub 三段位移、與 .bc-lineup-band 距離。
"""
import asyncio, json, urllib.request
import websockets

JS = r"""
(function(){
  var out = {ok:true, errs:[]};
  var root = document.querySelector('[data-bc-lineup-title]');
  if (!root) { out.ok = false; out.errs.push('no [data-bc-lineup-title]'); return {out: out}; }
  var over = root.querySelector('.bc-lineup-title__over');
  var title = root.querySelector('[data-bc-lineup-title-text]');
  var rows = title.querySelectorAll('.line');
  var row = rows[0];
  if (!row) { out.ok = false; out.errs.push('no .line (setupTitle 未執行)'); return {out: out}; }
  var cs = getComputedStyle(title), cos = getComputedStyle(over), rs = getComputedStyle(row);
  var rr = root.getBoundingClientRect();
  out.ready = root.getAttribute('data-lineup-title-ready');
  out.rows = rows.length;
  out.copies = row.querySelectorAll(':scope > span').length;
  out.mains = row.querySelectorAll('.is-main').length;
  out.titleSize = parseFloat(cs.fontSize);
  out.overSize = parseFloat(cos.fontSize);
  out.gap = parseFloat(rs.columnGap);
  out.stroke = parseFloat(rs.webkitTextStrokeWidth);
  out.titleRotate = cs.rotate;
  out.overRotate = cos.rotate;
  out.overColor = cos.color;
  out.titleColor = cs.color;
  out.rowColor = rs.color;
  out.mainColor = getComputedStyle(row.querySelector('.is-main')).color;
  out.sr = (title.querySelector('.bc-lineup-title__sr') || {}).textContent || '';
  out.rootW = Math.round(rr.width);
  out.rootX = Math.round(rr.x);
  out.docW = document.documentElement.scrollWidth;
  out.clientW = document.documentElement.clientWidth;
  out.gapToBand = Math.round(document.querySelector('.bc-lineup-band').getBoundingClientRect().top - rr.bottom);
  out.cubao = document.fonts.check('110px Cubao');
  out.primed = document.fonts.check('50px Primed');
  return {out: out};
})()
"""

SAMPLE = r"""
(async function(){
  var root = document.querySelector('[data-bc-lineup-title]');
  var title = root.querySelector('[data-bc-lineup-title-text]');
  var row = title.querySelector('.line');
  var raf = function(){ return new Promise(function(r){ requestAnimationFrame(function(){ requestAnimationFrame(r); }); }); };
  var rr = root.getBoundingClientRect();
  var docTop = rr.top + window.scrollY, h = rr.height, vh = innerHeight;
  /* 2026-12-28：進場段改 bottom 0.95vh → 0.45vh（＝0.5vh 捲動距離） */
  var from = vh * 0.95, to = from - vh * 0.5, span = from - to;
  var cw = document.documentElement.clientWidth;
  var mains = Array.prototype.slice.call(row.querySelectorAll('.is-main'));
  var mainDelta = function(){
    var cx = mains.map(function(e){ var b = e.getBoundingClientRect(); return b.x + b.width / 2; })
      .sort(function(a, b){ return Math.abs(a - cw / 2) - Math.abs(b - cw / 2); })[0];
    return Math.round(cx - cw / 2);
  };
  var ps = [0, 0.2, 0.5, 0.8, 1];
  var xs = [];
  var deltas = [];
  for (var i = 0; i < ps.length; i++) {
    window.scrollTo(0, Math.round(docTop + h - from + ps[i] * span));
    await raf(); await raf();
    var m = /translate3d\(([-\d.]+)px/.exec(row.style.transform || '');
    xs.push(m ? Math.round(parseFloat(m[1])) : 0);
    deltas.push(mainDelta());
  }
  return {xs: xs, deltas: deltas};
})()
"""


async def main():
    req = urllib.request.Request("http://localhost:9222/json/new?about:blank", method="PUT")
    tab = json.loads(urllib.request.urlopen(req).read())
    fails = []
    total = 0
    async with websockets.connect(tab["webSocketDebuggerUrl"]) as ws:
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

        def check(name, cond, got):
            nonlocal total
            total += 1
            if not cond:
                fails.append(f"{name} -> {got!r}")
            print(f"{'PASS' if cond else 'FAIL'} {name} ({got!r})")

        async def wait_title_ready(timeout=30):
            """等頁面載完＋setupTitle 標記 data-lineup-title-ready=1（字型量測非同步）"""
            probe = ("document.readyState === 'complete' && "
                     "(document.querySelector('[data-bc-lineup-title]') || {getAttribute:function(){return null}})"
                     ".getAttribute('data-lineup-title-ready') === '1'")
            for _ in range(int(timeout * 2)):
                r = await send(msg("Runtime.evaluate",
                                   {"expression": probe, "returnByValue": True}))
                if r.get("result", {}).get("value") is True:
                    await asyncio.sleep(1.2)
                    return True
                await asyncio.sleep(0.5)
            return False


        for w, h, mobile, exp_copies, exp_title, exp_over, exp_gap, exp_stroke in [
            (1440, 900, False, 13, 110, 50, 27, 2),
            (390, 844, True, 13, 50, 35, 13, 1),
        ]:
            await send(msg("Emulation.setDeviceMetricsOverride",
                           {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": mobile}))
            await send(msg("Page.navigate", {"url": "http://localhost:8081/"}))
            ok = await wait_title_ready()
            print(f"=== {w}px ===")
            check("title ready attr", ok, ok)
            r = await send(msg("Runtime.evaluate", {"expression": JS, "returnByValue": True}))
            if r.get("exceptionDetails"):
                print("JS EXCEPTION:", json.dumps(r["exceptionDetails"])[:400])
            o = ((r.get("result", {}).get("value") or {}).get("out") or {})
            check("ready=1", o.get("ready") == "1", o.get("ready"))
            check("rows=1", o.get("rows") == 1, o.get("rows"))
            check(f"copies={exp_copies}", o.get("copies") == exp_copies, o.get("copies"))
            check("mains = (copies+2)/3", o.get("mains") == (exp_copies + 2) // 3, o.get("mains"))
            check(f"title font {exp_title}px", abs(o.get("titleSize", 0) - exp_title) < 0.5, o.get("titleSize"))
            check(f"over font {exp_over}px", abs(o.get("overSize", 0) - exp_over) < 0.5, o.get("overSize"))
            check(f"gap {exp_gap}px", abs(o.get("gap", 0) - exp_gap) < 0.5, o.get("gap"))
            check(f"stroke {exp_stroke}px", abs(o.get("stroke", 0) - exp_stroke) < 0.5, o.get("stroke"))
            check("title rotate -1deg", o.get("titleRotate") == "-1deg", o.get("titleRotate"))
            check("over rotate -6deg", o.get("overRotate") == "-6deg", o.get("overRotate"))
            check("over gold", o.get("overColor") == "rgb(196, 155, 99)", o.get("overColor"))
            check("row transparent fill", o.get("rowColor") == "rgba(0, 0, 0, 0)", o.get("rowColor"))
            check("main white", o.get("mainColor") == "rgb(255, 255, 255)", o.get("mainColor"))
            check("sr text LINE UP", o.get("sr") == "LINE UP", o.get("sr"))
            cw = o.get("clientW")
            check("full bleed", o.get("rootW") == cw and o.get("rootX") == 0,
                  [o.get("rootW"), o.get("rootX"), cw])
            check("no h-overflow", o.get("docW") == cw, [o.get("docW"), cw])
            check("gap to band ~40", 30 <= o.get("gapToBand", 0) <= 44, o.get("gapToBand"))
            check("font Cubao", o.get("cubao") is True, o.get("cubao"))
            check("font Primed", o.get("primed") is True, o.get("primed"))
            r2 = await send(msg("Runtime.evaluate",
                                {"expression": SAMPLE, "awaitPromise": True, "returnByValue": True}))
            s = r2.get("result", {}).get("value") or {}
            xs = s.get("xs", [])
            ds = s.get("deltas", [])
            shift = abs(xs[0]) if xs else 0
            check("hold center main == viewport middle", ds[2:3] == [0], ds[2:3])
            check("rest p=0 center main <2px", bool(ds) and abs(ds[0]) <= 2, ds[:1])
            check("rest p=1 center main <2px", len(ds) > 4 and abs(ds[4]) <= 2, ds[4:])
            check("shift ~ 1vw (0.6~1.4w)", 0.6 * w <= shift <= 1.4 * w, shift)
            check("scrub p=0 -> -shift", xs[:1] == [-shift], xs[:1])
            check("scrub hold (p=0.5) -> 0", xs[2:3] == [0], xs[2:3])
            check("scrub p=1 -> +shift", xs[4:] == [shift], xs[4:])
            check("entry monotonic", len(xs) == 5 and xs[0] < xs[1] < xs[2], xs[:3])
            check("exit monotonic", len(xs) == 5 and xs[2] < xs[3] < xs[4], xs[2:])

        await send(msg("Page.close"))

    print(f"\n{total - len(fails)}/{total} PASS")
    if fails:
        print("FAILS:")
        for f in fails:
            print(" -", f)


asyncio.run(main())
