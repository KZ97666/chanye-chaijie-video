#!/usr/bin/env python3
"""Reusable cinema-grade Foley SFX synthesizer for all 6 new visual styles.

Supports:
  --style factory-3d | editorial-collage | physics-sandbox | exploded-hardware | geo-tactical-map | boardgame-diorama
  --duration <seconds>
  --events <events.json>
    types: boom | whoosh | stamp | chime | click | thud | rip | marker |
           marble_cascade | chip_stack | radar_ping | wood_tap | coin_cascade | chord
  --out <output.wav>
"""
import argparse
import json
import math
import random
import struct
import wave

SR = 44100


def add_buf(dst, t_sec, samples, gain=1.0):
    i0 = int(t_sec * SR)
    for i, s in enumerate(samples):
        idx = i0 + i
        if 0 <= idx < len(dst):
            dst[idx] += s * gain


def synth_whoosh(dur=0.34, f_start=180.0, f_end=1500.0, seed=1):
    rng = random.Random(seed)
    n = int(SR * dur)
    out, lp = [], 0.0
    for i in range(n):
        u = i / n
        env = math.sin(math.pi * u) ** 1.4
        fc = f_start * ((f_end / f_start) ** u)
        alpha = min(0.95, 2 * math.pi * fc / SR)
        lp += alpha * (rng.uniform(-1.0, 1.0) - lp)
        out.append(lp * env * 0.65)
    return out


def synth_boom(dur=0.58, f0=120.0, f1=34.0):
    n = int(SR * dur)
    out, phase = [], 0.0
    for i in range(n):
        u = i / n
        f = f0 * ((f1 / f0) ** (u ** 0.55))
        phase += 2 * math.pi * f / SR
        env = math.exp(-u * 6.5) * (1.0 - math.exp(-u * 90.0))
        out.append((math.sin(phase) + 0.35 * math.sin(phase * 2.0) * math.exp(-u * 14.0)) * env * 0.9)
    return out


def synth_chime(freq=880.0, dur=0.35, shimmer=True):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t, u = i / SR, i / n
        env = math.exp(-u * 7.5) * (1.0 - math.exp(-u * 200.0))
        val = 0.7 * math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(4 * math.pi * freq * t) * math.exp(-u * 10.0)
        if shimmer:
            val += 0.15 * math.sin(2 * math.pi * freq * 3.01 * t) * math.exp(-u * 16.0)
        out.append(val * env * 0.7)
    return out


def synth_click(freq=1500.0, dur=0.045):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t, u = i / SR, i / n
        env = math.exp(-u * 18.0)
        out.append((math.sin(2 * math.pi * freq * t) + 0.5 * math.sin(2 * math.pi * freq * 1.73 * t)) * env * 0.6)
    return out


def synth_thud(freq=135.0, dur=0.18, seed=2):
    rng = random.Random(seed)
    n = int(SR * dur)
    out, lp = [], 0.0
    for i in range(n):
        t, u = i / SR, i / n
        env = math.exp(-u * 12.0)
        lp += 0.12 * (rng.uniform(-1.0, 1.0) - lp)
        out.append((0.75 * math.sin(2 * math.pi * (freq * (1.0 - 0.55 * u)) * t) + 0.5 * lp) * env * 0.85)
    return out


def synth_paper_rip(dur=0.28, seed=3):
    rng = random.Random(seed)
    n = int(SR * dur)
    out, prev = [], 0.0
    for i in range(n):
        u = i / n
        env = (math.sin(math.pi * u) ** 0.7) * (0.65 + 0.35 * math.sin(u * 42.0))
        x = rng.uniform(-1.0, 1.0)
        hp = x - 0.82 * prev
        prev = x
        out.append(hp * env * 0.45)
    return out


def synth_marker(dur=0.34, seed=4):
    rng = random.Random(seed)
    n = int(SR * dur)
    out, lp, prev = [], 0.0, 0.0
    for i in range(n):
        u = i / n
        env = math.sin(math.pi * u) ** 0.8
        lp += 0.25 * (rng.uniform(-1.0, 1.0) - lp)
        bp = lp - 0.7 * prev
        prev = lp
        out.append(bp * env * 0.55)
    return out


def synth_marble_clink(freq=2400.0, dur=0.06):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t, u = i / SR, i / n
        env = math.exp(-u * 14.0)
        val = 0.65 * math.sin(2 * math.pi * freq * t) + 0.35 * math.sin(2 * math.pi * freq * 2.41 * t) * math.exp(-u * 20.0)
        out.append(val * env * 0.48)
    return out


def synth_radar_ping(freq=1240.0, dur=0.45):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t, u = i / SR, i / n
        env = math.exp(-u * 6.5) * (1.0 - math.exp(-u * 140.0))
        out.append((0.8 * math.sin(2 * math.pi * freq * t) + 0.2 * math.sin(4 * math.pi * freq * t)) * env * 0.65)
    return out


