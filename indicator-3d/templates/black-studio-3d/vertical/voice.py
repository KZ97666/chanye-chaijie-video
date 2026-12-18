"""Word-level timing. A single named segment is the largest possible paid operation."""

from common import *
import sys, subprocess as sp, unicodedata

MOODS = {
    "ask": "像当面考朋友一道题，带点好奇和笑意，疑问自然上扬，抛出问题后稍停，答案轻轻落下。",
    "explain": "像跟朋友一起在纸上画图，边画边聊，讲到变化时语气有起伏，关键比较词稍微加重。",
    "reveal": "像揭开谜底一样，对数字差距有一点惊讶，结尾松弛、干净利落，带点期待。",
}


def fields(segment):
    tone = segment["tone"]
    require(tone in MOODS, "语气应为 ask / explain / reveal")
    lines = segment["lines"]
    require(lines and all(l["say"].strip() and l["sub"].strip() for l in lines), "口播、字幕不可空")
    text = "".join(l["say"] for l in lines)
    require(
        len(text) <= 210 and not re.search(r"[0-9%/]|[一-龥]-[一-龥]", text),
        "请按自然气口拆短，数字和符号改成中文读法",
    )
    require(
        not re.search(
            "必涨|稳赚|加群|带单|目标价|速通指标|逻辑黑箱|半只肥猫|胖虎的花房",
            text + "".join(l["sub"] for l in lines),
        ),
        "检查串号或交易暗示",
    )
    ctx = (
        "亲切自然的中文男声，像个有经验的老朋友，口语化，不端着，不用播音腔。数字读清楚，句间留自然停顿。"
        + MOODS[tone]
    )
    return text, dict(
        api_version="v3",
        model=MODEL,
        speaker=SPEAKER,
        rate=-3,
        lufs=-16,
        studio_eq=True,
        context=ctx,
    )


def cache(root, k, seg):
    text, cfg = fields(seg)
    key = hashlib.sha256(
        json.dumps([text, cfg], sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()[:20]
    return root / "audio" / f"{slug(k)}-{key}"


def synth(root, k, seg, paid=False):
    p = cache(root, k, seg)
    txt, cfg = fields(seg)
    if p.with_suffix(".mp3").is_file() and p.with_suffix(".json").is_file():
        aligned(seg, read(p.with_suffix(".json")))
        return p
    require(paid, "缺少本段缓存。未授权，未发起网络请求")
    core = next(
        (
            x / "_video-core/scripts"
            for x in HOME.parents
            if (x / "_video-core/scripts/vo_batch.py").is_file()
        ),
        None,
    )
    require(core is not None, "缺少 _video-core/scripts/vo_batch.py")
    sys.path.insert(0, str(core))
    import vo_batch

    data = vo_batch.synth_segment(txt, str(p) + ".mp3", str(p) + ".json", cfg, False, False)
    aligned(seg, data)
    return p


def clean(s):
    return "".join(c for c in unicodedata.normalize("NFKC", s) if c.isalnum()).lower()


def aligned(seg, data):
    text, cfg = fields(seg)
    require(
        all(data.get(x) == cfg[x] for x in ("model", "speaker", "rate")), "音色、语速或模型不匹配"
    )
    letters = []
    marks = []
    for w in data["words"]:
        a, b = w["start"], w["end"]
        require(0 <= a <= b <= data["duration"] + 0.1, "词时间越界")
        for c in clean(w["word"]):
            letters.append(c)
            marks.append((a, b))
    require(letters and "".join(letters) == clean(text), "配音回传不完整或台词已改")
    require(all(x[0] <= y[0] for x, y in zip(marks, marks[1:])), "时间戳倒序")
    require(data["duration"] - marks[-1][1] < 1.5, "尾音需复查")
    rows = []
    i = 0
    for line in seg["lines"]:
        n = len(clean(line["say"]))
        require(n, "空语句")
        rows.append((marks[i][0], marks[i + n - 1][1], line["sub"]))
        i += n
    return rows


def timeline(root, script):
    cues = []
    shots = []
    cursor = 0.125
    for k, seg in script.items():
        p = synth(root, k, seg)
        data = read(p.with_suffix(".json"))
        length = float(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "csv=p=0",
                    str(p) + ".mp3",
                ]
            )
        )
        require(abs(length - data["duration"]) < 0.1, "音频与词表时长不符")
        rows = aligned(seg, data)
        cues.extend([[max(0.5, cursor + a - 0.055), cursor + b, sub] for a, b, sub in rows])
        shots.append(
            dict(
                id=k,
                file=str(p.relative_to(root)) + ".mp3",
                start=cursor,
                stop=cursor + length,
                action=seg["action"],
            )
        )
        require(math.isfinite(seg["pause"]) and seg["pause"] >= 0, "负停顿")
        cursor = math.ceil(24 * (cursor + max(length, rows[-1][1] + seg["pause"]))) / 24
    for j, row in enumerate(cues):
        nxt = cues[j + 1][0] if j + 1 < len(cues) else cursor
        row[1] = min(nxt, max(row[0] + 1, row[1] + 0.32))
        if nxt - row[1] < 0.36:
            row[1] = nxt
    check_cues(cues, cursor)
    return dict(frames=round(cursor * 24), fps=24, cues=cues, shots=shots)
