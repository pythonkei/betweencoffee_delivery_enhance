#!/usr/bin/env python3
"""CDP 驗證：/coffee_menu/ `.bc-coffee-title` 精簡版（2026-12-18）。

使用者指示：「修改 localhost:8081/coffee_menu/ .bc-coffee-title, 整體縮小尺寸,
新位置放在 Logo 下方（左側), 保留現有的動畫效果, 下方的咖啡產品列表移上。」

實作＝bc-coffee-title.css [N]（banner 加頁面專屬 class .bc-banner-compact，
只有 coffee_menu.html 的 <section> 有 ⇒ /bean_menu/ 不受影響）。

驗證項目
  A. /coffee_menu/ 逐斷點（1440/1024/900/768/767/390/320）：
     banner 高 212/202/190、字級 clamp(68px,11vw,154px)、字框頂 184/180/158、
     小標隱藏（[N-3] display:none）、大字墨跡左緣＝Logo 墨跡左（68 / 16）、
     字框頂 > 模糊帶淡出線（.bc-top-blur × 0.75）且 > Logo 底、第一排商品上移
     （grid top 326/288/264）、無水平溢出、數量小字在大字右側且不出視窗、
     數量小字字級 = clamp(22, fs × .30, 48) 且墨跡頂 ≈ 大字墨跡頂（4× 超取樣墨跡量）、
     捲動托住＋逐字出場仍在（2026-12-18 精簡版出場節奏 0.10／2.5，見 js 的
     EXIT_START_COMPACT／EXIT_SPAN_COMPACT；0.5h 只走 ~1.2%、0.75h ~9%、2.6h 到位）、
     杯線節點已移除（include 不傳 ct_line）。
  B. /bean_menu/ 回歸（1440）：banner 仍 620、字級仍 448、大字仍置中、商品仍從 734 起。
依賴：websockets；CDP 9222 見 docs/verify/CDP_SETUP.md；Django 8081。
"""
import asyncio
import json
import urllib.request

import websockets

URL_COFFEE = "http://localhost:8081/coffee_menu/"
URL_BEAN = "http://localhost:8081/bean_menu/"