def synth_wood_tap(freq=540.0, dur=0.065):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t, u = i / SR, i / n
        env = math.exp(-u * 16.0) * (1.0 - math.exp(-u * 260.0))
        f = freq * (1.0 + 0.25 * math.exp(-u * 18.0))
        val = 0.75 * math.sin(2 * math.pi * f * t) + 0.3 * math.sin(2 * math.pi * f * 2.38 * t) * math.exp(-u * 18.0)
        out.append(val * env * 0.72)
    return out


def synth_coin(freq=2600.0, dur=0.16):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t, u = i / SR, i / n
        env = math.exp(-u * 9.5) * (1.0 - math.exp(-u * 280.0))
        val = 0.6 * math.sin(2 * math.pi * freq * t) + 0.35 * math.sin(2 * math.pi * freq * 1.51 * t) + 0.2 * math.sin(2 * math.pi * freq * 2.13 * t)
        out.append(val * env * 0.55)
    return out


def synth_chord(freqs=(523.25, 659.25, 783.99, 1046.5), dur=1.2):
    n = int(SR * dur)
    out = [0.0] * n
    for f in freqs:
        for i in range(n):
            t, u = i / SR, i / n
            env = math.exp(-u * 3.8) * (1.0 - math.exp(-u * 60.0))
            out[i] += (math.sin(2 * math.pi * f * t) + 0.2 * math.sin(4 * math.pi * f * t)) * env / len(freqs)
    return out


def render_events(events, duration):
    buf = [0.0] * int(SR * duration)
    for idx, ev in enumerate(events):
        t = float(ev["t"])
        kind = ev.get("type", "click")
        gain = float(ev.get("gain", 0.75))
        freq = float(ev.get("freq", 880.0))
        dur = float(ev.get("dur", 0.30))

        if kind == "whoosh":
            add_buf(buf, t, synth_whoosh(dur, seed=100 + idx), gain)
        elif kind == "boom":
            add_buf(buf, t, synth_boom(max(0.45, dur)), gain)
        elif kind == "stamp":
            add_buf(buf, t, synth_thud(135.0, 0.20, seed=200 + idx), gain)
            add_buf(buf, t, synth_boom(0.35, 110.0, 38.0), gain * 0.55)
        elif kind == "chime":
            add_buf(buf, t, synth_chime(freq, dur), gain)
        elif kind == "click":
            add_buf(buf, t, synth_click(freq, 0.045), gain)
        elif kind == "thud":
            add_buf(buf, t, synth_thud(freq if freq < 300 else 130.0, 0.18, seed=300 + idx), gain)
        elif kind == "rip":
            add_buf(buf, t, synth_paper_rip(dur, seed=400 + idx), gain)
        elif kind == "marker":
            add_buf(buf, t, synth_marker(dur, seed=500 + idx), gain)
        elif kind == "radar_ping":
            add_buf(buf, t, synth_radar_ping(freq if freq > 400 else 1240.0, dur), gain)
        elif kind == "wood_tap":
            add_buf(buf, t, synth_wood_tap(freq if freq < 900 else 540.0, 0.065), gain)
        elif kind == "chord":
            add_buf(buf, t, synth_chord(dur=max(0.9, dur)), gain)
        elif kind == "marble_cascade":
            rng = random.Random(2026 + idx)
            count, span = int(ev.get("count", 45)), float(ev.get("span", 3.0))
            for k in range(count):
                mt = t + (k / max(1, count)) * span + rng.uniform(-0.02, 0.02)
                add_buf(buf, mt, synth_marble_clink(rng.uniform(1950, 3400), 0.055), gain * rng.uniform(0.28, 0.55))
        elif kind == "chip_stack":
            count, step = int(ev.get("count", 16)), float(ev.get("step", 0.055))
            for k in range(count):
                add_buf(buf, t + k * step, synth_click(850 + k * 70, 0.04), gain * 0.55)
        elif kind == "coin_cascade":
            count, step = int(ev.get("count", 20)), float(ev.get("step", 0.075))
            for k in range(count):
                add_buf(buf, t + k * step, synth_coin(2200 + k * 55, 0.15), gain * 0.52)
    return buf


def write_wav(path, samples):
    peak = max((abs(x) for x in samples), default=1.0)
    scale = 0.88 / max(peak, 1.0)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        raw = bytearray()
        for x in samples:
            v = int(max(-1.0, min(1.0, x * scale)) * 32767)
            raw += struct.pack("<h", v)
        wf.writeframes(raw)


def main():
    p = argparse.ArgumentParser(description="Synthesize style-matched Foley SFX track")
    p.add_argument("--style", choices=[
        "factory-3d", "editorial-collage", "physics-sandbox",
        "exploded-hardware", "geo-tactical-map", "boardgame-diorama"
    ], default="factory-3d")
    p.add_argument("--duration", type=float, required=True)
    p.add_argument("--events", required=True, help="JSON file of timed SFX events")
    p.add_argument("--out", required=True, help="Output WAV path")
    args = p.parse_args()
    with open(args.events, "r", encoding="utf-8") as f:
        events = json.load(f)
    buf = render_events(events, args.duration)
    write_wav(args.out, buf)
    print(f"Synthesized {len(events)} {args.style} SFX events -> {args.out}")


if __name__ == "__main__":
    main()
