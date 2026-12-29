#!/usr/bin/env python3
"""CDP 驗證：about 頁新增「bc-blob-motion」＝baron.bar 首頁兩組 SVG 動畫移植（2026-12-28）。

使用者指示：「使用 baron.bar 的 .grid items-center justify-items-center 與
lg:col-start-1 lg:row-start-2 內的 2 種 svg 動畫效果，整合到 about.html，位置在 bc-who 下方」。

  · 模板 partials/bc_blob_motion.html（section#bc-blob-motion.bc-bm）
    ① taste（原站 .grid.items-center.justify-items-center 內，viewBox 0 0 368 346）
       6 條隱形運動路徑（bc-bm-motion-1~6）＋ 6 隻 blob 以 SMIL animateMotion(mpath)
       沿路徑游（dur 6s、keyPoints 0;0;1;1、每隻自己的 keyTimes）；3 隻另有
       fill-opacity 動畫；大 blob（.bc-bm__core）CSS 呼吸 keyframes。
    ② pulse（原站 .lg:col-start-1.lg:row-start-2 內，viewBox 0 0 319 276）
       2 道同心圈（.bc-bm__ring--a/--b）CSS 脈動 ＋ 核心 blob 果凍。
  · CSS static/css/bc-blob-motion.css、JS static/js/bc-blob-motion.js（?v=20261228b）。
  · 位置＝who 段（section.ftco-section 含 .bc-who-arrow-wrap）正下方、
    .flexable-vh-20 之前。

檢查項目
  A（1440×900 /about/，頁頂＝本段尚未進視口）
    A1 #bc-blob-motion 1 個；前一節點＝含 .bc-who-arrow-wrap 的 section、
       後一節點＝.flexable-vh-20
    A2 2 個 .bc-bm__item（taste／pulse）；grid 2 欄置中
    A3 2 支 SVG：viewBox 368×346／319×276；overflow visible
       （不能被 bootstrap 的 svg:not(:root){overflow:hidden} 蓋掉）
    A4 6 條運動路徑（fill none／stroke none）＋6 個 mpath 指到 bc-bm-motion-1~6 且解得出來
    A5 6 隻小 blob fill＝品牌金；3 隻 --deep 帶 fill-opacity 動畫
    A6 未進視口：.is-in false、svg.animationsPaused() true
    A7 pulse 圈 stroke＝品牌金／width 2／fill none；核心與 core fill＝品牌金
  B（捲進視口後）
    B1 .is-in true、animationsPaused false
    B2 SMIL 在跑：currentTime 前進 > 0.5s、小 blob CTM 位移 > 5
    B3 CSS 脈動圈 running 且 transform 有變；core 呼吸 transform 有變
  C（離開視口）: .is-in false、paused true
  D（390×844）: 單欄上下排列、無水平溢出、進視口會播
  E（prefers-reduced-motion: reduce）: paused true、圈 display none、CSS 動畫 none
  F 0 console error／例外／4xx（全程）
  G 截圖 ~/bc_verify_logs/blob_motion_{1440,390}.png

依賴：websockets（pyenv python3）；CDP 9222（docs/verify/CDP_SETUP.md）；Django 8081。
用法：python3 docs/verify/cdp_verify_blob_motion.py
"""

import asyncio
import base64
import json
import os
import pathlib
import time
import urllib.request

import websockets

BASE = "http://localhost:8081"
URL_ABOUT = f"{BASE}/about/"
CDP = "http://localhost:9222"
SHOT_DIR = pathlib.Path(os.path.expanduser("~/bc_verify_logs"))
GOLD = "rgb(196, 155, 99)"

