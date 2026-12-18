from PIL import Image, ImageFont, ImageDraw, ImageFilter
import numpy as np, glob, os, sys, functools, subprocess as sp
from story import *
from pathlib import Path

out = Path("out")
font = os.getenv("PINGFANG") or next(
    iter(glob.glob("/System/Library/AssetsV2/*/*/AssetData/PingFang.ttc")),
    "/System/Library/Fonts/PingFang.ttc",
)
dial = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
heavy = "/System/Library/Fonts/Supplemental/Arial Black.ttf"


@functools.lru_cache(None)
def F(n, k=11):
    return ImageFont.truetype(font if k >= 0 else (dial if k == -1 else heavy), n, index=max(0, k))


C = "#F6F7FF"
A = "#FFC85F"
G = "#47F1AA"
R = "#FF6076"
S = "#B9C9DF"
B = "#67D7FF"
M = "#8CA1BA"


def blend(c, u):
    return tuple(round(int(c[i : i + 2], 16) * u) for i in [1, 3, 5])


def bg():
    y, x = np.ogrid[-960:960, -540:540]
    r = (x / 551) ** 2 + ((y + 85) / 842) ** 2
    z = np.exp(-r * 1.39)
    q = np.exp(-(((x + 180) / 620) ** 2) - ((y + 760) / 450) ** 2)
    noise = np.random.RandomState(3).normal(0, 0.66, (1920, 1080))
    a = (
        np.stack([4 + z * 13 + q * 7, 7 + z * 21 + q * 12, 13 + z * 32 + q * 19], axis=2)
        + noise[:, :, None]
    )
    return Image.fromarray(np.uint8(a))


back = bg()


def text(x, y, txt, n, c=C, weight=1, k=11, align="m", mx=975):
    f = F(n, k)
    bb = f.getbbox(txt)
    while bb[2] - bb[0] > mx:
        n -= 1
        f = F(n, k)
        bb = f.getbbox(txt)
    l = (
        round(x - (bb[0] + bb[2]) / 2)
        if align == "m"
        else (x - bb[0] if align == "l" else x - bb[2])
    )
    z = round(y - (bb[1] + bb[3]) / 2)
    draw.text((l, z), txt, fill=c, font=f, stroke_width=weight, stroke_fill=c)


def rule(x1, x2, y, c, w=2):
    draw.line((x1, y, x2, y), fill=c, width=w)


import re


def brand(t, cover=False):
    text(540, 89, "模拟数据，仅作知识科普，不构成任何投资建议", 30, M, 0, 7)
    if cover:
        return
    # mark
    for j, (dy, h) in enumerate([(7, 21), (-5, 28), (3, 15)]):
        x = 80 + 16 * j
        yy = 179 + dy
        rule(x - 5, x + 5, yy, A, h)
        draw.line((x, yy - h * 0.5 - 7, x, yy + h * 0.5 + 7), A, 2)
    text(138, 179, "指标老掌柜", 35, C, 0, 11, "l")
    text(995, 177, "01    /    K线", 34, A, 0, 11, "r")


