#!/usr/bin/env python3
"""CDP 驗證：首頁頁尾換成雜訊動態頁尾 `.bc-nf`（2026-12-23）。

背景（2026-12-23，使用者指示「使用 soles-gaufrette.com 內雜訊 noise 背景動態效果，
加入到 index.html 內，換成新的頁尾」）
  · 原站當時連不上（DNS 有解析、origin 連 Cloudflare 也 521/522）⇒ 依使用者當場
    選定的做法：「SVG feTurbulence 動態雜訊疊層（純 SVG/CSS、最省效能）」。
  · 模板 partials/bc_noise_footer.html（index.html 的 bcc_footer）；
    CSS static/css/bc-noise-footer.css、JS static/js/bc-noise-footer.js（?v=20261223a）。
  · `.bc-sf` 三檔保留休眠（about.html 中段仍用）⇒ 首頁不該再出現 `.bc-sf`。

檢查項目
  A（1440×900 首頁，捲到底）
    A1 .bc-nf 1 個、高度 ≈ 一屏、首頁 0 個 .bc-sf、footer 就是 .bc-nf
    A2 2 層雜訊（--fine／--coarse）＋ 2 張 feTurbulence（fractalNoise）
    A3 雜訊層 ::before 有 filter:url(#bc-nf-grain-*)；grain 本身有 flow 動畫
    A4 頁尾在視窗內 → .is-live、animation-play-state = running
    A5 雜訊層覆蓋整個視窗（超尺寸，位移不留邊）
    A6 標語／版權左緣＝左上品牌字墨跡 68px
    A7 社群 2 顆（WhatsApp／Facebook）、DOM 無 .icon-instagram、鈕已放大（≥40）
    A8 0 console error／例外／4xx、無水平溢出
    A9 內容齊全：大字標 BETWEEN COFFEE、品牌敘述、4 個導覽連結
  B（同一頁捲回頁頂）
    B1 頁尾離窗 → 移除 .is-live，animation-play-state = paused
  C（390×844 首頁，捲到底）
    C1 無水平溢出、高度 ≈ 一屏、粗顆粒層 display:none
    C2 細顆粒 running；C3 標語／版權左緣＝16px
    C4 社群 2 顆、無 icon-instagram、鈕 ≥34；C5 0 console error
  D（回歸 /about/）
    D1 .bc-sf 仍在（1 個）、0 個 .bc-nf、沒載入 noise footer css
    D2 0 console error
  E 截圖（~/bc_verify_logs/noise_footer_{1440,390}.png）

依賴：websockets（pyenv python3）；CDP 9222（docs/verify/CDP_SETUP.md）；Django 8081。
用法：python3 docs/verify/cdp_verify_noise_footer.py
"""

import asyncio
import base64
import json
import os
import pathlib
import urllib.request

import websockets

BASE = "http://localhost:8081"
URL_INDEX = f"{BASE}/"
URL_ABOUT = f"{BASE}/about/"
CDP = "http://localhost:9222"
SHOT_DIR = pathlib.Path(os.path.expanduser("~/bc_verify_logs"))

