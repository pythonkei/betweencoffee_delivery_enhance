#!/usr/bin/env python3
"""CDP 驗證：首頁改為「全頁雜訊層 `.bc-nbg`」＋頁尾還原 `.bc-sf`（2026-12-23 第二版）。

背景（2026-12-23，使用者指示「雜訊 noise 背景動態效果不是只加在頁尾，而是整個頁面
都要調整，雜訊調小顆粒」＋「還原 .bc-sf 頁尾」）
  · 模板 partials/bc_noise_bg.html（index.html 的 bcc_footer）；CSS static/css/bc-noise-bg.css、
    JS static/js/bc-noise-bg.js（?v=20261223e）。
  · 第一版的 `.bc-nf` 頁尾模組已刪除 ⇒ 首頁不該再有 `.bc-nf`。
  · `.bc-sf` 三檔（partial／css／js）恢復載入於首頁。
  · 12-23 第三版「顆粒柔一點、細一點」後使用者回報「幾乎看不見」⇒ 第四版把點拉回可見
    （alpha 3.5／3.0、blur .45／.65、opacity .16／.09、≤767 .19；閃爍維持 2s／3.6s）。

檢查項目
  A（1440×900 首頁，頁頂）
    A1 .bc-nbg 1 個：position fixed、z-index -1（在內容之下、body 背景之上）、
       pointer-events none、rect = 視窗
    A2 首頁：0 個 .bc-nf、1 個 .bc-sf 且 <footer> 就是 .bc-sf（頁尾已還原）
    A3 2 層 grain（fine／soft）＋2 張 feTurbulence（fractalNoise）；顆粒細又柔但不致於看不見
       （fine baseFrequency ≥ 1.5、soft ≥ 1.0；numOctaves = 1 無塊狀；含 feGaussianBlur
       stdDeviation ≥ .4；opacity fine ≥ .14／soft ≥ .08 ⇒ 第四版把「點」拉回可見）
    A4 grain ::before 有 filter:url(#bc-nbg-grain-*)；grain 有 bc-nbg-flow-* 動畫
       且已調慢（fine ≥ 1.5s、soft ≥ 2.5s）
    A5 閒置後 .is-live、animation-play-state = running
    A6 雜訊層 rect 覆蓋整個視窗（超尺寸，位移不留邊）
    A7 0 console error／例外／4xx、無水平溢出
    A8 頁面比一屏高（確實是「整頁」，不是只覆蓋首屏）
  B（同一頁捲到 50%）
    B1 仍是 fixed 覆蓋視窗（rect 不變）、仍 .is-live、running
  C（390×844 首頁）
    C1 無水平溢出；soft 層 display:none；fine running
    C2 rect 覆蓋視窗、z-index -1、pointer-events none
    C3 0 console error／4xx
  D（回歸 /about/）
    D1 .bc-sf 仍 1 個、0 個 .bc-nbg、沒載入 bc-noise-bg.css
    D2 0 console error／4xx
  E 截圖（~/bc_verify_logs/noise_bg_{1440,1440_mid,390}.png）
    ＋ noise_bg_only_1440.png（隱藏頁面內容，只留雜訊層 → 可量顆粒密度）

依賴：websockets（pyenv python3）；CDP 9222（docs/verify/CDP_SETUP.md）；Django 8081。
用法：python3 docs/verify/cdp_verify_noise_bg.py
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
URL_INDEX = f"{BASE}/"
URL_ABOUT = f"{BASE}/about/"
CDP = "http://localhost:9222"
SHOT_DIR = pathlib.Path(os.path.expanduser("~/bc_verify_logs"))

JS_BG = r"""
(function(){
  var b = document.querySelector('.bc-nbg');
  if (!b) return {missing: true};
  function cs(el, pseudo){ return getComputedStyle(el, pseudo || null); }
  var grains = b.querySelectorAll('.bc-nbg__grain');
  var gl = [];
  for (var i = 0; i < grains.length; i++) {
    var g = grains[i];
    var bef = cs(g, '::before');
    var r = g.getBoundingClientRect();
    gl.push({
      cls: g.className.replace('bc-nbg__grain ', ''),
      filter: bef.filter || bef.webkitFilter || '',
      opacity: bef.opacity,
      anim: cs(g).animationName,
      dur: cs(g).animationDuration,
      play: cs(g).animationPlayState,
      display: cs(g).display,
      rect: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]
    });
  }
  var filters = document.querySelectorAll('.bc-nbg__defs filter');
  var fd = [];
  for (var j = 0; j < filters.length; j++) {
    var t = filters[j].querySelector('feTurbulence');
    var cm = filters[j].querySelector('feColorMatrix');
    var bl = filters[j].querySelector('feGaussianBlur');
    fd.push({
      id: filters[j].id,
      bf: t ? t.getAttribute('baseFrequency') : null,
      oct: t ? t.getAttribute('numOctaves') : null,
      type: t ? t.getAttribute('type') : null,
      alpha: cm ? cm.getAttribute('values') : null,
      blur: bl ? bl.getAttribute('stdDeviation') : null
    });
  }
  var rect = b.getBoundingClientRect();
  return {
    nBg: document.querySelectorAll('.bc-nbg').length,
    nNf: document.querySelectorAll('.bc-nf').length,
    nSf: document.querySelectorAll('.bc-sf').length,
    footerIsSf: !!document.querySelector('footer.bc-sf'),
    pos: cs(b).position,
    z: cs(b).zIndex,
    pe: cs(b).pointerEvents,
    rootClass: b.className,
    rect: [Math.round(rect.left), Math.round(rect.top), Math.round(rect.width), Math.round(rect.height)],
    vw: window.innerWidth, vh: window.innerHeight,
    cw: document.documentElement.clientWidth,
    ch: document.documentElement.clientHeight,
    scrollW: document.documentElement.scrollWidth,
    scrollH: document.documentElement.scrollHeight,
    grains: gl, filters: fd,
    bgColor: cs(document.body).backgroundColor
  };
})()
"""

JS_HIDE_CONTENT = r"""
(function(){
  var kids = document.querySelectorAll('body > *');
  for (var i = 0; i < kids.length; i++) {
    if (!kids[i].classList.contains('bc-nbg')) kids[i].style.visibility = 'hidden';
  }
  return true;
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


REPORT = Report()

# 既有環境噪音（與本次改動無關、每頁都有）：static/js/main.js 的 unload 被擋
NOISE_TEXTS = (
    "Permissions policy violation: unload is not allowed in this document",
)


def _noise(entry):
    text = str(entry.get("text", ""))
    return any(t in text for t in NOISE_TEXTS)


async def main():
    req = urllib.request.Request(f"{CDP}/json/new?about:blank", method="PUT")
    tab = json.loads(urllib.request.urlopen(req).read())
    async with websockets.connect(tab["webSocketDebuggerUrl"], max_size=64 * 1024 * 1024) as ws:
        mid = 1
        errors = []
        bad = []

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
                elif meth == "Runtime.consoleAPICalled" and r["params"].get("type") == "error":
                    args = r["params"].get("args", [])
                    errors.append("console.error: " + " ".join(
                        str(a.get("value", a.get("description", ""))) for a in args)[:200])
                elif meth == "Log.entryAdded":
                    en = r["params"].get("entry", {})
                    if en.get("level") == "error" and not _noise(en):
                        txt = "log: " + str(en.get("text"))[:160]
                        errors.append(txt + " " + str(en.get("url", ""))[:120])
                elif meth == "Network.responseReceived":
                    resp = r["params"].get("response", {})
                    if int(resp.get("status", 200)) >= 400:
                        bad.append(str(resp.get("status")) + " " + str(resp.get("url", ""))[-70:])

        async def ev(expr):
            r = await send(msg("Runtime.evaluate", {"expression": expr, "returnByValue": True}))
            return r.get("result", {}).get("value")

        async def go(url, w, h, mobile, wait=3.5):
            await send(msg("Emulation.setDeviceMetricsOverride",
                           {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": mobile}))
            await send(msg("Page.navigate", {"url": url}))
            await asyncio.sleep(wait)

        async def shot(name):
            r = await send(msg("Page.captureScreenshot", {"format": "png"}))
            data = r.get("data")
            if not data:
                return
            SHOT_DIR.mkdir(parents=True, exist_ok=True)
            (SHOT_DIR / name).write_bytes(base64.b64decode(data))
            print(f"  shot -> {SHOT_DIR / name}")

        async def wait_live(timeout=5.0):
            """.is-live 由 requestIdleCallback 加上（headless 偶爾 >4s 才輪到）⇒ 輪詢等它。"""
            t0 = time.time()
            while time.time() - t0 < timeout:
                if await ev("document.querySelector('.bc-nbg')"
                            "?.classList.contains('is-live') === true"):
                    return True
                await asyncio.sleep(0.25)
            return False

        await send(msg("Page.enable"))
        await send(msg("Runtime.enable"))
        await send(msg("Log.enable"))
        await send(msg("Network.enable"))

        # ---------- A：1440 首頁，頁頂 ----------
        await go(URL_INDEX, 1440, 900, False, wait=4.0)
        await wait_live()
        a = await ev(JS_BG)
        print("A:", json.dumps({k: a[k] for k in ("nBg", "nNf", "nSf", "footerIsSf", "pos", "z", "pe",
                                                  "rootClass", "rect", "vw", "vh", "cw", "ch", "scrollH")},
                               ensure_ascii=False))
        print("   filters:", json.dumps(a["filters"], ensure_ascii=False))
        print("   grains:", json.dumps(a["grains"], ensure_ascii=False))

        REPORT.check("A1 .bc-nbg：position fixed、z -1（內容之下）、pointer-events none、rect = 視窗(不含捲軸)",
                     a["nBg"] == 1 and a["pos"] == "fixed" and a["z"] == "-1"
                     and a["pe"] == "none"
                     and a["rect"] == [0, 0, a["cw"], a["ch"]],
                     (a["nBg"], a["pos"], a["z"], a["pe"], a["rect"], a["cw"], a["ch"]))
        REPORT.check("A2 首頁頁尾已還原 .bc-sf（1 個 <footer class=bc-sf>）、0 個 .bc-nf",
                     a["nSf"] == 1 and a["footerIsSf"] and a["nNf"] == 0,
                     (a["nSf"], a["footerIsSf"], a["nNf"]))
        fines = [g for g in a["grains"] if "fine" in g["cls"]]
        softs = [g for g in a["grains"] if "soft" in g["cls"]]
        fby = {x["id"]: x for x in a["filters"]}
        REPORT.check("A3 2 層 grain（fine／soft）＋2 張 feTurbulence；顆粒細又柔（bf ≥1.5／≥1.0、1 oct、有 blur）"
                     "＋點看得見（opacity ≥ .14／.08）",
                     len(a["grains"]) == 2 and len(fines) == 1 and len(softs) == 1
                     and len(a["filters"]) == 2
                     and all(x["type"] == "fractalNoise" for x in a["filters"])
                     and float(fby["bc-nbg-grain-fine"]["bf"]) >= 1.5
                     and float(fby["bc-nbg-grain-soft"]["bf"]) >= 1.0
                     and all(x["oct"] == "1" for x in a["filters"])
                     and all(float(x["blur"] or 0) >= 0.4 for x in a["filters"])
                     and float(fines[0]["opacity"]) >= 0.14
                     and float(softs[0]["opacity"]) >= 0.08,
                     (a["grains"], a["filters"]))
        REPORT.check("A4 grain ::before 掛 filter:url(#bc-nbg-grain-*)＋bc-nbg-flow-* 動畫（已調慢）",
                     all("bc-nbg-grain-" in g["filter"] for g in a["grains"])
                     and fines and softs
                     and fines[0]["anim"].startswith("bc-nbg-flow-fine")
                     and softs[0]["anim"].startswith("bc-nbg-flow-soft")
                     and float(fines[0]["dur"].rstrip("s")) >= 1.5
                     and float(softs[0]["dur"].rstrip("s")) >= 2.5,
                     [(g["filter"], g["anim"], g["dur"]) for g in a["grains"]])
        REPORT.check("A5 閒置後 .is-live、animation-play-state = running",
                     "is-live" in a["rootClass"]
                     and all(g["play"] == "running" for g in a["grains"]),
                     (a["rootClass"], [g["play"] for g in a["grains"]]))
        REPORT.check("A6 雜訊層 rect 覆蓋整個視窗（超尺寸，位移不留邊）",
                     all(g["rect"][0] <= 0 and g["rect"][1] <= 0
                         and g["rect"][2] >= a["cw"] and g["rect"][3] >= a["ch"]
                         for g in a["grains"]),
                     [g["rect"] for g in a["grains"]])
        REPORT.check("A7 0 console error／例外／4xx、無水平溢出",
                     not errors and not bad and a["scrollW"] <= a["vw"],
                     (errors[:3], bad[:3], a["scrollW"], a["vw"]))
        REPORT.check("A8 頁面比一屏高很多（全頁覆蓋，不只首屏）",
                     a["scrollH"] >= a["vh"] * 3, (a["scrollH"], a["vh"]))

        await shot("noise_bg_1440.png")

        # ---------- B：捲到頁面 50% → 仍是 fixed 覆蓋視窗 ----------
        mid_scroll = (
            "window.scrollTo({top: Math.round("
            "(document.documentElement.scrollHeight - window.innerHeight) * .5),"
            " behavior: 'instant'})"
        )
        await ev(mid_scroll)
        await asyncio.sleep(1.2)
        b = await ev(JS_BG)
        REPORT.check("B1 捲到 50%：rect 仍是視窗、仍 .is-live、running",
                     b["rect"] == [0, 0, b["cw"], b["ch"]]
                     and "is-live" in b["rootClass"]
                     and all(g["play"] == "running" for g in b["grains"]),
                     (b["rect"], b["cw"], b["ch"], b["rootClass"], [g["play"] for g in b["grains"]]))
        await shot("noise_bg_1440_mid.png")

        # ---------- C：390 首頁 ----------
        errors.clear()
        bad.clear()
        await go(URL_INDEX, 390, 844, True, wait=4.0)
        await wait_live()
        c = await ev(JS_BG)
        ckeys = ("nBg", "nSf", "nNf", "rect", "vw", "vh", "scrollW", "rootClass", "z", "pe")
        print("C:", json.dumps({k: c[k] for k in ckeys}, ensure_ascii=False))
        print("   grains:", json.dumps(c["grains"], ensure_ascii=False))
        cf = [g for g in c["grains"] if "fine" in g["cls"]]
        cs_ = [g for g in c["grains"] if "soft" in g["cls"]]
        REPORT.check("C1 390：無水平溢出、soft 層 display:none、fine running",
                     c["scrollW"] <= c["vw"] and bool(cs_) and cs_[0]["display"] == "none"
                     and bool(cf) and cf[0]["play"] == "running",
                     (c["scrollW"], c["vw"], cs_, cf))
        REPORT.check("C2 390：rect = 視窗、z -1、pointer-events none",
                     c["rect"] == [0, 0, c["cw"], c["ch"]] and c["z"] == "-1"
                     and c["pe"] == "none",
                     (c["rect"], c["cw"], c["ch"], c["z"], c["pe"]))
        REPORT.check("C3 390：0 console error／4xx", not errors and not bad, (errors[:3], bad[:3]))
        await shot("noise_bg_390.png")

        # ---------- E：只留雜訊層的截圖（量顆粒密度用） ----------
        await go(URL_INDEX, 1440, 900, False, wait=4.0)
        await ev(JS_HIDE_CONTENT)
        await asyncio.sleep(1.0)
        await shot("noise_bg_only_1440.png")

        # ---------- D：/about/ 回歸 ----------
        errors.clear()
        bad.clear()
        await go(URL_ABOUT, 1440, 900, False, wait=4.0)
        d = await ev("""
            (function(){
              return {
                nSf: document.querySelectorAll('.bc-sf').length,
                nBg: document.querySelectorAll('.bc-nbg').length,
                css: !!document.querySelector('link[href*="bc-noise-bg.css"]'),
                js: !!document.querySelector('script[src*="bc-noise-bg.js"]')
              };
            })()
        """)
        print("D:", json.dumps(d, ensure_ascii=False))
        REPORT.check("D1 about：.bc-sf 仍 1 個、0 個 .bc-nbg、沒載入 noise bg css／js",
                     d["nSf"] == 1 and d["nBg"] == 0 and not d["css"] and not d["js"], d)
        REPORT.check("D2 about：0 console error／4xx", not errors and not bad, (errors[:3], bad[:3]))

        print(f"\n=== {REPORT.p} passed, {REPORT.f} failed ===")
        try:
            urllib.request.urlopen(f"{CDP}/json/close/{tab['id']}").read()
        except Exception:
            pass
        return 0 if REPORT.f == 0 else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
