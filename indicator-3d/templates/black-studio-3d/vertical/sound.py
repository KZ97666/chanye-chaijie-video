"""Assemble original-speed dialogue, music and physical cues. Make an isolated cut."""

from common import *
import subprocess as sp
import numpy as np
import scipy.io.wavfile as wav
from scipy import signal

SR = 48000


def index(t):
    return round(t * SR)


def decode(p):
    return (
        np.frombuffer(
            sp.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    str(p),
                    "-ar",
                    str(SR),
                    "-ac",
                    "2",
                    "-f",
                    "f32le",
                    "-",
                ]
            ),
            np.float32,
        )
        .reshape(-1, 2)
        .copy()
    )


def place(bus, t, x):
    start = index(t)
    require(start >= 0 and start + len(x) <= len(bus) + 1, "音轨越界，请核对起止时间")
    bus[start : start + len(x)] += x[: len(bus) - start]


def level(x, target):
    require(len(x) > 0 and -60 <= target <= -6, "空素材或混音音量超出范围")
    peak = np.max(abs(x))
    require(peak > 0, "空白音轨")
    return x * (10 ** (target / 20) / peak)


def mix(root, plan, dest):
    voice = np.zeros((plan["frames"] * 2000, 2), "f")
    music = np.zeros_like(voice)
    foley = np.zeros_like(voice)
    for shot in plan["shots"]:
        place(voice, shot["start"], decode(root / shot["file"]))
    for event in plan["sounds"]:
        name = event["file"]
        require(Path(name).name == name and event["source"].strip(), "需记录声音来源和许可范围")
        start = event["start"]
        offset = event.get("offset", 0)
        require(offset >= 0 and event["length"] > 0, "音效入点或时长有误")
        x = decode(root / "sound" / name)[index(offset) : index(offset + event["length"])]
        require(len(x) + 1 >= index(event["length"]), "素材偏短 " + name)
        bg = event["kind"] == "music"
        require(bg or event["kind"] == "foley", name)
        if bg:
            x = signal.sosfilt(
                signal.butter(2, [47, 7000], fs=SR, btype="bandpass", output="sos"), x, axis=0
            )
        n = min(index(1.4 if bg else 0.006), len(x) // 2)
        m = min(index(1.8 if bg else 0.12), len(x) // 2)
        require(n and m, "素材过短")
        x[:n] *= np.linspace(0, 1, n)[:, None]
        x[-m:] *= np.linspace(1, 0, m)[:, None]
        place(music if bg else foley, start, level(x, event["peak_db"]))
    for a, b in plan["duck"]:
        start, end = index(a), index(b)
        require(0 <= start < end <= len(music), "音乐闪避区间错误")
        music[start:end] *= (1 - 0.77 * np.hanning(end - start))[:, None]
    for k, x in [
        ("voice", voice),
        ("music", music),
        ("foley", foley),
        ("mix", voice + music + foley),
    ]:
        wav.write(dest / (k + ".wav"), SR, x.astype("f"))


def master(cover, cut):
    import re

    for f in ("cover.png", "head.mp4"):
        (cut / f).write_bytes((cover / f).read_bytes())
    (cut / "seq").write_text("file 'head.mp4'\nfile 'body.mp4'\n")
    measure = sp.run(
        [
            "ffmpeg",
            "-nostats",
            "-hide_banner",
            "-i",
            "mix.wav",
            "-af",
            "loudnorm=I=-15.5:TP=-2:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        cwd=cut,
        stderr=sp.PIPE,
        text=True,
        check=True,
    )
    stats = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', measure.stderr)[0])
    filt = "loudnorm=I=-15.5:TP=-2:LRA=11:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset},aresample=48000,alimiter=limit=0.80:level=false:latency=true".format(
        **stats
    )
    sp.run(
        [
            "ffmpeg",
            "-n",
            "-v",
            "error",
            "-f",
            "concat",
            "-i",
            "seq",
            "-i",
            "mix.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-af",
            filt,
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            "final.mp4",
        ],
        cwd=cut,
        check=True,
    )
