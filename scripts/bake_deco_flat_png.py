#!/usr/bin/env python3
"""把 about 頁兩個裝飾位（Long / Pingado）的靜態 fallback PNG 烘焙成「只留液體、單一顏色」。

用途
  prefers-reduced-motion 或 Rive runtime 載入失敗時，CSS 會顯示 .bc-deco__fallback。
  舊版是「原始 artboard 截圖 + CSS 濾鏡」，杯身帶線／杯口橢圓線會留下 1px 透明細縫，
  看起來像液體被切成兩段。此腳本用與 CSS 濾鏡相同的判準把原始截圖先處理成
  平塗啡色（+ Pingado 的白奶泡），再以 closing 把細縫補平。

輸入（**原始 artboard 截圖**，需先存在；不是上一次的烘焙成品）
  /tmp/raw_cheio.png
  /tmp/raw_pingado.png
  取得方式：Playwright 截圖 about 頁的 Rive canvas（先 evaluate 把 canvas 的
  filter 設成 none、transform 設成 none，再以 device 解析度截 480×480 的元素圖）。
輸出（同名覆蓋）
  static/images/_deco_cheio_static.png
  static/images/_deco_pingado_static.png

用法
  python3 scripts/bake_deco_flat_png.py

⚠ 不冪等守門：本腳本只從 /tmp/raw_*.png 讀，**不會**把輸出檔當輸入。
  把已烘焙的成品再烘一次會二次 dilate／blur（實測 pingado 白奶泡會多長 3~4px、
  交界多一圈灰），所以缺 raw 時直接報錯而不是拿 dst 頂替。
"""

import os
import sys

from PIL import Image, ImageChops, ImageFilter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(BASE, "static", "images")

BROWN = (62, 34, 25)  # 咖啡液 RGB（與 CSS 濾鏡 feColorMatrix 相同）
WHITE = (255, 255, 255)  # 奶泡
CLOSE_SIZE = 7  # closing 半徑 3px（480px 畫布）→ 補 crema／杯身描邊造成的細縫
FOAM_GROW = 7  # 奶泡 dilate 3px → 蓋住奶泡內外兩條深色描邊
MILK_MAX_R_MINUS_B = 15  # 奶泡中性判準 R−B ≤ 15/255（與 CSS 的 +0.8 等價，11-26 放寬）
# 2026-11-26（使用者指示「奶泡邊緣出現像素」）：平塗後補 0.6px 高斯模糊當抗鋸齒，
# 與 CSS 濾鏡末端 <feGaussianBlur stdDeviation="0.6"> 同一級柔度（兩條路徑看起來一致）。
EDGE_BLUR = 0.6


def luma(r, g, b):
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0


def masks(img):
    """回傳 (coffee_mask, foam_mask)，兩者都是 PIL 'L'（255=入選）。"""
    w, h = img.size
    px = img.convert("RGBA").load()
    coffee = Image.new("L", (w, h), 0)
    foam = Image.new("L", (w, h), 0)
    cp, fp = coffee.load(), foam.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 24:
                continue
            lum = luma(r, g, b)
            warm = (r - b) / 255.0
            # CSS 的 feFuncA type="discrete" tableValues="0 1" 在 0.5 是「含界」
            # （0.5 落在第 2 個區間）→ Python 端要用 >=
            # 咖啡液：暗 AND 帶紅（與 CSS 的 -0.8504/-2.8608/-0.2888 0 1.8 等價）
            if (
                1.8 - (0.8504 * r / 255.0 + 2.8608 * g / 255.0 + 0.2888 * b / 255.0)
                >= 0.5
            ):
                if 5.0 * warm >= 0.5:
                    cp[x, y] = 255
            # 奶泡：亮 AND 中性（R−B ≤ MILK_MAX_R_MINUS_B；舊版要求 B ≥ R，
            # 純白剛好卡在門檻 → 抗鋸齒像素全被排除、奶泡邊緣出現鋸齒 + 下緣淺灰圈變黑帶）
            if lum >= 0.5 and (r - b) <= MILK_MAX_R_MINUS_B:
                fp[x, y] = 255
    return coffee, foam


def close(mask):
    return mask.filter(ImageFilter.MaxFilter(CLOSE_SIZE)).filter(
        ImageFilter.MinFilter(CLOSE_SIZE)
    )


def grow(mask):
    return mask.filter(ImageFilter.MaxFilter(FOAM_GROW))


def paint(size, layers):
    """layers = [(mask, rgb), ...]，後者疊在前者上面。末端做 EDGE_BLUR 抗鋸齒。"""
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    for mask, rgb in layers:
        solid = Image.new("RGBA", size, rgb + (255,))
        out.paste(solid, (0, 0), mask)
    return out.filter(ImageFilter.GaussianBlur(EDGE_BLUR))


def normalize(img):
    """截圖 bounding box 可能出現 480.5 → 481 這種奇數，裁成偶數好對齊 1:1 方框。"""
    w, h = img.size
    if w % 2 or h % 2:
        img = img.crop((0, 0, w - w % 2, h - h % 2))
    return img


def bake_cheio(src, dst):
    img = Image.open(src)
    coffee, _ = masks(img)
    normalize(paint(img.size, [(close(coffee), BROWN)])).save(dst)
    print("cheio  ->", dst)


def bake_pingado(src, dst):
    img = Image.open(src)
    coffee, foam = masks(img)
    body = close(ImageChops.lighter(coffee, foam))
    normalize(paint(img.size, [(body, BROWN), (grow(foam), WHITE)])).save(dst)
    print("pingado->", dst)


def main():
    targets = [
        ("cheio", bake_cheio),
        ("pingado", bake_pingado),
    ]
    for variant, fn in targets:
        dst = os.path.join(IMG_DIR, "_deco_%s_static.png" % variant)
        raw = "/tmp/raw_%s.png" % variant
        if not os.path.exists(raw):
            print(
                "缺少原始 artboard 截圖: %s（見檔頭「輸入」說明；"
                "不可用 %s 頂替，會二次烘焙）" % (raw, dst),
                file=sys.stderr,
            )
            sys.exit(1)
        fn(raw, dst)


if __name__ == "__main__":
    main()
