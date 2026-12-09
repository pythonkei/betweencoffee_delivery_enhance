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
  filter 設成 none），**用高 DPR（deviceScaleFactor: 5、viewport 1920 ⇒ 2016px）**
  截元素圖。
輸出（同名覆蓋）
  static/images/_deco_cheio_static.png   （1024×1024）

  ⚠ 2026-12-08 使用者指示「不需要 _deco_pingado_static.png」⇒ partial
  （templates/.../partials/bc_deco_duo.html）已移除 pingado 的 fallback img、檔案自版控刪除。
  ⚠ 2026-12-09（使用者：「目前需要移除 _deco_pingado_static.png」）：本腳本 2026-12-08 起
  仍會照樣產出該檔（只是沒有模板引用）⇒ 現改為**預設只烘 cheio**，pingado 需明確加
  `--with-pingado` 才會產生（避免跑一次就讓已刪除的檔重新長回 static/images/）。
  日後若恢復 pingado fallback，把 img 加回 partial 並用 `--with-pingado` 重烘即可。

2026-11-26 第五次（使用者指出「2 個動畫邊緣像素化」）
  舊版 raw 只有 480px：門檻遮罩與輸出同一個像素格 → 邊界只能落在整數像素上，
  末端 0.6px 模糊也補不回來（1:1 檢視是一階一階的硬邊；Retina 上 480→806 再放大更明顯）。
  現在：**遮罩在 raw 高解析（2016px）求、LANCZOS 降到 1024 輸出** ⇒ 每個輸出像素
  平均 2×2 個遮罩樣本＝真正的次像素抗鋸齒，再補 EDGE_BLUR 只為消除降採樣殘留。
  顯示盒最大 403 CSS px（1920 視窗）→ DPR2 需要 806px，1024 有餘裕。

用法
  python3 scripts/bake_deco_flat_png.py

⚠ 不冪等守門：本腳本只從 /tmp/raw_*.png 讀，**不會**把輸出檔當輸入。
  把已烘焙的成品再烘一次會二次 dilate／blur（實測 pingado 白奶泡會多長 3~4px、
  交界多一圈灰），所以缺 raw 時直接報錯而不是拿 dst 頂替。

⚠ 半徑換算：CLOSE_SIZE / FOAM_GROW 以 REF_CANVAS(480) 為調校基準，腳本依 raw 邊長
  自動換算（raw 2016 ⇒ 半徑 3px → 13px）；EDGE_BLUR 則是在「輸出解析度」上的值。