JS_STRUCT = r"""
(function(){
  var cs = function(el){ return getComputedStyle(el); };
  var s = document.querySelector('#bc-blob-motion');
  if (!s) return {missing: true};
  var prev = s.previousElementSibling, next = s.nextElementSibling;
  var svgs = s.querySelectorAll('svg');
  var gcs = cs(s.querySelector('.bc-bm__grid'));
  var tracks = s.querySelectorAll('.bc-bm__track');
  var mp = s.querySelectorAll('mpath');
  var blobs = s.querySelectorAll('.bc-bm__blob');
  var rings = s.querySelectorAll('.bc-bm__ring');
  return {
    n: document.querySelectorAll('#bc-blob-motion').length,
    prevCls: prev ? prev.className : '',
    prevWho: !!(prev && prev.querySelector && prev.querySelector('.bc-who-arrow-wrap')),
    nextCls: next ? next.className : '',
    items: s.querySelectorAll('.bc-bm__item').length,
    itemCls: Array.prototype.map.call(s.querySelectorAll('.bc-bm__item'),
      function(e){ return e.className; }),
    cols: gcs.gridTemplateColumns.split(' ').length,
    justify: gcs.justifyItems, align: gcs.alignItems,
    svgCount: svgs.length,
    viewBoxes: Array.prototype.map.call(svgs,
      function(v){ return v.getAttribute('viewBox'); }),
    svgOverflow: Array.prototype.map.call(svgs,
      function(v){ return cs(v).overflow; }),
    trackCount: tracks.length,
    trackFill: tracks[0] ? cs(tracks[0]).fill : null,
    trackStroke: tracks[0] ? cs(tracks[0]).stroke : null,
    mpCount: mp.length,
    mpTargets: Array.prototype.map.call(mp,
      function(m){ return m.getAttribute('href'); }),
    mpResolved: Array.prototype.filter.call(mp, function(m){
      return !!document.getElementById((m.getAttribute('href') || '').slice(1));
    }).length,
    blobCount: blobs.length,
    blobFill: blobs[0] ? cs(blobs[0]).fill : null,
    deepCount: s.querySelectorAll('.bc-bm__blob--deep').length,
    deepAnimates: Array.prototype.filter.call(
      s.querySelectorAll('.bc-bm__blob--deep'), function(b){
        var a = b.querySelector('animate[attributeName="fill-opacity"]');
        return !!a && /1;\.55;\.55;1;1/.test(a.getAttribute('values') || '');
      }).length,
    ringCount: rings.length,
    /* 地雷：CSS 留言忘了收尾會把下面整段規則吞掉（12-28 踩過一次，
       transform-box 沒套到 ⇒ 圈圈改用 viewport 中心縮放）⇒ 直接驗算出來的值 */
    ringTBox: rings[0] ? cs(rings[0]).transformBox : null,
    coreTBox: cs(s.querySelector('.bc-bm__core')).transformBox,
    ringOrigin: rings[0] ? cs(rings[0]).transformOrigin : null,
    coreOrigin: cs(s.querySelector('.bc-bm__core')).transformOrigin,
    ringStroke: rings[0] ? cs(rings[0]).stroke : null,
    ringSW: rings[0] ? cs(rings[0]).strokeWidth : null,
    ringFill: rings[0] ? cs(rings[0]).fill : null,
    pulseCoreFill: cs(s.querySelector('.bc-bm__pulse-core')).fill,
    coreFill: cs(s.querySelector('.bc-bm__core')).fill,
    isIn: s.classList.contains('is-in'),
    paused: svgs[0] ? svgs[0].animationsPaused() : null,
    /* 地雷（本輪修掉）：`animation` 簡寫會重設 animation-play-state
       ⇒ 播放開關那段 CSS 必須放在所有 animation: 宣告之後，
       否則未進視口時 ring 的 playState 仍會是 running */
    animPlay: (rings[0].getAnimations()[0] || {}).playState || null
  };
})()
"""

JS_ANIM = r"""
(function(){
  var s = document.querySelector('#bc-blob-motion');
  var svg = s.querySelector('.bc-bm__svg--taste');
  var blob = s.querySelector('.bc-bm__blob');
  var ring = s.querySelector('.bc-bm__ring--a');
  var core = s.querySelector('.bc-bm__core');
  var ctm = blob.getCTM();
  return {
    isIn: s.classList.contains('is-in'),
    paused: svg.animationsPaused(),
    t: svg.getCurrentTime(),
    bx: ctm ? ctm.e : null, by: ctm ? ctm.f : null,
    ringT: getComputedStyle(ring).transform,
    ringPlay: getComputedStyle(ring).animationPlayState,
    coreT: getComputedStyle(core).transform,
    corePlay: getComputedStyle(core).animationPlayState,
    /* 呼吸 6s 有 0.9~4.2s 的 1.05 平台期 ⇒ 不能只比 transform 快照，
       要直接看 Web Animations 的 currentTime 在不在前進 */
    coreCT: (core.getAnimations()[0] || {}).currentTime || null,
    coreState: (core.getAnimations()[0] || {}).playState || null,
    ringState: (ring.getAnimations()[0] || {}).playState || null,
    ringCT: (ring.getAnimations()[0] || {}).currentTime || null
  };
})()
"""