def stamp(t):
    n = round(t * 1000)
    return "%02d:%02d:%02d,%03d" % (n // 3600000, n // 60000 % 60, n // 1000 % 60, n % 1000)


def title(w, c=C, n=86, y=352):
    text(540, y, w, n, c, 0, 11, mx=951)


def price(x, py, lab, p, c=C):
    x = min(x, 891)
    text(x, py - 39, lab, 41, c, 0)
    text(x, py + 23, f"{p:.2f}", 69, c, 0, -1)


def val(x, py, w, c=C, n=70):
    text(x, py, w, n, c, 0, -1)


def note(w, c=S):
    text(540, 1430, w, 52, c, 0)


def keynum(tag, w, c):
    text(540, 271, tag, 44, S, 0)
    text(540, 369, w, 87, c, 0)


def first(t):
    p, a, c, h, l, b, d, s, f, q = config(t)
    v, H, U = day(t)
    Y1 = lambda v: 960 - 100 * y(t, v)
    if t > b + 0.08:
        price(910, Y1(p), "昨收", p, A)
    if t > d + 0.61:
        price(910, Y1(a), "今开", a)
    if t >= f - 0.03:
        price(910, Y1(c), "今收", c)
    if s <= t < f:
        text(122, Y1(v), f"{v:.2f}", 53, A, 0, -1)
    if t < 44.78:
        if t < 34.06:
            title("第二天，反过来", A)
        elif t < 36.46:
            title("从 25.80 回落")
        elif t < 38.77:
            keynum("今收 − 今开", "−0.60 元", G) if t < 37.52 else title("阴线", G, 109)
        elif t < 40.77:
            title("跟昨收比呢？", A)
        elif t < 42.16:
            keynum("今收 − 昨收", "+0.40 元", R)
        else:
            keynum("全天涨跌幅", "+1.61%", R)
            note("0.40 ÷ 24.80 ≈ 1.61%", R)
    else:
        if t < 54.29:
            title("换你来算", A)
        elif t < 58.77:
            title("红还是绿？" if t < 55.45 else "全天涨了，还是跌了？", A, 82)
            if t >= 56.65:
                note("红还是绿？", C)
        elif t < 61.28:
            keynum("比今开高 5 毛", "阳线", R)
        else:
            keynum("比昨收低 4 毛", "−2.00%", G)
            note("−0.40 ÷ 20.00 = −2.00%", G)


def second(t):
    if t < 68.61:
        title("这两条细线怎么画？", A, 82)
        if t > 65.64:
            text(781, 719, "上影线", 55, A, 0)
        if t > 65.21:
            text(297, 1218, "下影线", 55, A, 0)
        return
    if t < 76.54:
        title("价格就像拔河的绳结", A, 75, 302)
        if 68.89 < t < 74.12:
            text(850, 598, "买方往上拉", 48, R, 1)
        if t > 70.96:
            text(842, 1309, "卖方往下拽", 48, G, 1)
        if t > 72.54:
            text(867, 960 - 100 * Y(tug(t)), "金结" if t < 74.4 else "价格", 58, A, 1)
        return
    if t < 93.48:
        if t < 79.28:
            keynum("早上九点半", "25.00 元", C)
        elif t < 80.97:
            title("开盘是起点", A, 78, 311)
        elif t < 85.12:
            keynum("绳结位置" if t < 82.66 else "盘中最低", f"{tug(t):.2f} 元", G)
        elif t < 87.28:
            keynum("再往上", f"{tug(t):.2f} 元", R)
        elif t < 88.77:
            keynum("绳结位置" if t < 87.93 else "盘中最高", f"{tug(t):.2f} 元", R)
        else:
            keynum(
                "绳结位置" if t < 90.92 else "下午三点" if t < 91.96 else "收盘定格",
                f"{tug(t):.2f} 元",
                A,
            )
    elif t < 96.43:
        title("开盘和收盘之间", A, 80)
    elif t < 97.96:
        title("这块叫实体", R)
    elif t < 101.27:
        title("价差越大，实体越长", C, 77)
    for j, (tag, p, st) in enumerate(
        [("开盘", 25, 78.84), ("最低", 24.6, 83.66), ("最高", 26, 87.92), ("收盘", 25.4, 90.88)]
    ):
        if t < st:
            continue
        if t >= 97.98 and t < 101.18 and j == 3:
            continue
        if t >= 97.98 and t < 101.18 and j == 2:
            continue
        col = A if (j == 1 and 107 <= t < 112.84) or (j == 2 and 101.27 <= t < 107) else C
        price(918, 960 - Y(p) * 100, tag, p, col)
    if 96.39 <= t < 101.18:
        text(207, 989, "实体", 60, R, 1)
    if 101.27 <= t < 106.99:
        text(206, 740, "上影线", 57, A, 1)
    if 106.99 <= t < 112.84:
        text(206, 1217, "下影线", 57, A, 1)


@functools.lru_cache(maxsize=3)
def getscene(p):
    scene = Image.open(p).convert("RGBA")
    img = back.copy()
    small = scene.resize((108, 116), Image.Resampling.BOX)
    alpha = small.getchannel("A")
    shade = alpha.filter(ImageFilter.GaussianBlur(2.4)).resize((1080, 1160))
    img.paste((0, 0, 0), (13, 401, 1093, 1561), shade.point(lambda x: x * 0.73))
    glow = small.filter(ImageFilter.GaussianBlur(8)).resize((1080, 1160))
    img.paste(glow, (0, 380), glow.getchannel("A").point(lambda x: x * 0.31))
    img.paste(scene, (0, 380), scene)
    return img


def third(t):
    if t < 150.926:
        if t < 120.88:
            title("两根一样的阳线", C)
        elif t < 124.4:
            title("哪天先冲高？", A, 99)
        elif t < 129.29:
            title("甲先冲高，再下探", A, 82)
        elif t < 135.84:
            title("乙先探低，再冲高", B, 82)
        elif t < 137.64:
            title("开盘都是 25 元", C)
        elif t < 139.25:
            title("收盘都是 25.40 元", C)
        elif t < 141.78:
            title("最高、最低也相同", A, 82)
        elif t < 143.5:
            title("同样四个价", C)
        elif t < 145.69:
            title("收起分时图", A)
        else:
            title("单看日线，分不出", A, 82)
        if t < 135.84 or t >= 145.69:
            text(304, 1423, "甲" if t < 125 else "甲  先冲高", 56, A, 1)
            text(776, 1423, "乙" if t < 131.5 else "乙  先探低", 56, B, 1)
        elif t < 145.69:
            if t > 139.45:
                val(540, 493, "26.00", A, 57)
            if t > 140.38:
                val(540, 1404, "24.60", A, 57)
        if 126.57 <= t < 129.29:
            val(304, 495, "26.00", A, 60)
            if t > 128.1:
                val(304, 1351, "24.60", A, 54)
        if 131.41 < t < 135.84:
            val(776, 1351, "24.60", B, 54)
            if t > 133.96:
                val(776, 495, "26.00", B, 60)
    elif t < 163.88:
        if t < 152.52:
            title("换两根试试", A)
        elif t < 155.8:
            title("开盘和收盘隔多远？" if t < 154.51 else "实体", C if t < 154.51 else A, 83)
        elif t < 158.2:
            title("盘中到过哪里？" if t < 157.07 else "影线", C if t < 157.07 else A)
        else:
            title("实体越长，价差越大", A, 78)
        if t >= 159.89:
            text(333, 529, "收盘靠近最高", 48, R, 1)
        if t >= 161.88:
            text(757, 1363, "收盘靠近最低", 48, G, 1)
    elif t < 177.70:
        if t < 166.79:
            title("开盘和收盘挨得很近", C, 77)
        elif t < 171.78:
            title("长下影线", A, 100)
        else:
            title("长上影线", A, 100)
        if 168.54 < t < 171.78:
            note("向下探过，又拉回来", C)
        if t >= 172.5:
            text(325, 542, "先跌后回升", 49, S, 1)
            if t > 174.1:
                text(748, 1382, "冲高后回落", 49, G, 1)
    elif t < 185.797:
        title("开盘价 ＝ 收盘价" if t < 183.96 else "十字星", A, 94)
        if 180.02 < t < 182.1:
            note("实体缩成一横", C)
        if t >= 182.1:
            text(317, 733, "上影线", 52, S, 1)
            text(750, 1182, "下影线", 52, S, 1)


def wick(t):
    if t < 110.95:
        title("盘中最高  26.00", C)
    elif t < 113.54:
        title("收盘回到  25.40", C, 82)
    elif t < 116.9:
        title("这 6 毛，在哪儿？", A, 86)
    elif t < 118.68:
        title("红柱上方的细线", A, 81)
    elif t < 122.01:
        title("从收盘价到最高价", C, 81)
    elif t < 124.29:
        keynum("上影线", "0.60 元", A)
    elif t < 125.70:
        title("底下这截呢？", A)
    elif t < 127.42:
        title("开盘  25.00", C)
    elif t < 129.39:
        title("最低  24.60", C)
    elif t < 132.79:
        keynum("下影线", "0.40 元", A)
    elif t < 135.68:
        title("一天，四个价", A)
    else:
        title("还漏了什么？", C)
    for j, (tag, p) in enumerate([("开盘", 25), ("最低", 24.6), ("最高", 26), ("收盘", 25.4)]):
        if j == 3 and 108.5 <= t < 112.74:
            continue
        color = (
            A
            if (j == 1 and 127.42 <= t < 132.79)
            or (j == 2 and (t < 110.95 or 120.23 <= t < 124.29))
            or (j == 3 and 112.74 <= t < 120.23)
            or (j == 0 and 125.7 <= t < 127.42)
            else C
        )
        price(918, 960 - Y(p) * 100, tag, p, color)
    if 113.54 <= t < 116.90:
        text(221, 733, "0.60", 66, A, 0, -1)
    if 122.02 <= t < 124.29:
        text(209, 735, "上影线", 54, A, 0)
    if 131.08 <= t < 132.79:
        text(205, 1217, "下影线", 54, A, 0)


def weekdraw(t):

    if t < 2.0:
        title("同一周的五根日线", C, 82)
    elif t < 4.86:
        title("周五收绿", G, 94)
    elif t < 7.8:
        title("周线怎么是红的？", A, 85)
    elif t < 9.5:
        title("同一个收盘价", A)
    elif t < 12.00:
        title("比周五开盘低", G, 88)
    elif t < 15.2:
        title("周线从哪儿算起？", A, 83)
    elif t < 19.17:
        title("周一开盘  25.00", C, 84)
    elif t < 21.91:
        title("周五收盘  25.40", C, 84)
    elif t < 24:
        keynum("比周一开盘高", "+0.40 元", R)
    elif t < 25.94:
        title("周线收红", R, 87)
    elif t < 27.28:
        title("周四最高", A, 87)
    elif t < 28.2:
        title("周二最低", A, 87)
    elif t < 30.34:
        title("四个价格合在一起", A, 81)
    else:
        title("五天合成一根周线", A, 82)

    if t < 4.87 or 15.2 <= t < 28.22:
        for j, w in enumerate("一二三四五"):
            on = (
                (j == 4 and (2.01 < t < 4.87 or 19.17 <= t < 21.94))
                or (j == 0 and 15.2 < t < 19.17)
                or (j == 3 and 25.94 <= t < 27.28)
                or (j == 1 and 27.28 <= t < 28.22)
            )
            if (t < 5 and t > 0.1 + 0.217 * j) or (t > 15.2 + 0.102 * j):
                text(540 + (j - 2) * 164, 1438, "周" + w, 46, A if on else S, 0)
    if 6.35 <= t < 15.2:
        text(337, 1443, "周五日线", 52, G, 0)
        text(743, 1443, "周线", 52, R, 0)
        if t > 8.22:
            text(540, 844, "25.40", 60, A, 0, -1)
        if t > 9.6:
            text(326, 557, "开 25.74", 45, C, 0)
        if t > 12.94:
            text(868, 1178, "开盘？", 45, A, 0)
    if t >= 26.25:
        val(832, 501, "26.00", A, 64)
    if t >= 27.58:
        val(205, 1281, "24.60", A, 59)
    if t >= 29.9:
        text(210, 991, "开 25.00", 49, C, 0)
        text(849, 817, "收 25.40", 49, C, 0)


def ending(t):
    if t < 241.4:
        title("两根一样的阳线", C)
    elif t < 242.33:
        title("开盘一样", A)
    elif t < 243.42:
        title("收盘一样", A)
    elif t < 245.74:
        title("最高、最低也一样", A, 84)
    elif t < 248.59:
        title("差别在哪儿？", A, 96)
    elif t < 251.64:
        title("成交股数", C, 88)
    elif t < 254.5:
        title("两天的成交股数", A, 82)
    elif t < 257.19:
        keynum("右边是左边的", "20 倍", A)
    elif t < 260.62:
        title("单看阳线，分不出", A, 83)
    elif t < 264.55:
        title("每根柱子对应一天", C, 80)
    elif t < 265.99:
        title("成交量", A, 104)
    else:
        keynum("下一集", "成交量", A)
    if 250.24 <= t < 260.62:
        text(324, 1408, "30 万股", 58, C, 0)
    if 252.91 <= t < 260.62:
        text(756, 1408, "600 万股", 58, A, 0)


def lead(t):
    if t < 4.80:
        title("红 K 线，涨还是跌？" if t < 4.03 else "两个都对", A, 88)
        if 0.93 <= t < 4.23:
            text(165, 1145, "涨", 50, R, 0)
            text(166, 1224, "4 毛", 72, R, 0)
        if 2.56 <= t < 4.23:
            text(877, 737, "跌", 50, G, 0)
            text(877, 816, "6 毛", 72, G, 0)
        return
    if t < 6.57:
        title("今天开盘", C, 92)
    elif t < 8.39:
        title("今天收盘", C, 92)
    elif t < 10.41:
        keynum("收盘比开盘高", "+0.40 元", R)
    elif t < 12.88:
        title("阳线", R, 108)
    elif t < 14.74:
        title("昨天收在哪儿？", A)
    elif t < 16.25:
        title("昨收  25.40", A)
    elif t < 18.54:
        keynum("今天低开", "1.00 元", G)
    elif t < 20.35:
        title("只涨回 4 毛", R)
    elif t < 22.90:
        keynum("今收 − 昨收", "−0.60 元", G)
    elif t < 24.03:
        title("红柱，全天收跌", C, 88)
    else:
        keynum("全天涨跌幅", "−2.36%", G)
    if t > 5:
        price(913, 1272, "今开", 24.4, C if t < 12.88 else S)
    if t > 7.72:
        price(913, 1016, "今收", 24.8, C)
    if t > 14.36:
        price(913, 632, "昨收", 25.4, A)
    if t >= 24.03:
        note("−0.60 ÷ 25.40 ≈ −2.36%", G)


def recap(t):
    if t < 45.53:
        title("先找各自的收盘价", C, 83)
    elif t < 47.13:
        title("和今开比，定颜色", A, 83)
    else:
        title("和昨收比，算涨跌幅", A, 80)
    if t > 45.09:
        for j, x in enumerate([348, 732]):
            text(
                x,
                1413,
                ("今收 24.80", "今收 25.20")[j]
                if t < 45.53
                else ("高 4 毛", "低 6 毛")[j]
                if t < 47.13
                else ("跌 2.36%", "涨 1.61%")[j],
                54,
                C if t < 45.53 else (R, G)[j] if t < 47.13 else (G, R)[j],
                0,
            )