"""

import os
import sys

from PIL import Image, ImageChops, ImageFilter, ImageMath

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(BASE, "static", "images")

BROWN = (62, 34, 25)  # 咖啡液 RGB（與 CSS 濾鏡 feColorMatrix 相同）
WHITE = (255, 255, 255)  # 奶泡
REF_CANVAS = 480  # CLOSE_SIZE / FOAM_GROW 的調校基準邊長
CLOSE_SIZE = 7  # closing 半徑 3px（480px 畫布）→ 補 crema／杯身描邊造成的細縫
FOAM_GROW = 7  # 奶泡 dilate 3px → 蓋住奶泡內外兩條深色描邊
MILK_MAX_R_MINUS_B = 15  # 奶泡中性判準 R−B ≤ 15/255（與 CSS 的 +0.8 等價，11-26 放寬）
ALPHA_MIN = 24  # alpha 低於此值視為透明（與舊版逐像素版一致）
OUT_SIZE = 1024  # 輸出邊長；顯示盒最大 403 CSS px ⇒ DPR2 需 806px
# 降採樣（LANCZOS）後補抗鋸齒，數值以「輸出解析度」為單位。
# 2026-11-26 第六次（使用者：「邊緣像素化依然存在，縮小可以修復嗎」）：
#   0.5px 在 1024 輸出 → 顯示 403 CSS px 時只剩 0.2 CSS px，肉眼等於硬邊（仍是一階一階）。
#   提到 2.0px ⇒ 實測 alpha 0→255 過渡 9.1px（1024 上）＝顯示端約 3.6 CSS px，
#   降採樣階梯完全消失（1× 檢視是柔和邊，不再是樓梯）；>3 會長出淡色光暈。
EDGE_BLUR = 2.0

# 門檻 LUT（256 階，取代逐像素迴圈；等值於舊版條件）
#   咖啡液：alpha = 1.8 − (0.8504R + 2.8608G + 0.2888B)/255 ≥ 0.5
#           ⇔ luma709 ≤ 82.875（係數和恰為 4，故除以 4 即 luma709）
#   帶紅：5·(R−B)/255 ≥ 0.5 ⇔ R−B ≥ 25.5（以 +128 平移成 0–255 的 L 圖）
DARK_LUT = [255 if v <= 82 else 0 for v in range(256)]
CHROMA_LUT = [255 if v >= 154 else 0 for v in range(256)]
BRIGHT_LUT = [255 if v >= 128 else 0 for v in range(256)]  # luma709 ≥ 127.5
NEUTRAL_LUT = [255 if v <= 128 + MILK_MAX_R_MINUS_B else 0 for v in range(256)]
GATE_LUT = [255 if v >= ALPHA_MIN else 0 for v in range(256)]


def masks(img):
    """回傳 (coffee_mask, foam_mask)，兩者都是 PIL 'L'（255=入選，raw 解析度）。

    以 ImageMath + 256 階 LUT 取代舊版逐像素迴圈（2016² 從 ~20s 降到 <1s），
    判斷條件與舊版逐像素版完全等價（見上方 DARK_LUT 推導）。
    """
    r, g, b, a = img.convert("RGBA").split()

    # luma709（0–255）與「帶紅量 R−B」平移 128 後的輔助圖
    rf, gf, bf = r.convert("F"), g.convert("F"), b.convert("F")
    luma = ImageMath.unsafe_eval(
        "(a*0.8504 + b*2.8608 + c*0.2888) / 4", a=rf, b=gf, c=bf
    ).convert("L")
    chroma = ImageMath.unsafe_eval("a - b + 128", a=rf, b=bf).convert("L")

    gate = a.point(GATE_LUT)  # 透明像素（截圖外框）一律排除
    coffee = ImageChops.multiply(
        ImageChops.multiply(luma.point(DARK_LUT), chroma.point(CHROMA_LUT)), gate
    )
    foam = ImageChops.multiply(
        ImageChops.multiply(luma.point(BRIGHT_LUT), chroma.point(NEUTRAL_LUT)), gate
    )
    return coffee, foam


def _radius(ref_size, scale):
    """把 480px 基準的 morphology 尺寸換算成目前解析度的半徑（>=1 的整數）。"""
    return max(1, int(round((ref_size - 1) / 2.0 * scale)))


def _dilate(mask, radius):
    """方形膨脹。用 radius 次 3×3 MaxFilter 疊代＝單次大核的結果，但快得多。"""
    for _ in range(radius):
        mask = mask.filter(ImageFilter.MaxFilter(3))
    return mask


def _erode(mask, radius):
    for _ in range(radius):
        mask = mask.filter(ImageFilter.MinFilter(3))
    return mask


def close(mask, radius):
    """closing（先膨脹再侵蝕）：補細縫、外輪廓不變。"""
    return _erode(_dilate(mask, radius), radius)


def grow(mask, radius):
    return _dilate(mask, radius)


def _to_out(mask):
    """遮罩降採樣到輸出解析度 —— 這一步就是抗鋸齒的來源（每輸出像素平均 2×2 樣本）。"""
    return mask.resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS)


def paint(size, layers):
    """layers = [(mask, rgb), ...]，後者疊在前者上面。末端做 EDGE_BLUR 抗鋸齒。"""
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    for mask, rgb in layers:
        solid = Image.new("RGBA", size, rgb + (255,))
        out.paste(solid, (0, 0), mask)
    return out.filter(ImageFilter.GaussianBlur(EDGE_BLUR))


def bake_cheio(src, dst):
    img = Image.open(src)
    radius = _radius(CLOSE_SIZE, img.width / float(REF_CANVAS))
    coffee, _ = masks(img)
    mask = _to_out(close(coffee, radius))
    paint((OUT_SIZE, OUT_SIZE), [(mask, BROWN)]).save(dst)
    print("cheio  ->", dst, "%d×%d" % (OUT_SIZE, OUT_SIZE))


def bake_pingado(src, dst):
    """pingado 版（奶泡＋咖啡）。

    2026-12-08 起 pingado 的 fallback 已從 partial 移除、檔案自版控刪除 ⇒
    本函式目前**預設不會被執行**（main 內只有 cheio；要跑得加 --with-pingado）。
    """
    img = Image.open(src)
    scale = img.width / float(REF_CANVAS)
    coffee, foam = masks(img)
    body = close(ImageChops.lighter(coffee, foam), _radius(CLOSE_SIZE, scale))
    foam = grow(foam, _radius(FOAM_GROW, scale))
    paint(
        (OUT_SIZE, OUT_SIZE),
        [(_to_out(body), BROWN), (_to_out(foam), WHITE)],
    ).save(dst)
    print("pingado->", dst, "%d×%d" % (OUT_SIZE, OUT_SIZE))


def main():
    """預設只烘 cheio。

    2026-12-09（使用者：「目前需要移除 _deco_pingado_static.png」）：pingado 的 fallback
    早在 2026-12-08 就從 partial 移除、檔案也刪了，但本腳本每次執行都會把它重新長回
    static/images/ ⇒ 改成預設不產；真的需要時加 --with-pingado。
    """
    targets = [("cheio", bake_cheio)]
    if "--with-pingado" in sys.argv[1:]:
        targets.append(("pingado", bake_pingado))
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
