#!/usr/bin/env python3
"""
Generate dark A-minor contemplative BGM + 7 cinematic Foley micro-SFX:
whoosh, ding, click, boom, stamp, marker, type.
"""
import argparse
import math
import os
import random
import struct
import subprocess
import wave

SR = 44100

def write_wav(path, samples):
    buf = bytearray()
    for v in samples:
        s = max(-32767, min(32767, int(max(-1.0, min(1.0, v)) * 32767)))
        buf += struct.pack("<hh", s, s)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(buf)

def make_sfx(sfx_dir: str):
    os.makedirs(sfx_dir, exist_ok=True)
    rng = random.Random(42)
    # 1. whoosh (0.35s)
    w = [(0.14 * math.sin(2 * math.pi * (220 + 680 * (i / (SR * 0.35))) * (i / SR)) + 0.08 * (rng.random() * 2 - 1)) * (math.sin(math.pi * (i / (SR * 0.35))) ** 1.6) for i in range(int(SR * 0.35))]
    write_wav(os.path.join(sfx_dir, "whoosh.wav"), w)
    # 2. ding (0.55s)
    d = [(0.28 * math.sin(2 * math.pi * 880.0 * (i / SR)) + 0.14 * math.sin(2 * math.pi * 1318.5 * (i / SR))) * min(1.0, (i / SR) / 0.008) * math.exp(-(i / SR) * 7.5) for i in range(int(SR * 0.55))]
    write_wav(os.path.join(sfx_dir, "ding.wav"), d)
    # 3. click (0.08s)
    c = [0.25 * math.sin(2 * math.pi * 1600.0 * (i / SR)) * math.exp(-(i / SR) * 85.0) for i in range(int(SR * 0.08))]
    write_wav(os.path.join(sfx_dir, "click.wav"), c)
    # 4. boom (0.75s): cinematic sub-bass drop + crisp punch
    boom = []
    phase = 0.0
    for i in range(int(SR * 0.75)):
        t = i / SR
        freq = 125.0 * math.exp(-t * 6.5) + 38.0
        phase += 2 * math.pi * freq / SR
        env = min(1.0, t / 0.008) * math.exp(-t * 4.2)
        punch = math.sin(2 * math.pi * 680.0 * t) * math.exp(-t * 55.0) * 0.35
        boom.append((math.sin(phase) * 0.82 + punch) * env)
    write_wav(os.path.join(sfx_dir, "boom.wav"), boom)
    # 5. stamp (0.28s): heavy physical ink stamp slam + woody thud
    rng_st = random.Random(42)
    stamp = []
    lp = 0.0
    for i in range(int(SR * 0.28)):
        t = i / SR
        thud = math.sin(2 * math.pi * (145.0 * math.exp(-t * 14.0) + 52.0) * t) * math.exp(-t * 18.0)
        lp = lp * 0.65 + (rng_st.uniform(-1.0, 1.0)) * 0.35
        slap = lp * math.exp(-t * 36.0) * 0.85
        stamp.append((thud * 0.75 + slap * 0.65) * min(1.0, t / 0.003))
    write_wav(os.path.join(sfx_dir, "stamp.wav"), stamp)
    # 6. marker (0.48s): felt-tip highlighter swipe on warm paper
    rng_mk = random.Random(99)
    marker = []
    bp1, bp2 = 0.0, 0.0
    for i in range(int(SR * 0.48)):
        t = i / SR
        noise = rng_mk.uniform(-1.0, 1.0)
        bp1 = bp1 * 0.82 + noise * 0.18
        bp2 = bp2 * 0.45 + (noise - bp1) * 0.55
        env = math.sin(math.pi * min(1.0, t / 0.48)) ** 0.7
        squeak = math.sin(2 * math.pi * (1750.0 + 220.0 * math.sin(2 * math.pi * 6.0 * t)) * t) * 0.07
        marker.append((bp2 * 0.55 + squeak) * env * 0.75)
    write_wav(os.path.join(sfx_dir, "marker.wav"), marker)
    # 7. type (0.32s): 3 rapid mechanical ledger ticks
    rng_tp = random.Random(7)
    n_tp = int(SR * 0.32)
    type_s = [0.0] * n_tp
    for off_t in (0.0, 0.09, 0.18):
        start = int(off_t * SR)
        for j in range(int(0.05 * SR)):
            if start + j < n_tp:
                t = j / SR
                tick = (
                    math.sin(2 * math.pi * 2400.0 * t) * 0.38
                    + math.sin(2 * math.pi * 920.0 * t) * 0.32
                    + rng_tp.uniform(-1.0, 1.0) * 0.35
                ) * math.exp(-t * 85.0)
                type_s[start + j] += tick * 0.75
    write_wav(os.path.join(sfx_dir, "type.wav"), type_s)

def make_bgm(out_mp3: str, duration: int):
    chords = [
        [110.00, 164.81, 220.00, 261.63],  # Am
        [87.31,  130.81, 174.61, 220.00],  # F
        [130.81, 196.00, 261.63, 329.63],  # C
        [98.00,  146.83, 196.00, 246.94],  # G
    ]
    loop_dur = 32.0
    n_samples = int(SR * loop_dur)
    frames = bytearray()
    for i in range(n_samples):
        t = i / SR
        c_idx = int(t // 8.0) % 4
        lt = t % 8.0
        env = min(1.0, lt / 1.2) * min(1.0, (8.0 - lt) / 1.2)
        lfo = 0.88 + 0.12 * math.sin(2.0 * math.pi * 0.08 * t)
        pad = sum((0.28 if j == 0 else 0.18) * (math.sin(2 * math.pi * f * t) + 0.35 * math.sin(2 * math.pi * (f * 1.003) * t)) for j, f in enumerate(chords[c_idx]))
        tp = t % 1.5
        tick = 0.05 * math.exp(-tp * 65.0) * math.sin(2.0 * math.pi * 1200.0 * tp)
        val = (pad * env * lfo * 0.28 + tick) * 0.36
        s = max(-32767, min(32767, int(val * 32767)))
        frames += struct.pack("<hh", s, s)
    tmp_wav = out_mp3 + ".loop.wav"
    with wave.open(tmp_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(frames)
    loops = max(1, int(math.ceil(duration / loop_dur)))
    subprocess.check_call([
        "ffmpeg", "-y", "-stream_loop", str(loops), "-i", tmp_wav,
        "-t", str(duration), "-af", f"lowpass=f=850,afade=t=in:st=0:d=1.5,afade=t=out:st={max(0, duration-4)}:d=4",
        "-c:a", "libmp3lame", "-b:a", "128k", out_mp3
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(tmp_wav)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bgm", required=True, help="Output BGM MP3 path")
    ap.add_argument("--sfx-dir", required=True, help="Output SFX directory")
    ap.add_argument("--duration", type=int, default=260)
    args = ap.parse_args()
    make_sfx(args.sfx_dir)
    make_bgm(args.bgm, args.duration)
    print(f"OK: BGM ({args.duration}s) + 7 Foley SFX generated.")

if __name__ == "__main__":
    main()
