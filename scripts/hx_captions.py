"""Caption boundaries for aligned narration. Keep aligned words atomic."""
import html
import re

PUNCT = "，。！？；：、,.!?;:"
NUMBER = r"\d+(?:[.,]\d+)*(?:万亿美元|亿美元|万美元|亿元|万元|美元|元|毫秒|纳米|台|秒|条|%|倍|年|月|日)?"
ASCII = r"[A-Za-z][A-Za-z0-9]*(?:[.-][A-Za-z0-9]+)*"


def split_words(words, maximum, keywords):
    text = "".join(w["word"] for w in words)
    breaks = set()
    protected = [re.escape(k) for k in keywords if k] + [NUMBER, ASCII, "自己|机房|每秒|分店|设备|多少|没有|用户"]
    for pattern in protected:
        for match in re.finditer(pattern, text):
            breaks.update(range(match.start()+1, match.end()))
    offsets = [0]
    for w in words:
        offsets.append(offsets[-1] + len(w["word"]))
    # A useful pause outranks a mathematically equal split. No breaks within names.
    costs = {0: 0}
    back = {}
    for j, end in enumerate(offsets[1:], 1):
        if end in breaks:
            continue
        for i in range(j-1, -1, -1):
            if i not in costs:
                continue
            begin = offsets[i]
            piece = text[begin:end].strip(PUNCT)
            if not piece:
                continue
            if len(piece) > maximum and any(x in costs for x in range(i+1, j)):
                break
            penalty = 10 + (maximum-len(piece))**2 / maximum
            if len(piece) < 4:
                penalty += 6
            if end < len(text):
                if text[end-1] in PUNCT:
                    penalty -= 9
                elif text[end] in "用把给让但而再就要才从":
                    penalty -= 4
                if text[end] in PUNCT+"的了着吗呢":
                    penalty += 18
            if any(c in piece for c in "。！？"):
                penalty += 24
            if costs[i] + penalty < costs.get(j, float("inf")):
                costs[j] = costs[i]+penalty
                back[j] = i
    j, rows = len(words), []
    while j:
        if j not in back:
            raise ValueError(f"无可用断句，请核对时间戳和文本 {text[:30]}")
        i = back[j]
        part = text[offsets[i]:offsets[j]].strip(PUNCT)
        rows.append([words[i]["start"], words[j-1]["end"], part])
        j = i
    return rows[::-1]


def captions(segments, maximum, keywords):
    rx = re.compile("|".join([re.escape(k) for k in sorted(keywords, key=len, reverse=True) if k] + [NUMBER]))
    rows = []
    for seg in segments:
        words = [w for w in seg["words"] if w["word"].strip()]
        if not words:
            raise ValueError("没有词级时间戳 " + seg["label"])
        for a,b,s in split_words(words, maximum, keywords):
            out = []
            last = 0
            for m in rx.finditer(s):
                out.extend([html.escape(s[last:m.start()]), "<span class='hl'>"+html.escape(m[0])+"</span>"])
                last = m.end()
            out.append(html.escape(s[last:]))
            if rows:
                rows[-1][1] = min(rows[-1][1], a)
            rows.append([a,round(b+.08,3),"".join(out)])
    if any(b <= a for a,b,_ in rows):
        raise ValueError("字幕时间戳重叠或缺失，请核对配音对齐")
    return rows


def srt(rows):
    def fmt(t):
        minutes, ms = divmod(round(t*1000), 60000)
        h, m = divmod(minutes, 60)
        sec, frac = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{sec:02},{frac:03}"
    blocks = []
    for i, (a,b,text) in enumerate(rows,1):
        line = html.unescape(re.sub("<[^>]*>", "", text))
        blocks.append(f"{i}\n{fmt(a)} --> {fmt(b)}\n{line}\n")
    return "\n".join(blocks)
