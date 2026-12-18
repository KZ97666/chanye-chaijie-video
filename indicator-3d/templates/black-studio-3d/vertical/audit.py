"""Decode the actual export. Technical success never implies editorial acceptance."""

from common import *
import struct, subprocess as sp


def run(*cmd):
    return sp.check_output(list(map(str, cmd)), stderr=sp.STDOUT).decode()


def probe(path):
    return json.loads(run("ffprobe", "-v", "error", "-show_streams", "-of", "json", path))[
        "streams"
    ]


def faststart(path):
    with open(path, "rb") as f:
        while True:
            raw = f.read(8)
            if len(raw) < 8:
                return False
            size, typ = struct.unpack(">I4s", raw)
            if typ == b"moov":
                return True
            if typ == b"mdat":
                return False
            if size == 1:
                size = struct.unpack(">Q", f.read(8))[0]
                f.seek(-8, 1)
            if size < 8:
                return False
            f.seek(size - 8, 1)


def hashes(path, count=13):
    return [
        l.split(",")[-1].strip()
        for l in run(
            "ffmpeg",
            "-v",
            "error",
            "-i",
            path,
            "-frames:v",
            count,
            "-an",
            "-pix_fmt",
            "yuv420p",
            "-f",
            "framemd5",
            "-",
        ).splitlines()
        if not l.startswith("#")
    ]


def inspect(mp4, srt, png, plan, head=None, pin=None):
    n = plan["frames"]
    duration = n / FPS
    check_cues(plan["cues"], duration)
    require(srt.read_bytes() == subtitles(plan["cues"]), "SRT 与时间轴不一致")
    poster = probe(png)[0]
    require((poster["width"], poster["height"]) == (1080, 1440), "主页封面尺寸错误")
    tracks = probe(mp4)
    require(len(tracks) == 2, "需各一条音视频轨")
    v, a = sorted(tracks, key=lambda x: x["codec_type"], reverse=True)
    require(
        (
            v["codec_name"],
            v["width"],
            v["height"],
            v["pix_fmt"],
            v["avg_frame_rate"],
            int(v["nb_frames"]),
        )
        == ("h264", 1080, 1920, "yuv420p", "24/1", n),
        "视频格式或帧数不符",
    )
    require(
        a["codec_name"] == "aac" and a["sample_rate"] == "48000" and a["channels"] == 2,
        "音轨格式不符",
    )
    require(
        all(
            abs(float(x["duration"]) - duration) < 1 / FPS and abs(float(x["start_time"])) < 1 / FPS
            for x in tracks
        ),
        "音画时长或起点错位",
    )
    require(faststart(mp4), "缺少 faststart")
    header = hashes(mp4)
    require(len(header) == 13 and header[-1] != header[-2], "第 13 帧应进入正文")
    if pin:
        require(
            all(digest(x) == pin[k] for k, x in [("mp4", mp4), ("srt", srt), ("png", png)]),
            "文件与认可版不同",
        )
        require(header == pin["first"], "前 13 帧与认可版不同")
    else:
        require(head and hashes(head) == header[:12], "内置封面必须与 12 帧认可片头吻合")
    log = run(
        "ffmpeg",
        "-nostats",
        "-hide_banner",
        "-xerror",
        "-i",
        mp4,
        "-vf",
        "blackdetect=d=0.15:pix_th=0.015:pic_th=0.99,freezedetect=n=-55dB:d=4",
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    )
    report = log.rsplit("Summary:", 1)[-1]
    lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", report)[1])
    peak = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", report)[1])
    require(abs(lufs + 15.5) <= 0.201 and peak <= -1.3, f"响度或真峰超出目标 {lufs} / {peak}")
    require("black_start:" not in log, "检测到黑场")
    return dict(
        frames=n,
        seconds=duration,
        lufs=lufs,
        peak=peak,
        subtitles=len(plan["cues"]),
        review_holds=re.findall(r"freeze_start: ([\d.]+)", log),
        mp4=digest(mp4),
        cover=digest(png),
        srt=digest(srt),
        manual="待人工逐项复核",
    )


def evidence(mp4, plan, out):
    out.mkdir(parents=True, exist_ok=False)
    ts = {0, 11, 12, plan["frames"] - 1}
    for a, b, w in plan["cues"]:
        ts.add(min(plan["frames"] - 1, round((a + b) * FPS / 2)))
    for event in plan.get("labels", []):
        first, stop = (math.ceil(event[k] * FPS) for k in ("start", "stop"))
        ts.update(
            i
            for i in (first - 1, first, (first + stop - 1) // 2, stop - 1, stop)
            if 0 <= i < plan["frames"]
        )
    run("ffmpeg", "-v", "error", "-i", mp4, "-vn", "-ac", "1", "-ar", "48000", out / "mono.wav")
    expr = "+".join(f"eq(n\\,{n})" for n in sorted(ts))
    run(
        "ffmpeg",
        "-v",
        "error",
        "-i",
        mp4,
        "-vf",
        "select=" + expr,
        "-vsync",
        "0",
        "-start_number",
        "0",
        out / "%04d.png",
    )
    require(len(list(out.glob("*.png"))) == len(ts), "抽帧数量不符")
    write(out / "frames.json", {f"{i:04d}.png": n for i, n in enumerate(sorted(ts))})
