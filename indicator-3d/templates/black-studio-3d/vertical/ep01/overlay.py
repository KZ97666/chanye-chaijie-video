import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from visual import *
import visual as view
from timeline import cues, position
from bisect import bisect_right

starts = [a for a, b, w in cues]


def composite(i, p):
    k, s = position(i)
    img = getscene(p).copy()
    view.draw = ImageDraw.Draw(img)
    t = i / 24
    brand(t)
    if k == "red":
        lead(s)
    elif k == "green" and s >= 44.78:
        recap(s)
    elif k in ["green", "quiz"]:
        first(s)
    elif k == "rope":
        second(s)
    elif k == "wick":
        wick(s)
    elif k in ["paths", "shapes", "replay"]:
        third(s)
    elif k == "week":
        weekdraw(s)
    else:
        ending(s)
    a, b, w = cues[max(0, bisect_right(starts, t) - 1)]
    if a <= t < b:
        text(535, 1553, w, 55, C, 0, 7, mx=910)
    return img