JS_MOBILE = r"""
(function(){
  var s = document.querySelector('#bc-blob-motion');
  var figs = s.querySelectorAll('.bc-bm__item');
  return {
    tops: Array.prototype.map.call(figs,
      function(f){ return Math.round(f.getBoundingClientRect().top); }),
    scrollW: document.documentElement.scrollWidth,
    innerW: window.innerWidth,
    paused: s.querySelector('svg').animationsPaused()
  };
})()
"""

JS_REDUCED = r"""
(function(){
  var s = document.querySelector('#bc-blob-motion');
  return {
    isIn: s.classList.contains('is-in'),
    paused: s.querySelector('svg').animationsPaused(),
    ringDisplay: getComputedStyle(s.querySelector('.bc-bm__ring--a')).display,
    coreAnim: getComputedStyle(s.querySelector('.bc-bm__core')).animationName,
    pulseAnim: getComputedStyle(s.querySelector('.bc-bm__pulse-core')).animationName
  };
})()
"""


class Report:
    def __init__(self):
        self.p = 0
        self.f = 0

    def check(self, name, cond, detail=""):
        if cond:
            self.p += 1
            print(f"PASS {name}")
        else:
            self.f += 1
            print(f"FAIL {name} :: {str(detail)[:300]}")


R = Report()
NOISE_TEXTS = ("Permissions policy violation: unload is not allowed in this document",)


def _noise(entry):
    return any(t in str(entry.get("text", "")) for t in NOISE_TEXTS)