JS_LAYOUT = r"""
(function () {
  function box(el) {
    if (!el) return null;
    var r = el.getBoundingClientRect();
    return { l: r.left, t: r.top, w: r.width, h: r.height, r: r.right, b: r.bottom };
  }
  function q(s) { return document.querySelector(s); }
  /* 墨跡量測（canvas 光柵化，與 static/js/bc-coffee-title.js 的 inkLeft 同一招） */
  function fontOf(el) {
    var cs = getComputedStyle(el);
    var fs = parseFloat(cs.fontSize);
    return { fs: fs, lh: parseFloat(cs.lineHeight) || fs,
             font: cs.fontStyle + ' ' + cs.fontWeight + ' ' + fs + 'px ' + cs.fontFamily,
             /* 4× 超取樣字串：canvas 光柵是整數像素 ⇒ 小字級墨跡量測誤差可達 ±1px */
             font4: cs.fontStyle + ' ' + cs.fontWeight + ' ' + (fs * 4) + 'px ' + cs.fontFamily };
  }
  function inkLeft(text, font, fs) {
    var pad = Math.ceil(fs * 0.5), c = document.createElement('canvas');
    c.width = pad + Math.ceil(fs * 1.2); c.height = Math.ceil(fs * 1.6);
    var ctx = c.getContext('2d');
    ctx.font = font; ctx.textBaseline = 'alphabetic'; ctx.fillStyle = '#fff';
    ctx.fillText(text, pad, fs * 1.1);
    var d = ctx.getImageData(0, 0, c.width, c.height).data;
    for (var x = 0; x < c.width; x++) for (var y = 0; y < c.height; y++)
      if (d[(y * c.width + x) * 4 + 3] > 8) return x - pad;
    return null;
  }
  function inkTopRel(text, font, fs) {
    var pad = Math.ceil(fs * 0.5), baseY = Math.ceil(fs * 1.8);
    var c = document.createElement('canvas');
    c.width = pad + Math.ceil(fs * 2); c.height = Math.ceil(fs * 2.4);
    var ctx = c.getContext('2d');
    ctx.font = font; ctx.textBaseline = 'alphabetic'; ctx.fillStyle = '#fff';
    ctx.fillText(text, pad, baseY);
    var d = ctx.getImageData(0, 0, c.width, c.height).data;
    for (var y = 0; y < c.height; y++) for (var x = 0; x < c.width; x++)
      if (d[(y * c.width + x) * 4 + 3] > 8) return y - baseY;
    return null;
  }
  /* 元素內文字的「墨跡頂」頁面 y：框頂 ＋ 基線在框內的位置 ＋ 墨跡相對基線
     （墨跡用 4× 字級光柵化再 ÷4 ⇒ 量化誤差 ≤ 0.25px；1× 時大字/小字各 ±1px，
      兩個誤差相減會讓「count ≈ word」的差值晃動 1~3px） */
  function inkTop(el, text) {
    if (!el) return null;
    var f = fontOf(el), b = box(el);
    var mctx = document.createElement('canvas').getContext('2d');
    mctx.font = f.font;
    var m = mctx.measureText('C');
    var baseInBox = (f.lh - (m.fontBoundingBoxAscent + m.fontBoundingBoxDescent)) / 2 +
                    m.fontBoundingBoxAscent;
    var rel = inkTopRel(text, f.font4, f.fs * 4);
    return rel == null ? null : b.t + baseInBox + rel / 4;
  }
  var word = q('.bc-coffee-title__word'), feat = q('.bc-coffee-title__featured');
  var logo = q('.bc-navbar-brand-fixed'), banner = q('.subpage-banner-h500');
  var grid = q('.bean-mix-grid'), blur = q('.bc-top-blur');
  var pin = q('.bc-coffee-title__pin'), count = q('.bc-coffee-title__count');
  if (!word || !feat || !banner) return { found: false };
  var firstChar = word.textContent.replace(/\s+/g, '').charAt(0) || 'C';
  return {
    found: true,
    vw: window.innerWidth,
    client_w: document.documentElement.clientWidth,
    compact: banner.classList.contains('bc-banner-compact'),
    banner: box(banner),
    banner_h: Math.round(banner.getBoundingClientRect().height),
    word: box(word),
    word_fs: parseFloat(getComputedStyle(word).fontSize),
    word_ink_left: (function () {
      var f = fontOf(word), v = inkLeft(firstChar, f.font, f.fs);
      return v == null ? null : box(word).l + v;
    })(),
    word_ink_top: inkTop(word, firstChar),
    count_ink_top: count ? inkTop(count, '(') : null,
    count_fs: count ? parseFloat(getComputedStyle(count).fontSize) : null,
    feat_display: getComputedStyle(feat).display,
    feat: box(feat),
    logo: box(logo),
    logo_indent: parseFloat(getComputedStyle(logo).textIndent) || 0,
    logo_fs: parseFloat(getComputedStyle(logo).fontSize),
    count: box(count),
    grid_top: grid ? Math.round(grid.getBoundingClientRect().top) : -1,
    blur_h: blur ? Math.round(blur.getBoundingClientRect().height) : 0,
    pin_pad: getComputedStyle(pin).padding,
    word_tx: (function () {
      var m = /(-?[\d.]+)px/.exec(getComputedStyle(word).translate || '');
      return m ? parseFloat(m[1]) : 0;
    })(),
    line_anim: (function () {
      var el = document.querySelector('.bc-coffee-title > .ani_bean_line_il');
      if (!el) return null;
      var cs = getComputedStyle(el, '::after');
      return cs.animationName + '|' + cs.animationIterationCount + '|' + cs.transform;
    })(),
    overflow_x: document.documentElement.scrollWidth - document.documentElement.clientWidth
  };
})()
"""

