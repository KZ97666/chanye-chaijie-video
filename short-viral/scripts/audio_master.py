#!/usr/bin/env python3
"""
Generate dark A-minor contemplative BGM (or prepare custom BGM) + 3 restrained micro-SFX (whoosh, ding, click).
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
        s = max(-32767, min(32767, int(v * 32767)))
        buf += struct.pack("<hh", s, s)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(buf)

def make_sfx(sfx_dir: str):
    os.makedirs(sfx_dir, exist_ok=True)
    rng = random.Random(42)
    # whoosh (0.35s)
    w = [(0.14 * math.sin(2 * math.pi * (220 + 680 * (i / (SR * 0.35))) * (i / SR)) + 0.08 * (rng.random() * 2 - 1)) * (math.sin(math.pi * (i / (SR * 0.35))) ** 1.6) for i in range(int(SR * 0.35))]
    write_wav(os.path.join(sfx_dir, "whoosh.wav"), w)
    # ding (0.55s)
    d = [(0.28 * math.sin(2 * math.pi * 880.0 * (i / SR)) + 0.14 * math.sin(2 * math.pi * 1318.5 * (i / SR))) * min(1.0, (i / SR) / 0.008) * math.exp(-(i / SR) * 7.5) for i in range(int(SR * 0.55))]
    write_wav(os.path.join(sfx_dir, "ding.wav"), d)
    # click (0.08s)
    c = [0.25 * math.sin(2 * math.pi * 1600.0 * (i / SR)) * math.exp(-(i / SR) * 85.0) for i in range(int(SR * 0.08))]
    write_wav(os.path.join(sfx_dir, "click.wav"), c)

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
    print(f"OK: BGM ({args.duration}s) + 3 SFX generated.")

if __name__ == "__main__":
    main()
