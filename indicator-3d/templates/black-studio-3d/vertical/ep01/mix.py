import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, subprocess as sp, scipy.signal as sig, scipy.io.wavfile as wav, json

sr = 48000


def idx(t):
    return round(t * sr)


def load(f, lim=110):
    r = sp.check_output(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-i",
            f,
            "-t",
            str(lim),
            "-ac",
            "2",
            "-ar",
            str(sr),
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()


def fade(x, a, b):
    n = idx(a)
    x[:n] *= np.linspace(0, 1, n)[:, None]
    n = idx(b)
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x


def add(bus, t, s, g=1):
    a = idx(t)
    b = min(len(bus), a + len(s))
    bus[a:b] += s[: b - a] * g


def norm(x, dB):
    k = x[: len(x) // 4800 * 4800].reshape(-1, 9600)
    rms = np.sqrt(np.mean(k**2, axis=1))
    return x * (10 ** (dB / 20) / np.percentile(rms, 90))


from timeline import sound, edits, N, now

dur = N / 24
voice = np.zeros((N * 2000, 2), "f")
music = voice.copy()
fx = voice.copy()


def piece(k, a, b):
    if not k:
        return np.zeros((idx(b), 2), "f")
    x = load("audio/" + k + ".mp3")[idx(a) : None if b is None else idx(b)]
    if k == "fixshape":
        x *= 0.96
    return fade(x, 0.005, 0.015)


for k, (offset, d) in sound.items():
    x = np.concatenate([piece(*row) for row in edits.get(k, [(k, 0, None)])])
    print(k, round(len(x) / sr, 3), round(np.sqrt(np.mean(x * x)), 4), round(np.max(abs(x)), 3))
    # reduce only the breaths that fall inside the long breaks
    for t0, t1, level in {
        "red": [(8.00, 8.35, 0.46), (12.36, 12.67, 0.36), (22.10, 22.45, 0.48)],
        "week": [(0.95, 1.90, 0.47), (8.07, 8.69, 0.55)],
        "green": [(4.91, 5.25, 0.62)],
        "wick": [(1.18, 1.53, 0.61), (16.47, 16.91, 0.54)],
        "paths": [(2.70, 2.95, 0.49), (6.82, 7.11, 0.47), (13.20, 13.50, 0.49)],
        "merge": [(1.62, 2.1, 0.56)],
    }.get(k, []):
        a, b = idx(t0), idx(t1)
        x[a:b] *= np.interp(np.arange(a, b), [a, a + 2000, b - 2000, b], [1, level, level, 1])[
            :, None
        ]
    add(voice, offset, x, 1.0 if k in ["week", "merge", "end"] else 0.926)
# three music movements, with the original tempo preserved
for i, t, a, b, level in [
    (1, 0, 9.25, 76.4, -32.6),
    (2, 64.4, 15.2, 110.5, -32.5),
    (1, 157.35, 110.3, 211.76, -33.1),
]:
    x = load(f"bg{i}.mp3", b + 0.2)[idx(a) : idx(b)]
    x = norm(x, level)
    x = sig.sosfilt(
        sig.butter(2, [47, 7000], fs=sr, btype="bandpass", output="sos"), x, axis=0
    ).astype("f")
    add(music, t, fade(x, 1.38, 1.91 if t > 150 else 2.45))
for ta, tb, depth in [
    (0, 3.8, 0.59),
    (12.4, 14.18, 0.44),
    (19.15, 21.57, 0.34),
    (43.63, 48.76, 0.31),
    (54.41, 59.4, 0.74),
    (105.49, 109.3, 0.57),
    (126.19, 128.20, 0.63),
    (151.72, 154.26, 0.4),
    (199.68, 203.15, 0.42),
    (209.3, 212.99, 0.64),
    (238.51, 241.7, 0.76),
    (244.1, 245.81, 0.59),
    (253.41, 255.7, 0.32),
]:
    a = idx(max(0, ta - 0.3))
    b = idx(tb + 0.37)
    music[a:b] *= np.interp(
        np.arange(a, b), [a, idx(ta), idx(tb), b], [1, 1 - depth, 1 - depth, 1]
    )[:, None]


def beat(*rows):
    return [now(seq, t) for seq, ts in rows for t in ts]


for name, times, s, length, peak, pre in [
    (
        "metal_latch",
        beat(
            ("red", [1.91, 7.77, 14.43, 19.60]),
            ("green", [36.27, 46.19]),
            ("quiz", [52.11, 58.77]),
            ("rope", [78.93, 87.93, 96.43]),
            ("wick", [112.76, 122.78, 131.08]),
            ("paths", [126.5, 134.12]),
            ("shapes", [160.53, 180.07]),
            ("week", [2.7, 8.87, 17.58, 26.45, 30.18]),
            ("end", [242.73, 250.53, 265.12]),
        ),
        0.13,
        0.46,
        -23.9,
        0.069,
    ),
    (
        "metal_latch",
        beat(
            ("red", [3.25, 9.78, 17.92, 21.92]),
            ("green", [39.99]),
            ("quiz", [61.97]),
            ("rope", [82.66, 90.92]),
            ("wick", [114.77, 128.54]),
            ("paths", [128.22, 131.49]),
            ("shapes", [162.51, 183.65]),
            ("week", [10.43, 19.68, 27.76]),
            ("end", [244.73, 254.05]),
        ),
        1.56,
        0.54,
        -24.3,
        0.066,
    ),
    (
        "deep_boom",
        beat(
            ("red", [24.1]),
            ("rope", [68.61]),
            ("wick", [132.79]),
            ("week", [6.52]),
            ("end", [239.45, 254.55]),
        ),
        0.24,
        2.32,
        -22,
        0.43,
    ),
    ("gear_ratchet", beat(("rope", [69.07, 73.04, 81.29, 85.32, 89.41])), 0, 0.7, -24, 0.03),
    ("gear_ratchet", beat(("rope", [71.32, 75.2, 86.51])), 0.27, 0.39, -26, 0.01),
    (
        "blade_slide",
        beat(
            ("red", [4.53]),
            ("green", [32.86]),
            ("rope", [64.78]),
            ("wick", [116.91]),
            ("paths", [143.5]),
            ("week", [15.28, 28.44]),
            ("end", [260.88]),
        ),
        0.36,
        0.74,
        -26,
        0.07,
    ),
    (
        "blade_slide",
        beat(
            ("red", [16.47]),
            ("green", [38.94]),
            ("rope", [93.57]),
            ("wick", [124.39]),
            ("shapes", [152.66]),
            ("week", [4.94]),
            ("end", [245.97]),
        ),
        2.42,
        0.77,
        -27,
        0.08,
    ),
    ("heavy_slam", beat(("quiz", [62.83]), ("week", [30.17])), 0.01, 0.71, -28, 0.103),
    (
        "whoosh_air",
        beat(("green", [44.95]), ("paths", [124.55]), ("week", [0.16])),
        0,
        0.4,
        -29,
        0.08,
    ),
]:
    x = load("fx/" + name + ".mp3")[idx(s) : idx(s + length)]
    x = sig.sosfilt(
        sig.butter(
            2, 5000 if name != "gear_ratchet" else 3700, fs=sr, btype="lowpass", output="sos"
        ),
        x,
        axis=0,
    )
    x = fade(x, 0.006, 0.15)
    x *= 10 ** (peak / 20) / np.max(abs(x))
    for i, t in enumerate(times):
        add(fx, t - pre, x, [1, 0.85, 0.77, 0.94][i % 4])


def save(n, x):
    wav.write(n + ".wav", sr, np.clip(x, -1, 1).astype("f"))


save("voice", voice)
save("mix", voice + music * 0.907 + fx * 0.96)
print(np.max(abs(voice)), np.max(abs(music)), np.max(abs(fx)))
