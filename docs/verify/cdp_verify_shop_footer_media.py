#!/usr/bin/env python3
"""CDP 驗證：`.bc-sf` 頁尾素材換成 footer_lg_*／footer_sm_*，且 3 格改為影片容器（2026-12-22）。

背景（2026-12-22，使用者指示「修改 .bc-sf 內捲動背景圖片，並將部分圖片改為影片容器」）
  大（滿版背景 .bc-sf__bg，DOM 1→2→3 對應 p=0→1）
    ① footer_lg_01.jpg　② footer_lg_02.webm（video）　③ footer_lg_03.jpg
  小（中央方框 .bc-sf__photos，DOM ③→②→① ⇒ p=0 顯示 ①）
    ① footer_sm_01.webm（video）　② footer_sm_02.jpg　③ footer_lg_03.webm（video）
  <video> 依站內慣例：muted／loop／playsinline／preload="none"、無 poster／autoplay；
  播不播由 static/js/bc-shop-footer.js 決定（footer 進到視窗才 play、捲離 pause、
  prefers-reduced-motion 不播、分頁隱藏 pause）。
  模板 partials/bc_shop_footer.html（首頁頁尾＋/about/ 中段同一支）；
  CSS static/css/bc-shop-footer.css、JS static/js/bc-shop-footer.js 版號 ?v=20261222c。

檢查項目
  A（1440×900 首頁，捲到底）
    A1 .bc-sf__bg-frame 3 格＝[img, video, img]，來源 lg_01.jpg／lg_02.webm／lg_03.jpg
    A2 .bc-sf__photos-frame 3 格＝[video, img, video]，來源 lg_03.webm／sm_02.jpg／sm_01.webm
    A3 3 支 video 屬性：muted／loop／playsinline／preload=none、無 autoplay、無 controls
    A4 3 張 img 都載入（naturalWidth > 0）、footer 內 0 個 who_0*.jpg
    A5 捲到底：3 支 video 都在播（paused=false、readyState≥2、currentTime>0）
    A6 0 console error／例外／404
    A7 標語＋版權左緣＝左上品牌字墨跡（--bc-sf-txt-left 68px；2026-12-22 第三輪）
    A8 右下 3 顆社群鈕＋回頂端鈕已放大（社群邊長 ≥40、回頂端高 ≥40）
    A9 第三輪後續：Instagram 鈕已隱藏（社群剩 2 顆、DOM 無 .icon-instagram）
  B（同一頁捲回頁頂）
    B1 3 支 video 全部暫停（IntersectionObserver → playVideos(false)）
  C（390×844 首頁，捲到底）
    C1 無水平溢出、footer 高 ≈ 3 × 視窗高
    C2 3 支 video 在播
    C3 標語＋版權左緣＝品牌字墨跡（--bc-sf-txt-left 16px）
    C4 右下鈕已放大（社群邊長 ≥34、回頂端高 ≥34）
    C5 Instagram 鈕已隱藏（社群剩 2 顆、DOM 無 .icon-instagram）
  D（回歸 /about/）
    D1 .bc-sf 1 個、3 支 video、footer 內 0 個 who_0*.jpg
    D2 捲到 .bc-sf 進視窗後 video 在播（同一支 JS 行為）
    D3 0 console error
  E 截圖（~/bc_verify_logs/shop_footer_media_{1440,390}.png）

依賴：websockets（pyenv python3）；CDP 9222（docs/verify/CDP_SETUP.md）；Django 8081。
用法：python3 docs/verify/cdp_verify_shop_footer_media.py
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

JS_MEDIA = r"""
(function(){
  function tag(el){ return el ? el.tagName.toUpperCase() : null; }
  function srcOf(el){
    if (!el) return null;
    if (el.tagName === 'IMG') return el.getAttribute('src');
    var s = el.querySelector('source');
    return s ? s.getAttribute('src') : el.getAttribute('src');
  }
  function collect(sel){
    var frames = document.querySelectorAll(sel);
    var out = [];
    for (var i = 0; i < frames.length; i++) {
      var el = frames[i].firstElementChild;
      out.push(tag(el) + ':' + (srcOf(el) || '').split('/').pop());
    }
    return out;
  }
  var f = document.querySelector('.bc-sf');
  if (!f) return {missing: true};
  var vids = f.querySelectorAll('video');
  var imgs = f.querySelectorAll('img');
  var vv = [], ii = [], who = 0;
  for (var i = 0; i < vids.length; i++) {
    var v = vids[i];
    vv.push({
      src: (srcOf(v) || '').split('/').pop(),
      paused: v.paused, rs: v.readyState, t: +v.currentTime.toFixed(2),
      muted: v.muted, loop: v.loop, playsInline: v.playsInline,
      preload: v.getAttribute('preload'), autoplay: v.hasAttribute('autoplay'),
      controls: v.hasAttribute('controls'), poster: v.hasAttribute('poster'),
      w: v.videoWidth, h: v.videoHeight
    });
  }
  for (var j = 0; j < imgs.length; j++) {
    var im = imgs[j];
    var s = (im.getAttribute('src') || '');
    if (/who_0\d\.jpg/.test(s)) who += 1;
    ii.push({src: s.split('/').pop(), nw: im.naturalWidth, complete: im.complete});
  }
  var fs = f.querySelector('.bc-sf__stage');
  var pv = (getComputedStyle(f).getPropertyValue('--bc-sf-p') || '').trim();
  return {
    nFoot: document.querySelectorAll('footer.bc-sf').length,
    bg: collect('.bc-sf__bg-frame'),
    photos: collect('.bc-sf__photos-frame'),
    vids: vv, imgs: ii, who: who,
    p: pv ? parseFloat(pv) : null,
    footH: Math.round(f.getBoundingClientRect().height),
    stagePos: fs ? getComputedStyle(fs).position : null,
    vh: window.innerHeight, vw: window.innerWidth,
    scrollW: document.documentElement.scrollWidth
  };
})()
"""

# 2026-12-22 第三輪：標語／版權左緣＝左上品牌字墨跡（--bc-sf-txt-left），右下按鈕放大。
# logo 墨跡用 canvas 掃「｛」像素（與實際 paint 同一字形堆疊），不靠 metric。
JS_ALIGN = r"""
(function(){
  var f = document.querySelector('.bc-sf');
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
  var tag = document.querySelector('.bc-sf__tagline-text').getBoundingClientRect();
  var copy = document.querySelector('.bc-sf__copyright').getBoundingClientRect();
  var snsEls = document.querySelectorAll('.bc-sf__sns-link');
  var sns = snsEls[0].getBoundingClientRect();
  var bt = document.querySelector('.bc-sf__backtop').getBoundingClientRect();
  return {
    snsCount: snsEls.length,
    igInDom: !!f.querySelector('.icon-instagram'),
    logoInk: +logoInk.toFixed(2),
    tagLeft: +tag.left.toFixed(2),
    copyLeft: +copy.left.toFixed(2),
    txtLeftVar: (getComputedStyle(f).getPropertyValue('--bc-sf-txt-left') || '').trim(),
    snsW: Math.round(sns.width), snsH: Math.round(sns.height),
    btW: Math.round(bt.width), btH: Math.round(bt.height),
    vw: window.innerWidth, scrollW: document.documentElement.scrollWidth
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

        # ---------- A：1440 首頁 ----------
        await go(URL_INDEX, 1440, 900, False)
        await ev("window.scrollTo({top: document.documentElement.scrollHeight, behavior: 'instant'})")
        await asyncio.sleep(5.0)
        a = await ev(JS_MEDIA)
        print("A:", json.dumps({k: a[k] for k in ("bg", "photos", "p", "footH", "who")}, ensure_ascii=False))
        print("   vids:", json.dumps(a["vids"], ensure_ascii=False))
        print("   imgs:", json.dumps(a["imgs"], ensure_ascii=False))

        REPORT.check("A1 bg 3 格＝img/video/img 用 lg 素材",
                     a["bg"] == ["IMG:footer_lg_01.jpg", "VIDEO:footer_lg_02.webm", "IMG:footer_lg_03.jpg"], a["bg"])
        REPORT.check("A2 photos 3 格＝video/img/video 用 lg_03/sm_02/sm_01",
                     a["photos"] == ["VIDEO:footer_lg_03.webm", "IMG:footer_sm_02.jpg", "VIDEO:footer_sm_01.webm"],
                     a["photos"])
        vids = a["vids"]
        REPORT.check("A3a 共 3 支 video", len(vids) == 3, len(vids))
        REPORT.check("A3b 屬性符合慣例",
                     all(v["muted"] and v["loop"] and v["playsInline"] and v["preload"] == "none"
                         and not v["autoplay"] and not v["controls"] and not v["poster"] for v in vids), vids)
        REPORT.check("A4 3 張 img 載入、0 個 who_0*.jpg",
                     a["who"] == 0 and len(a["imgs"]) == 3 and all(i["nw"] > 0 for i in a["imgs"]), a["imgs"])
        REPORT.check("A5 捲到底 3 支 video 在播",
                     all((not v["paused"]) and v["rs"] >= 2 and v["t"] > 0 and v["w"] > 0 for v in vids), vids)
        REPORT.check("A6 0 console error／例外／4xx", not errors and not bad, (errors[:3], bad[:3]))
        aa = await ev(JS_ALIGN)
        print("A-align:", json.dumps(aa, ensure_ascii=False))
        REPORT.check("A7 1440：標語／版權左緣＝logo 墨跡 68px",
                     aa["txtLeftVar"] == "68px" and _aligned(aa), aa)
        REPORT.check("A8 1440：右下鈕放大（社群 ≥40、回頂端 ≥40 高）",
                     aa["snsW"] >= 40 and aa["btW"] >= 40 and aa["btH"] >= 40, aa)
        REPORT.check("A9 1440：Instagram 鈕已隱藏（社群剩 2 顆、DOM 無 icon-instagram）",
                     aa["snsCount"] == 2 and not aa["igInDom"], aa)

        # ---------- B：捲回頁頂 → 應暫停 ----------
        await ev("window.scrollTo({top: 0, behavior: 'instant'})")
        await asyncio.sleep(1.6)
        b = await ev(JS_MEDIA)
        REPORT.check("B1 捲離頁尾 → 3 支 video 全暫停",
                     len(b["vids"]) == 3 and all(v["paused"] for v in b["vids"]),
                     [v["paused"] for v in b["vids"]])

        # ---------- 截圖：p ≈ 0.5 ----------
        await ev("""
            (function(){
              var f = document.querySelector('.bc-sf');
              var r = f.getBoundingClientRect();
              var y = window.scrollY + r.top + (r.height - window.innerHeight) * 0.5;
              window.scrollTo({top: y, behavior: 'instant'});
            })()
        """)
        await asyncio.sleep(2.0)
        await shot("shop_footer_media_1440.png")

        # ---------- C：390 首頁 ----------
        errors.clear()
        bad.clear()
        await go(URL_INDEX, 390, 844, True)
        await ev("window.scrollTo({top: document.documentElement.scrollHeight, behavior: 'instant'})")
        await asyncio.sleep(5.0)
        c = await ev(JS_MEDIA)
        REPORT.check("C1 無水平溢出、footer 高 ≈ 3×vh",
                     c["scrollW"] <= c["vw"] + 1 and abs(c["footH"] - 3 * c["vh"]) <= 2,
                     (c["scrollW"], c["vw"], c["footH"], c["vh"]))
        REPORT.check("C2 3 支 video 在播",
                     len(c["vids"]) == 3 and all((not v["paused"]) and v["rs"] >= 2 for v in c["vids"]),
                     c["vids"])
        cc = await ev(JS_ALIGN)
        print("C-align:", json.dumps(cc, ensure_ascii=False))
        REPORT.check("C3 390：標語／版權左緣＝logo 墨跡 16px",
                     cc["txtLeftVar"] == "16px" and _aligned(cc), cc)
        REPORT.check("C4 390：右下鈕放大（社群 ≥34、回頂端 ≥34 高）",
                     cc["snsW"] >= 34 and cc["btW"] >= 34 and cc["btH"] >= 34, cc)
        REPORT.check("C5 390：Instagram 鈕已隱藏（社群剩 2 顆、DOM 無 icon-instagram）",
                     cc["snsCount"] == 2 and not cc["igInDom"], cc)
        await shot("shop_footer_media_390.png")

        # ---------- D：/about/ 回歸 ----------
        errors.clear()
        bad.clear()
        await go(URL_ABOUT, 1440, 900, False, wait=4.0)
        await ev("document.querySelector('.bc-sf').scrollIntoView({block: 'center', behavior: 'instant'})")
        await asyncio.sleep(4.0)
        d = await ev(JS_MEDIA)
        REPORT.check("D1 about：.bc-sf 1 個、3 支 video、0 個 who_0*.jpg",
                     d["nFoot"] == 1 and len(d["vids"]) == 3 and d["who"] == 0,
                     (d.get("nFoot"), len(d.get("vids", [])), d.get("who")))
        REPORT.check("D2 about：捲到 .bc-sf 後 video 在播",
                     all((not v["paused"]) and v["rs"] >= 2 for v in d["vids"]), d["vids"])
        REPORT.check("D3 about：0 console error／4xx", not errors and not bad, (errors[:3], bad[:3]))

        print(f"\n=== {REPORT.p} passed, {REPORT.f} failed ===")
        try:
            urllib.request.urlopen(f"{CDP}/json/close/{tab['id']}").read()
        except Exception:
            pass
        return 0 if REPORT.f == 0 else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