JS_FOOTER = r"""
(function(){
  var f = document.querySelector('.bc-nf');
  if (!f) return {missing: true};
  function cs(el, pseudo){ return getComputedStyle(el, pseudo || null); }
  var grains = f.querySelectorAll('.bc-nf__grain');
  var gl = [];
  for (var i = 0; i < grains.length; i++) {
    var g = grains[i];
    var b = cs(g, '::before');
    var r = g.getBoundingClientRect();
    gl.push({
      cls: g.className.replace('bc-nf__grain ', ''),
      filter: b.filter || b.webkitFilter || '',
      opacity: b.opacity,
      anim: cs(g).animationName,
      play: cs(g).animationPlayState,
      display: cs(g).display,
      rect: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]
    });
  }
  var filters = document.querySelectorAll('.bc-nf__defs filter');
  var fd = [];
  for (var j = 0; j < filters.length; j++) {
    var t = filters[j].querySelector('feTurbulence');
    fd.push({
      id: filters[j].id,
      bf: t ? t.getAttribute('baseFrequency') : null,
      oct: t ? t.getAttribute('numOctaves') : null,
      type: t ? t.getAttribute('type') : null
    });
  }
  var sns = f.querySelectorAll('.bc-nf__sns-link');
  var bt = f.querySelector('.bc-nf__top');
  var br = bt ? bt.getBoundingClientRect() : {width: 0, height: 0};
  var footer = document.querySelector('footer');
  return {
    nNf: document.querySelectorAll('.bc-nf').length,
    nSf: document.querySelectorAll('.bc-sf').length,
    isLast: !!footer && footer.classList.contains('bc-nf'),
    h: Math.round(f.getBoundingClientRect().height),
    vh: window.innerHeight, vw: window.innerWidth,
    scrollW: document.documentElement.scrollWidth,
    rootClass: f.className,
    grains: gl, filters: fd,
    snsCount: sns.length,
    snsLabels: Array.prototype.map.call(sns, function (a) { return a.getAttribute('aria-label'); }),
    igInDom: !!f.querySelector('.icon-instagram'),
    snsW: sns.length ? Math.round(sns[0].getBoundingClientRect().width) : 0,
    btW: Math.round(br.width), btH: Math.round(br.height),
    hasTop: !!bt,
    markText: (f.querySelector('.bc-nf__mark') || {}).textContent || '',
    taglineLen: ((f.querySelector('.bc-nf__tagline') || {}).textContent || '').length,
    navCount: f.querySelectorAll('.bc-nf__nav-item').length
  };
})()
"""

JS_ALIGN = r"""
(function(){
  var f = document.querySelector('.bc-nf');
  if (!f) return {missing: true};
  var lg = document.querySelector('.bc-navbar-brand-fixed');
  function inkLeft(el){
    var cs = getComputedStyle(el);
    var cv = document.createElement('canvas');
    cv.width = 200; cv.height = 120;
    var ctx = cv.getContext('2d');
    ctx.font = cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
    ctx.textBaseline = 'top'; ctx.fillStyle = '#fff';
    ctx.fillText('\uFF5B', 20, 20);
    var d = ctx.getImageData(0, 0, 200, 120).data;
    for (var x = 0; x < 200; x++) for (var y = 0; y < 120; y++) {
      if (d[(y * 200 + x) * 4 + 3] > 40) return x - 20;
    }
    return 0;
  }
  var lgr = lg.getBoundingClientRect();
  var lcs = getComputedStyle(lg);
  var logoInk = lgr.left + (parseFloat(lcs.textIndent) || 0) + inkLeft(lg);
  var tag = f.querySelector('.bc-nf__tagline').getBoundingClientRect();
  var copy = f.querySelector('.bc-nf__copy').getBoundingClientRect();
  return {
    logoInk: +logoInk.toFixed(2),
    tagLeft: +tag.left.toFixed(2),
    copyLeft: +copy.left.toFixed(2),
    brandBottom: +lg.getBoundingClientRect().bottom.toFixed(2),
    tagTop: +tag.top.toFixed(2),
    txtLeftVar: (getComputedStyle(f).getPropertyValue('--bc-nf-txt-left') || '').trim()
  };
})()
"""


