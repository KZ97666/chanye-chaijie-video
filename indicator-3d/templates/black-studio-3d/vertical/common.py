"""Portable black-studio project contract. No network access."""

from pathlib import Path
import math, json, hashlib, re
from decimal import Decimal as D, ROUND_HALF_UP

HOME = Path(__file__).resolve().parent
FPS = 24
HEAD = 12
SPEAKER = "multi_male_dayi_v3_uranus_bigtts"
MODEL = "doubao-seed-tts-3.0"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def write(p, obj):
    Path(p).write_text(
        json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def digest(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def stamp(t):
    n = round(t * 1000)
    return "%02d:%02d:%02d,%03d" % (n // 3600000, n // 60000 % 60, n // 1000 % 60, n % 1000)


def subtitles(cues):
    return "".join(
        f"{i + 1}\n{stamp(a)} --> {stamp(b)}\n{txt}\n\n" for i, (a, b, txt) in enumerate(cues)
    ).encode("utf-8-sig")


def check_cues(cues, duration):
    require(cues, "字幕为空")
    prev = HEAD / FPS
    for i, (a, b, text) in enumerate(cues, 1):
        require(
            prev <= a < b <= duration + 0.001 and round(a * 1000) < round(b * 1000),
            f"字幕 {i} 越界或重叠",
        )
        require(text.strip() and "\n" not in text and "\r" not in text, f"字幕 {i} 空行或意外断句")
        prev = b


def check_numbers(data):
    results = []
    for row in data:
        kind = row["type"]
        values = [D(str(v)) for v in row["input"]]
        require(all(v.is_finite() for v in values), "非有限数")
        if kind == "day":
            prev, o, c = values
            require(min(values) > 0, "模拟价格须为正")
            pct = ((c - prev) * 100 / prev).quantize(D(".01"), rounding=ROUND_HALF_UP)
            out = ["阳" if c > o else "阴" if c < o else "平", str(pct)]
        elif kind == "ratio":
            a, b = values
            require(a > 0 and b >= 0, "数量或分母无效")
            out = [format((b / a).normalize(), "f")]
        elif kind == "week":
            require(len(values) >= 4 and len(values) % 4 == 0, "每个交易日按开、高、低、收填写")
            for o, h, l, c in zip(*[values[j::4] for j in range(4)]):
                require(0 < l <= min(o, c) <= max(o, c) <= h, "高低价顺序不成立")
            out = [str(v) for v in (values[0], max(values[1::4]), min(values[2::4]), values[-1])]
        else:
            raise ValueError("需为本期公式新增独立验算 " + kind)
        require(out == row["expect"], f"{kind} 计算得到 {out}，稿件为 {row['expect']}")
        results.append(out)
    require(results, "请先补齐算例")
    return results


def slug(name):
    require(
        re.fullmatch("[a-z][a-z0-9_]{0,47}", name) is not None, "段名须为小写英文、下划线和数字"
    )
    return name
