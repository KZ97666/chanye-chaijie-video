"""Render typography at actual delivery size. The cover and 3D layers stay independent."""

import glob, os, subprocess as sp, functools
from common import *
from PIL import Image, ImageDraw, ImageFont


@functools.lru_cache(None)
def font(size, bold):
    f = os.getenv("PINGFANG") or next(
        iter(glob.glob("/System/Library/AssetsV2/*/*/AssetData/PingFang.ttc")),
        "/System/Library/Fonts/PingFang.ttc",
    )
    return ImageFont.truetype(f, size, index=11 if bold else 7)


def label(im, box, s, n, ink="#F6F7FF", bold=False, left=False):
    x, y, r, b = box
    require(0 <= x < r <= 1080 and 0 <= y < b <= im.height and "\n" not in s, s)
    d = ImageDraw.Draw(im)
    f = font(n, bold)
    l, t, h, v = d.textbbox((0, 0), s, font=f)
    require(h - l <= r - x and v - t <= b - y, "文字越界，请缩短或重新分行 " + s)
    d.text((x - l if left else (x + r - l - h) / 2, (y + b - t - v) / 2), s, font=f, fill=ink)


def background(h):
    import numpy as np

    y, x = np.ogrid[:h, :1080]
    p = np.exp(-(((x - 478) / 620) ** 2) - ((y - h * 0.325) / 810) ** 2)
    return Image.fromarray(np.dstack([3 + 17 * p, 6 + 31 * p, 12 + 48 * p]).astype("uint8"))


def layer(p, size):
    im = Image.open(p).convert("RGBA")
    require(im.size == size and im.getbbox(), "透明层尺寸错误或空帧 " + str(p))
    return im


def encode(path):
    return [
        "ffmpeg",
        "-n",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1080x1920",
        "-r",
        "24",
        "-i",
        "-",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-g",
        "48",
        str(path),
    ]


def cover(meta, hero, dst):
    art = layer(hero, (1080, 1440))
    page = background(1920)
    page.paste(art, (0, 240), art)
    gold = "#FFC759"
    label(page, (100, 321, 740, 420), "指标老掌柜", 67, gold, True, True)
    label(page, (100, 421, 660, 597), meta["episode"], 148, gold, True, True)
    label(
        page,
        (94, 562, 985, 897),
        meta["title"],
        min(275, 865 // len(meta["title"])),
        "#F6F9FF",
        True,
        True,
    )
    dst.mkdir(parents=True, exist_ok=False)
    page.save(dst / "vertical.png")
    poster = page.crop((0, 240, 1080, 1680))
    poster.save(dst / "cover.png")
    poster.resize((180, 240), Image.Resampling.LANCZOS).save(dst / "thumb.png")
    sp.run(encode(dst / "head.mp4"), input=page.tobytes() * 12, check=True)

    write(dst / "poster.json", poster_id(meta, dst))


def poster_id(meta, dst):
    return {"project": meta, "cover": digest(dst / "cover.png"), "head": digest(dst / "head.mp4")}


def check_poster(meta, dst):
    require(read(dst / "poster.json") == poster_id(meta, dst), "封面、片头或集号有变，请重新核对")


def compose(meta, plan, frames, dst):
    base = background(1920)
    label(base, (44, 57, 1036, 122), "模拟数据，仅作知识科普，不构成任何投资建议", 30, "#A7B6CC")
    label(base, (78, 144, 390, 219), "指标老掌柜", 36, bold=True, left=True)
    label(
        base, (659, 144, 1010, 219), meta["episode"] + "  /  " + meta["title"], 34, "#FFC759", True
    )
    with sp.Popen(encode(dst), stdin=sp.PIPE) as process:
        for i in range(12, plan["frames"]):
            t = i / 24
            im = base.copy()
            art = layer(frames / f"{i:05}.png", (1080, 1160))
            im.paste(art, (0, 380), art)
            for e in plan["labels"]:
                if e["start"] <= t < e["stop"]:
                    label(
                        im,
                        e["box"],
                        e["text"],
                        e["size"],
                        e.get("ink", "#FFC759"),
                        e.get("emphasis", False),
                    )
            for a, b, w in plan["cues"]:
                if a <= t < b:
                    label(im, (80, 1512, 990, 1594), w, 55)
                    break
            process.stdin.write(im.tobytes())
        process.stdin.close()
        require(process.wait() == 0, "编码失败")