JS_ANIM = r"""
(function () {
  function q(s) { return document.querySelector(s); }
  var word = q('.bc-coffee-title__word'), pin = q('.bc-coffee-title__pin');
  var banner = q('.subpage-banner-h500');
  if (!word || !pin || !banner) return { found: false };
  var wordH = word.offsetHeight, bannerH = banner.offsetHeight;
  var bannerTop = banner.getBoundingClientRect().top + (window.pageYOffset || 0);
  function ty(el) {
    var m = /translate3d\(\s*0(?:px)?\s*,\s*(-?[\d.]+)px/.exec(el.style.transform || '');
    return m ? parseFloat(m[1]) : 0;
  }
  return {
    found: true,
    banner_h: bannerH,
    word_h: wordH,
    word_top: Math.round(word.getBoundingClientRect().top),
    pin: pin.style.transform || '',
    /* 出場位移終點（bc-coffee-title.js measure() 的 geo.lift） */
    lift_exp: -(bannerTop + word.offsetTop + wordH + 40),
    scroll_y: Math.round(window.scrollY),
    char_y: [].slice.call(document.querySelectorAll('.bc-coffee-title__char-inner')).map(ty)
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
            print(f"FAIL {name} :: {detail}")


REPORT = Report()


def exp_banner_h(w):
    return 212 if w >= 992 else (202 if w >= 768 else 190)


def exp_fs(w):
    return round(max(68.0, min(0.11 * w, 154.0)), 2)


def exp_top(w):
    return 184 if w >= 992 else (180 if w >= 768 else 158)


def exp_grid_top(w):
    return 326 if w >= 992 else (288 if w >= 768 else 264)


def exp_left(w):
    return 68 if w >= 992 else 16


def exp_count_fs(w):
    """[N-3] 精簡版數量小字：clamp(22px, --bc-ct-fs × .30, 48px)"""
    return round(max(22.0, min(0.30 * exp_fs(w), 48.0)), 2)


async def main():
    req = urllib.request.Request("http://localhost:9222/json/new?about:blank", method="PUT")
    tab = json.loads(urllib.request.urlopen(req).read())
    async with websockets.connect(tab["webSocketDebuggerUrl"], max_size=64 * 1024 * 1024) as ws:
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

        async def ev(expr):
            r = await send(msg("Runtime.evaluate", {"expression": expr, "returnByValue": True}))
            return r.get("result", {}).get("value")

        async def go(url, w, h, mobile, wait=3.0):
            await send(msg("Emulation.setDeviceMetricsOverride",
                           {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": mobile}))
            await send(msg("Page.navigate", {"url": url}))
            await asyncio.sleep(wait)

        await send(msg("Page.enable"))
        await send(msg("Runtime.enable"))

        # ---------- A. /coffee_menu/ 逐斷點版面 ＋ 動畫 ----------
        for w, h, mobile in [(1440, 900, False), (1024, 768, False), (900, 800, False),
                             (768, 900, True), (767, 800, True), (390, 844, True),
                             (320, 640, True)]:
            await go(URL_COFFEE, w, h, mobile)
            m = await ev(JS_LAYOUT)
            tag = f"@{w}"
            REPORT.check(f"A{tag} found+compact", m.get("found") and m.get("compact"), json.dumps(m)[:200])
            if not m.get("found"):
                continue

            REPORT.check(f"A{tag} banner_h == {exp_banner_h(w)}", m["banner_h"] == exp_banner_h(w), m["banner_h"])
            REPORT.check(f"A{tag} word fs == {exp_fs(w)}", abs(m["word_fs"] - exp_fs(w)) <= 0.05, m["word_fs"])
            REPORT.check(f"A{tag} word top == {exp_top(w)}", abs(m["word"]["t"] - exp_top(w)) <= 1.5, m["word"]["t"])

            # 小標（Line Up: Featured）在精簡版被隱藏（[N-3] display:none）
            REPORT.check(f"A{tag} featured hidden",
                         m["feat_display"] == "none" and m["feat"]["w"] == 0,
                         f"display={m['feat_display']} w={m['feat']['w']:.1f}")

            # 大字墨跡左緣＝Logo 墨跡左（logo 左 ＋ text-indent ＋ 全角「｛」左留白 0.71em）
            logo_ink = m["logo"]["l"] + m["logo_indent"] + 0.71 * m["logo_fs"]
            REPORT.check(f"A{tag} word ink left == logo ink left ({exp_left(w)})",
                         abs(m["word_ink_left"] - exp_left(w)) <= 1.2
                         and abs(m["word_ink_left"] - logo_ink) <= 1.5,
                         f"word_ink={m['word_ink_left']:.1f} logo_ink={logo_ink:.1f}")

            # 大字在模糊帶淡出線（75%）與 Logo 底之下
            fade = 0.75 * m["blur_h"]
            REPORT.check(f"A{tag} word top > blur fade ({fade:.0f})", m["word"]["t"] >= fade - 0.5,
                         f"word_t={m['word']['t']:.1f} fade={fade:.1f}")
            REPORT.check(f"A{tag} word top > logo bottom", m["word"]["t"] > m["logo"]["b"],
                         f"word_t={m['word']['t']:.1f} logo_b={m['logo']['b']:.1f}")

            # 大字不出視窗、不超出 banner
            REPORT.check(f"A{tag} word inside viewport", m["word"]["l"] >= 0 and m["word"]["r"] <= w,
                         f"{m['word']['l']:.1f}..{m['word']['r']:.1f}")
            REPORT.check(f"A{tag} word bottom <= banner bottom",
                         m["word"]["b"] <= m["banner"]["b"] + 1, f"{m['word']['b']:.1f} vs {m['banner']['b']:.1f}")

            # 數量小字在大字右側、不出視窗；[N-3] 放大後字級與墨跡頂對位
            if m.get("count"):
                REPORT.check(f"A{tag} count right of word & inside viewport",
                             m["count"]["l"] >= m["word"]["r"] - 1 and m["count"]["r"] <= w,
                             f"count={m['count']['l']:.0f}..{m['count']['r']:.0f} word_r={m['word']['r']:.0f}")
                REPORT.check(f"A{tag} count fs == {exp_count_fs(w)}",
                             m["count_fs"] is not None and abs(m["count_fs"] - exp_count_fs(w)) <= 0.1,
                             m["count_fs"])
                REPORT.check(f"A{tag} count ink top ≈ word ink top",
                             m["count_ink_top"] is not None
                             and abs(m["count_ink_top"] - m["word_ink_top"]) <= 1.5,
                             f"count={m['count_ink_top']:.1f} word={m['word_ink_top']:.1f}")

            # 商品列表上移（grid top）
            REPORT.check(f"A{tag} grid top == {exp_grid_top(w)}",
                         abs(m["grid_top"] - exp_grid_top(w)) <= 2, m["grid_top"])
            REPORT.check(f"A{tag} no horizontal overflow", m["overflow_x"] <= 0, m["overflow_x"])

            # 杯線 svg（ani_coffeecup.svg）整個節點已移除（include 不傳 ct_line）
            la = m.get("line_anim")
            REPORT.check(f"A{tag} cup line node removed", la is None, la)

            # 動畫：捲 60／0.5×h／0.75×h／0.8×h／h＋100／2.6h＋20
            a0 = await ev(JS_ANIM)
            hold_max = a0["banner_h"] + a0["word_h"]
            lift = abs(a0["lift_exp"])
            await ev("window.scrollTo(0, 60)")
            await asyncio.sleep(0.35)
            a60 = await ev(JS_ANIM)
            REPORT.check(f"A{tag} pin compensates 60px", "60px" in a60["pin"], a60["pin"])
            REPORT.check(f"A{tag} word stays at same viewport y (60)",
                         abs(a60["word_top"] - a0["word_top"]) <= 2,
                         f"{a0['word_top']} -> {a60['word_top']}")

            # 出場節奏（2026-12-18 使用者三次指示「動畫太快」）：精簡版 js 常數
            # EXIT_START_COMPACT 0.10／EXIT_SPAN_COMPACT 2.5 ⇒ 全程 0.7h → 2.6h
            # （比原站慢 ~3.7 倍、比上一版 1.95h 再慢 1.33 倍）
            # 0.5×h：p=0.16 → 最前字（offset 0.056）local 0.144 → ease 1.2%，其餘未動
            # （320 曾出現一次捲動位置還沒到位就取值 ⇒ 捲完再確認 scroll_y 才採樣）
            scroll_05 = int(hold_max * 0.5)
            for _ in range(3):
                await ev(f"window.scrollTo(0, {scroll_05})")
                await asyncio.sleep(0.35)
                ah = await ev(JS_ANIM)
                if ah.get("scroll_y") == scroll_05:
                    break
            r_half = max(abs(y) for y in ah["char_y"]) / lift
            REPORT.check(f"A{tag} exit slow at 0.5h (ratio 0.006~0.03)",
                         0.006 <= r_half <= 0.03,
                         f"ratio={r_half:.3f} y={max(ah['char_y'], key=abs):.1f} lift={lift:.1f}")
            # 0.75×h：p=0.26 → 最前字 local 0.283 → ease 9.1%（原站 98%）
            await ev(f"window.scrollTo(0, {int(hold_max * 0.75)})")
            await asyncio.sleep(0.35)
            aq = await ev(JS_ANIM)
            r_q = max(abs(y) for y in aq["char_y"]) / lift
            REPORT.check(f"A{tag} exit mid-way at 0.75h (ratio 0.05~0.15)",
                         0.05 <= r_q <= 0.15,
                         f"ratio={r_q:.3f} y={max(aq['char_y'], key=abs):.1f} lift={lift:.1f}")

            mid_scroll = int(hold_max * 0.8)
            await ev(f"window.scrollTo(0, {mid_scroll})")
            await asyncio.sleep(0.35)
            am = await ev(JS_ANIM)
            REPORT.check(f"A{tag} chars exit (negative translate)", any(y < -1 for y in am["char_y"]),
                         str(am["char_y"]))

            await ev(f"window.scrollTo(0, {hold_max + 100})")
            await asyncio.sleep(0.35)
            ae = await ev(JS_ANIM)
            REPORT.check(f"A{tag} pin stops at holdMax {hold_max}",
                         f"{hold_max}px" in ae["pin"], ae["pin"])

            # 新節奏的終點＝0.10h ＋ 2.5h ＝ 2.6h：全部字到位（y == lift）且已離視窗頂
            await ev(f"window.scrollTo(0, {int(hold_max * 2.6) + 20})")
            await asyncio.sleep(0.35)
            af = await ev(JS_ANIM)
            REPORT.check(f"A{tag} all glyphs at lift by 2.6h",
                         all(abs(y - af["lift_exp"]) <= 1.5 for y in af["char_y"]),
                         f"char_y={[round(y, 1) for y in af['char_y']]} lift={af['lift_exp']:.1f}")
            top_char = af["word_top"] + min(af["char_y"])
            REPORT.check(f"A{tag} glyphs gone above viewport",
                         top_char + af["word_h"] <= 1,
                         f"word_top={af['word_top']} char_y={min(af['char_y'])} h={af['word_h']}")
            await ev("window.scrollTo(0, 0)")
            await asyncio.sleep(0.25)

        # ---------- B. /bean_menu/ 回歸（不受 .bc-banner-compact 影響） ----------
        await go(URL_BEAN, 1440, 900, False)
        mb = await ev(JS_LAYOUT)
        REPORT.check("B1 bean_menu not compact", mb.get("found") and not mb.get("compact"), str(mb.get("compact")))
        if mb.get("found"):
            REPORT.check("B2 bean banner_h == 620", mb["banner_h"] == 620, mb["banner_h"])
            REPORT.check("B3 bean word fs == 448", abs(mb["word_fs"] - 448) <= 0.5, mb["word_fs"])
            # 置中要以 layout 寬（clientWidth，扣掉捲軸）為準；再扣掉 [C] 的墨跡補正 translate
            center = (mb["word"]["l"] + mb["word"]["r"]) / 2 - mb["word_tx"]
            REPORT.check("B4 bean word centered", abs(center - mb["client_w"] / 2) <= 2,
                         f"center={center:.1f} expect={mb['client_w'] / 2:.1f}")
            REPORT.check("B5 bean grid top >= 700 (still pushed down)", mb["grid_top"] >= 700, mb["grid_top"])
            REPORT.check("B6 bean no horizontal overflow", mb["overflow_x"] <= 0, mb["overflow_x"])
            REPORT.check("B7 bean loop line still animated",
                         (mb.get("line_anim") or "").startswith("loop-line01|infinite"),
                         mb.get("line_anim"))
            REPORT.check("B8 bean featured still visible", mb["feat_display"] != "none",
                         mb["feat_display"])
            REPORT.check("B9 bean count fs still 48", abs((mb.get("count_fs") or 0) - 48) <= 0.5,
                         mb.get("count_fs"))
            # B10 bean 出場節奏維持原站（預設 EXIT_START 0.3／EXIT_SPAN 0.7
            #     ⇒ 0.75×holdMax 時字已走完約 98%，沒有被精簡版的慢節奏影響）
            ab0 = await ev(JS_ANIM)
            hold_b = ab0["banner_h"] + ab0["word_h"]
            lift_b = abs(ab0["lift_exp"])
            await ev(f"window.scrollTo(0, {int(hold_b * 0.75)})")
            await asyncio.sleep(0.35)
            ab = await ev(JS_ANIM)
            r_b = max(abs(y) for y in ab["char_y"]) / lift_b
            REPORT.check("B10 bean exit rhythm unchanged (0.75h ratio >= 0.9)",
                         ab["scroll_y"] >= int(hold_b * 0.75) - 2 and r_b >= 0.9,
                         f"ratio={r_b:.3f} scroll={ab['scroll_y']}/{int(hold_b * 0.75)}")
            await ev("window.scrollTo(0, 0)")
            await asyncio.sleep(0.25)

        await send(msg("Page.close"))
        print(f"\n=== {REPORT.p} PASS / {REPORT.f} FAIL ===")


asyncio.run(main())