async def main():
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(f"{CDP}/json/new?about:blank", method="PUT")
    tab = json.loads(urllib.request.urlopen(req).read())
    async with websockets.connect(
        tab["webSocketDebuggerUrl"], max_size=64 * 1024 * 1024
    ) as ws:
        mid = 1
        errors, bad = [], []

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
                meth = r.get("method")
                if meth == "Runtime.exceptionThrown":
                    det = r["params"].get("exceptionDetails", {})
                    errors.append("exception: " + str(det.get("text"))[:160])
                elif (
                    meth == "Runtime.consoleAPICalled"
                    and r["params"].get("type") == "error"
                ):
                    args = r["params"].get("args", [])
                    errors.append(
                        "console.error: "
                        + " ".join(
                            str(a.get("value", a.get("description", ""))) for a in args
                        )[:200]
                    )
                elif meth == "Log.entryAdded":
                    en = r["params"].get("entry", {})
                    if en.get("level") == "error" and not _noise(en):
                        errors.append("log: " + str(en.get("text"))[:160])
                elif meth == "Network.responseReceived":
                    resp = r["params"].get("response", {})
                    if int(resp.get("status", 200)) >= 400:
                        bad.append(
                            str(resp.get("status"))
                            + " "
                            + str(resp.get("url", ""))[-70:]
                        )

        async def ev(expr):
            r = await send(
                msg("Runtime.evaluate", {"expression": expr, "returnByValue": True})
            )
            return r.get("result", {}).get("value")

        async def go(url, w, h, mobile, wait=3.0):
            await send(
                msg(
                    "Emulation.setDeviceMetricsOverride",
                    {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": mobile},
                )
            )
            await send(msg("Page.navigate", {"url": url}))
            await asyncio.sleep(wait)
            # /about/ 很長（40K+ px、含影片）⇒ 固定 sleep 常常還在 loading
            # （實測 3.5s 後 readyState 仍是 loading、模組 JS 尚未執行 ⇒
            #  reduced-motion 那項會誤判成 paused:false）⇒ 一律等到 complete
            t0 = time.time()
            while time.time() - t0 < 25:
                if (await ev("document.readyState")) == "complete":
                    break
                await asyncio.sleep(0.4)
            await asyncio.sleep(0.8)

        async def shot(name):
            r = await send(msg("Page.captureScreenshot", {"format": "png"}))
            data = r.get("data")
            if data:
                (SHOT_DIR / name).write_bytes(base64.b64decode(data))
            return bool(data)

        async def scroll_to_section():
            await ev(
                "document.querySelector('#bc-blob-motion')"
                ".scrollIntoView({block:'center'})"
            )

        await send(msg("Page.enable"))
        await send(msg("Runtime.enable"))
        await send(msg("Log.enable"))
        await send(msg("Network.enable"))

        # ── A：1440×900，頁頂（本段在頁面很下方 ⇒ 尚未進視口） ────────────
        await go(URL_ABOUT, 1440, 900, False, wait=4.0)
        a = await ev(JS_STRUCT)
        R.check("A1 #bc-blob-motion 1 個", bool(a) and a.get("n") == 1, a)
        R.check(
            "A1 前一節點＝含 .bc-who-arrow-wrap 的 section",
            bool(a) and "ftco-section" in (a.get("prevCls") or "") and a.get("prevWho"),
            a and [a.get("prevCls"), a.get("prevWho")],
        )
        R.check(
            "A1 後一節點＝.flexable-vh-20",
            "flexable-vh-20" in (a.get("nextCls") or ""),
            a.get("nextCls"),
        )
        R.check(
            "A2 2 個 .bc-bm__item（taste／pulse）",
            a.get("items") == 2
            and any("taste" in c for c in a.get("itemCls", []))
            and any("pulse" in c for c in a.get("itemCls", [])),
            a.get("itemCls"),
        )
        R.check(
            "A2 grid 2 欄 ＋ 置中（justify/align center）",
            a.get("cols") == 2
            and a.get("justify") == "center"
            and a.get("align") == "center",
            [a.get("cols"), a.get("justify"), a.get("align")],
        )
        R.check(
            "A3 2 支 SVG、viewBox 368×346 與 319×276",
            a.get("svgCount") == 2
            and a.get("viewBoxes") == ["0 0 368 346", "0 0 319 276"],
            a.get("viewBoxes"),
        )
        R.check(
            "A3 SVG overflow visible（沒被 svg:not(:root) 蓋掉）",
            a.get("svgOverflow") == ["visible", "visible"],
            a.get("svgOverflow"),
        )
        R.check(
            "A4 6 條運動路徑、不畫出來（fill/stroke none）",
            a.get("trackCount") == 6
            and a.get("trackFill") == "none"
            and a.get("trackStroke") in ("none", None),
            [a.get("trackCount"), a.get("trackFill"), a.get("trackStroke")],
        )
        R.check(
            "A4 6 個 mpath 指到存在的 bc-bm-motion-N",
            a.get("mpCount") == 6
            and a.get("mpResolved") == 6
            and all(
                (t or "").startswith("#bc-bm-motion-") for t in a.get("mpTargets", [])
            ),
            [a.get("mpCount"), a.get("mpResolved"), a.get("mpTargets")],
        )

        R.check(
            "A5 6 隻小 blob、fill＝品牌金",
            a.get("blobCount") == 6 and a.get("blobFill") == GOLD,
            [a.get("blobCount"), a.get("blobFill")],
        )
        R.check(
            "A5 3 隻 --deep 帶 fill-opacity 動畫",
            a.get("deepCount") == 3 and a.get("deepAnimates") == 3,
            [a.get("deepCount"), a.get("deepAnimates")],
        )
        R.check(
            "A6 未進視口：is-in false、SMIL paused",
            a.get("isIn") is False and a.get("paused") is True,
            [a.get("isIn"), a.get("paused")],
        )
        R.check(
            "A6 未進視口：CSS 動畫也 paused（playState paused）",
            a.get("animPlay") == "paused",
            a.get("animPlay"),
        )
        R.check(
            "A7 pulse 2 圈：stroke 品牌金／width 2／fill none",
            a.get("ringCount") == 2
            and a.get("ringStroke") == GOLD
            and a.get("ringSW") == "2px"
            and a.get("ringFill") == "none",
            [
                a.get("ringCount"),
                a.get("ringStroke"),
                a.get("ringSW"),
                a.get("ringFill"),
            ],
        )
        R.check(
            "A7 transform-box fill-box（圈／core）；core origin 有被 48% 覆蓋（≠ 圈）",
            a.get("ringTBox") == "fill-box"
            and a.get("coreTBox") == "fill-box"
            and a.get("coreOrigin")
            and a.get("coreOrigin") != a.get("ringOrigin"),
            [
                a.get("ringTBox"),
                a.get("coreTBox"),
                a.get("ringOrigin"),
                a.get("coreOrigin"),
            ],
        )
        R.check(
            "A7 pulse 核心／呼吸 core fill＝品牌金",
            a.get("pulseCoreFill") == GOLD and a.get("coreFill") == GOLD,
            [a.get("pulseCoreFill"), a.get("coreFill")],
        )

        # ── B：捲進視口 ⇒ 開始播 ─────────────────────────────────────────
        await scroll_to_section()
        await asyncio.sleep(0.6)
        b1 = await ev(JS_ANIM)
        await asyncio.sleep(1.3)
        b2 = await ev(JS_ANIM)
        R.check(
            "B1 進視口：is-in true、SMIL 開跑",
            b1.get("isIn") is True and b1.get("paused") is False,
            b1,
        )
        R.check(
            "B2 SMIL currentTime 前進 > 0.5s",
            (b2["t"] - b1["t"]) > 0.5,
            [b1.get("t"), b2.get("t")],
        )
        dx = abs((b2["bx"] or 0) - (b1["bx"] or 0))
        dy = abs((b2["by"] or 0) - (b1["by"] or 0))
        R.check(
            "B2 小 blob 沿路徑移動（CTM 位移 > 5）",
            (dx**2 + dy**2) ** 0.5 > 5,
            [b1.get("bx"), b1.get("by"), b2.get("bx"), b2.get("by")],
        )
        R.check(
            "B3 脈動圈 CSS 動畫在跑（running＋transform 有變）",
            b1.get("ringState") == "running" and b1.get("ringT") != b2.get("ringT"),
            [b1.get("ringState"), b1.get("ringT"), b2.get("ringT")],
        )
        R.check(
            "B3 core 呼吸 keyframes 在跑（running＋currentTime 前進）",
            b2.get("coreState") == "running"
            and b1.get("coreCT") is not None
            and b2.get("coreCT") is not None
            and (b2["coreCT"] - b1["coreCT"]) > 1000,
            [b1.get("coreState"), b1.get("coreCT"), b2.get("coreCT")],
        )
        await shot("blob_motion_1440.png")

        # ── C：離開視口 ⇒ 停（等同原站 onViewportLeave） ──────────────────
        await ev("window.scrollTo(0, 0)")
        await asyncio.sleep(0.8)
        c = await ev(JS_ANIM)
        R.check(
            "C 離開視口：is-in false、paused true",
            c.get("isIn") is False and c.get("paused") is True,
            [c.get("isIn"), c.get("paused")],
        )

        # ── D：390×844 ───────────────────────────────────────────────────
        await go(URL_ABOUT, 390, 844, True, wait=3.5)
        await scroll_to_section()
        await asyncio.sleep(0.8)
        d = await ev(JS_MOBILE)
        R.check(
            "D 手機單欄（兩圖上下排列）",
            len(d.get("tops", [])) == 2 and d["tops"][0] != d["tops"][1],
            d,
        )
        R.check("D 手機無水平溢出", d.get("scrollW") == d.get("innerW"), d)
        R.check("D 手機進視口也開始播", d.get("paused") is False, d)
        await shot("blob_motion_390.png")

        # ── E：prefers-reduced-motion: reduce ───────────────────────────
        await send(
            msg(
                "Emulation.setEmulatedMedia",
                {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]},
            )
        )
        await go(URL_ABOUT, 1440, 900, False, wait=3.5)
        await scroll_to_section()
        await asyncio.sleep(0.8)
        e = await ev(JS_REDUCED)
        R.check(
            "E reduced-motion：paused、圈藏、CSS 動畫 none",
            e.get("paused") is True
            and e.get("ringDisplay") == "none"
            and e.get("coreAnim") == "none"
            and e.get("pulseAnim") == "none",
            e,
        )
        await send(msg("Emulation.setEmulatedMedia", {"features": []}))

        # ── F：錯誤 ──────────────────────────────────────────────────────
        R.check("F 0 console error／例外", not errors, errors)
        R.check("F 0 個 4xx／5xx 請求", not bad, bad)

        print(f"\n{R.p} PASS / {R.f} FAIL")
        await send(msg("Page.close"))


asyncio.run(main())
