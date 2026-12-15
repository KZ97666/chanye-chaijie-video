#!/usr/bin/env python3
"""Audit a delivery independently of the renderer. No speech recognition."""
import argparse
import html
import json
import re
import statistics
import subprocess
from fractions import Fraction
from pathlib import Path


def seconds(code):
    h, m, s = code.replace(",", ".").split(":")
    return round(3600 * int(h) + 60 * int(m) + float(s), 3)


def captions(path):
    raw = path.read_text(encoding="utf-8-sig")
    if path.suffix == ".js":
        rows = json.loads(raw.split("=", 1)[1].strip().rstrip(";"))
        return [(a, b, html.unescape(re.sub("<[^>]*>", "", s))) for a, b, s in rows]
    rows = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        m = re.fullmatch(r"(?:\d+\s+)?([\d:,\.]+)\s*-->\s*([\d:,\.]+)\s+(.+)", block, re.S)
        if not m:
            raise ValueError("无法解析字幕 " + block[:60])
        rows.append((seconds(m[1]), seconds(m[2]), m[3].replace("\n", "")))
    return rows


def report(rows, dur, terms, fps=25):
    errors, notes = [], []
    prev = 0
    if not rows:
        raise ValueError("没有字幕")
    merged = ""
    owners = []
    for i, (a, b, text) in enumerate(rows):
        if not (prev <= a < b <= dur + 1/fps) or not text.strip():
            errors.append(f"{i+1} 条字幕重叠、空白或越界 {a}–{b}")
        if b-a < .55 or len(text.replace(" ", "")) > (b-a)*10:
            notes.append(f"{a:.2f}s 短显或密集 · {text}")
        prev = b
        chars = re.sub(r"\s+", "", text).lower()
        merged += chars
        owners.extend([i]*len(chars))
    hits = {}
    for word in terms:
        token = re.sub(r"\s+", "", word).lower()
        if not token:
            raise ValueError("空关键词")
        hits[word] = []
        for match in re.finditer(re.escape(token), merged):
            i, j = owners[match.start()], owners[match.end()-1]
            if i != j:
                notes.append(f"{rows[i][0]:.2f}s 跨行专名 · {word}")
            hits[word].append([rows[i][0], rows[j][1]])
        if not hits[word]:
            notes.append(f"没有定位到 {word}，手工核对书写与读法")
    return dict(duration=dur, count=len(rows), median=round(statistics.median(b-a for a,b,_ in rows),3),
                first=rows[0][0], tail=round(dur-rows[-1][1],3), terms=hits, warnings=notes, errors=errors)


def run(args):
    data = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                      "-of", "json", str(args.video)]))
    v = next(s for s in data["streams"] if s["codec_type"] == "video")
    a = next(s for s in data["streams"] if s["codec_type"] == "audio")
    fps, dur = float(Fraction(v["avg_frame_rate"])), float(v["duration"])
    info = report(captions(args.subs), dur, args.term, fps)
    info.update(size=[v["width"], v["height"]], fps=fps)
    if abs(dur-float(a["duration"])) > max(2/fps, .10):
        info["errors"].append("音画流时长差超过两帧及 100ms")
    if args.baseline:
        for track, mode in [("a", "audio"), ("v", "video")]:
            if mode not in args.lock:
                continue
            def fingerprint(path):
                return subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-map","0:"+track+":0",
                                                "-c","copy","-f","hash","-hash","sha256","-"]).strip()
            if fingerprint(args.video) != fingerprint(args.baseline):
                info["errors"].append(f"受保护的 {mode} 压缩流发生变化")
    if args.out.exists() and any(args.out.iterdir()):
        raise ValueError("请指定空的审核输出目录，保留已有文件")
    args.out.mkdir(parents=True, exist_ok=True)
    stamps = {0, .6, 1.5, 3, dur/2, dur-1/fps}
    if args.review:
        for r in json.loads(args.review.read_text()):
            stamps.update(r["frames"])
            stamps.update(r.get("answers", {}).values())
    def extract(start, *options):
        subprocess.run(["ffmpeg","-v","error","-n","-ss",str(start),"-i",str(args.video),*options],check=True)
    for n, (word, intervals) in enumerate(info["terms"].items(), 1):
        for j,(start,end) in enumerate(intervals, 1):
            stamps.update([start, min(start+.8, end-.02)])
            if args.extract:
                extract(max(0,start-.45), "-t", str(end-start+.95), "-vn", "-ac","1",
                        "-ar","24000", str(args.out / f"voice-{n:02}-{j:02}-{start:.3f}.wav"))
    info["frames"] = sorted(set(round(t, 4) for t in stamps if 0 <= t < dur))
    if args.extract:
        for t in info["frames"]:
            extract(t,"-vf","scale=640:-2","-frames:v","1","-q:v","2",str(args.out/f"frame-{t:09.4f}.jpg"))
    (args.out / "audit.json").write_text(json.dumps(info, ensure_ascii=False, indent=2))
    print(f"{info['count']} 条字幕 · {len(info['frames'])} 个画面检查点 · {len(info['warnings'])} 项提示")
    print({k:len(v) for k,v in info["terms"].items()})
    if info["errors"]:
        raise ValueError(" / ".join(info["errors"]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("subs", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--term", action="append", default=[])
    p.add_argument("--review", type=Path)
    p.add_argument("--extract", action="store_true", help="Export stills and context WAVs for human review")
    p.add_argument("--baseline", type=Path)
    p.add_argument("--lock", choices=["video","audio"], action="append", default=[])
    args = p.parse_args()
    if bool(args.lock) != bool(args.baseline):
        p.error("Supply --baseline and --lock together")
    try:
        run(args)
    except (ValueError, IndexError, KeyError, OSError, StopIteration, subprocess.CalledProcessError) as err:
        p.error("需要可读取的音视频、字幕和时间信息 " + str(err))