def _aligned(r):
    """標語與版權左緣都貼齊 logo 墨跡（容忍 1px 反鋸齒／捨入）。"""
    return (abs(r["tagLeft"] - r["logoInk"]) <= 1.0
            and abs(r["copyLeft"] - r["logoInk"]) <= 1.0)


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

        await send(msg("Page.enable"))
        await send(msg("Runtime.enable"))
        await send(msg("Log.enable"))
        await send(msg("Network.enable"))

        # ---------- A：1440 首頁，捲到底 ----------
        await go(URL_INDEX, 1440, 900, False)
        await ev("window.scrollTo({top: document.documentElement.scrollHeight, behavior: 'instant'})")
        await asyncio.sleep(2.2)
        a = await ev(JS_FOOTER)
        print("A:", json.dumps({k: a[k] for k in ("nNf", "nSf", "isLast", "h", "vh", "scrollW",
                                                  "rootClass", "filters", "snsCount", "snsLabels",
                                                  "snsW", "btW", "btH", "navCount", "taglineLen")},
                               ensure_ascii=False))
        print("   grains:", json.dumps(a["grains"], ensure_ascii=False))

        REPORT.check("A1 .bc-nf 1 個、高 ≈ 一屏、首頁 0 個 .bc-sf、footer 就是 .bc-nf",
                     a["nNf"] == 1 and a["nSf"] == 0 and a["isLast"]
                     and abs(a["h"] - a["vh"]) <= 2,
                     (a["nNf"], a["nSf"], a["isLast"], a["h"], a["vh"]))
        fines = [g for g in a["grains"] if "fine" in g["cls"]]
        coarses = [g for g in a["grains"] if "coarse" in g["cls"]]
        REPORT.check("A2 2 層雜訊（fine／coarse）＋2 張 feTurbulence（fractalNoise）",
                     len(a["grains"]) == 2 and len(fines) == 1 and len(coarses) == 1
                     and len(a["filters"]) == 2
                     and all(x["type"] == "fractalNoise" and x["bf"] and x["oct"]
                             for x in a["filters"]), (a["grains"], a["filters"]))
        REPORT.check("A3 grain 的 ::before 掛 filter:url() ＋ grain 有 flow 動畫",
                     all("bc-nf-grain-" in g["filter"] for g in a["grains"])
                     and fines and coarses
                     and fines[0]["anim"].startswith("bc-nf-flow-fine")
                     and coarses[0]["anim"].startswith("bc-nf-flow-coarse"),
                     [(g["filter"], g["anim"]) for g in a["grains"]])
        REPORT.check("A4 頁尾在視窗內 → .is-live、animation-play-state = running",
                     "is-live" in a["rootClass"]
                     and all(g["play"] == "running" for g in a["grains"]),
                     (a["rootClass"], [g["play"] for g in a["grains"]]))
        REPORT.check("A5 雜訊層覆蓋整個視窗（超尺寸，位移不留邊）",
                     all(g["rect"][0] <= 0 and g["rect"][1] <= 0
                         and g["rect"][2] >= a["vw"] and g["rect"][3] >= a["vh"]
                         for g in a["grains"]),
                     [g["rect"] for g in a["grains"]])

        aa = await ev(JS_ALIGN)
        print("A-align:", json.dumps(aa, ensure_ascii=False))
        REPORT.check("A6 1440：標語／版權左緣＝品牌字墨跡 68px",
                     aa["txtLeftVar"] == "68px" and _aligned(aa), aa)
        REPORT.check("A6b 1440：標語不壓到左上固定品牌字（tagTop ≥ brandBottom）",
                     aa["tagTop"] >= aa["brandBottom"], aa)
        REPORT.check("A7 社群 2 顆（WhatsApp／Facebook）、無 icon-instagram、鈕已放大（≥40）",
                     a["snsCount"] == 2
                     and a["snsLabels"] == ["WhatsApp", "Facebook"]
                     and not a["igInDom"]
                     and a["snsW"] >= 40 and a["btW"] >= 40 and a["btH"] >= 40 and a["hasTop"],
                     (a["snsCount"], a["snsLabels"], a["igInDom"], a["snsW"], a["btW"], a["btH"]))
        REPORT.check("A8 0 console error／例外／4xx、無水平溢出",
                     not errors and not bad and a["scrollW"] <= a["vw"],
                     (errors[:3], bad[:3], a["scrollW"], a["vw"]))
        REPORT.check("A9 內容齊全：大字標 BETWEEN COFFEE、品牌敘述、4 個導覽連結",
                     a["markText"].strip() == "BETWEEN COFFEE" and a["taglineLen"] > 30
                     and a["navCount"] == 4,
                     (a["markText"], a["taglineLen"], a["navCount"]))

        await shot("noise_footer_1440.png")

        # ---------- B：捲回頁頂 → 應 paused ----------
        await ev("window.scrollTo({top: 0, behavior: 'instant'})")
        await asyncio.sleep(1.4)
        b = await ev(JS_FOOTER)
        REPORT.check("B1 捲離頁尾 → 移除 .is-live、animation-play-state = paused",
                     "is-live" not in b["rootClass"]
                     and all(g["play"] == "paused" for g in b["grains"]),
                     (b["rootClass"], [g["play"] for g in b["grains"]]))

        # ---------- C：390 首頁，捲到底 ----------
        errors.clear()
        bad.clear()
        await go(URL_INDEX, 390, 844, True)
        await ev("window.scrollTo({top: document.documentElement.scrollHeight, behavior: 'instant'})")
        await asyncio.sleep(2.2)
        c = await ev(JS_FOOTER)
        ckeys = ("nNf", "nSf", "h", "vh", "scrollW", "rootClass", "snsCount", "snsW", "btW", "btH")
        print("C:", json.dumps({k: c[k] for k in ckeys}, ensure_ascii=False))
        print("   grains:", json.dumps(c["grains"], ensure_ascii=False))
        cf = [g for g in c["grains"] if "fine" in g["cls"]]
        cc = [g for g in c["grains"] if "coarse" in g["cls"]]
        REPORT.check("C1 390：無水平溢出、高 ≈ 一屏、粗顆粒層 display:none",
                     c["scrollW"] == c["vw"] and abs(c["h"] - c["vh"]) <= 2
                     and bool(cc) and cc[0]["display"] == "none",
                     (c["scrollW"], c["vw"], c["h"], c["vh"], cc))
        REPORT.check("C2 390：細顆粒 running（.is-live）",
                     "is-live" in c["rootClass"] and bool(cf) and cf[0]["play"] == "running",
                     (c["rootClass"], cf))
        ca = await ev(JS_ALIGN)
        print("C-align:", json.dumps(ca, ensure_ascii=False))
        REPORT.check("C3 390：標語／版權左緣＝品牌字墨跡 16px",
                     ca["txtLeftVar"] == "16px" and _aligned(ca), ca)
        REPORT.check("C3b 390：標語不壓到左上固定品牌字",
                     ca["tagTop"] >= ca["brandBottom"], ca)
        REPORT.check("C4 390：社群 2 顆、無 icon-instagram、鈕 ≥34",
                     c["snsCount"] == 2 and not c["igInDom"]
                     and c["snsW"] >= 34 and c["btW"] >= 34 and c["btH"] >= 34,
                     (c["snsCount"], c["igInDom"], c["snsW"], c["btW"], c["btH"]))
        REPORT.check("C5 390：0 console error／4xx", not errors and not bad, (errors[:3], bad[:3]))

        await shot("noise_footer_390.png")

        # ---------- D：/about/ 回歸（.bc-sf 仍在） ----------
        errors.clear()
        bad.clear()
        await go(URL_ABOUT, 1440, 900, False, wait=4.0)
        d = await ev("""
            (function(){
              return {
                nSf: document.querySelectorAll('.bc-sf').length,
                nNf: document.querySelectorAll('.bc-nf').length,
                css: !!document.querySelector('link[href*="bc-noise-footer.css"]'),
                sns: document.querySelectorAll('.bc-sf__sns-link').length
              };
            })()
        """)
        print("D:", json.dumps(d, ensure_ascii=False))
        REPORT.check("D1 about：.bc-sf 仍 1 個、0 個 .bc-nf、沒載入 noise footer css",
                     d["nSf"] == 1 and d["nNf"] == 0 and not d["css"], d)
        REPORT.check("D2 about：0 console error／4xx", not errors and not bad, (errors[:3], bad[:3]))

        print(f"\n=== {REPORT.p} passed, {REPORT.f} failed ===")
        try:
            urllib.request.urlopen(f"{CDP}/json/close/{tab['id']}").read()
        except Exception:
            pass
        return 0 if REPORT.f == 0 else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
