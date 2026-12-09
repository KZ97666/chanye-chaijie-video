#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_video-core/scripts/mix_sfx.py
Universal procedural Foley SFX track synthesizer (24 cinema + playful/RPG SFX)
plus optional BGM looping & 0.25s vacuum-silence carving for short & 3-4 min videos.
"""
import argparse
import json
import math
import os
import random
import struct
import subprocess
import wave

SR = 44100


def add_buf(dst, t_sec, samples, gain=1.0):
    i0 = int(t_sec * SR)
    n = len(dst)
    for i, s in enumerate(samples):
        idx = i0 + i
        if 0 <= idx < n:
            dst[idx] += s * gain


def synth_whoosh(dur=0.34, f_start=180.0, f_end=1500.0, seed=1):
    rng, n, out, lp = random.Random(seed), int(SR * dur), [], 0.0
    for i in range(n):
        u = i / n
        env = math.sin(math.pi * u) ** 1.4
        fc = f_start * ((f_end / f_start) ** u)
        lp += min(0.95, 2 * math.pi * fc / SR) * (rng.uniform(-1.0, 1.0) - lp)
        out.append(lp * env * 0.65)
    return out


def synth_boom(dur=0.58, f0=120.0, f1=34.0):
    n, out, phase = int(SR * dur), [], 0.0
    for i in range(n):
        u = i / n
        phase += 2 * math.pi * (f0 * ((f1 / f0) ** (u ** 0.55))) / SR
        env = math.exp(-u * 6.5) * (1.0 - math.exp(-u * 90.0))
        out.append((math.sin(phase) + 0.35 * math.sin(phase * 2.0) * math.exp(-u * 14.0)) * env * 0.9)
    return out


def synth_chime(freq=880.0, dur=0.38):
    n = int(SR * dur)
    return [
        (0.7 * math.sin(2 * math.pi * freq * (i / SR))
         + 0.25 * math.sin(4 * math.pi * freq * (i / SR)) * math.exp(-(i / n) * 10.0)
         + 0.15 * math.sin(2 * math.pi * freq * 3.01 * (i / SR)) * math.exp(-(i / n) * 16.0))
        * math.exp(-(i / n) * 7.5) * (1.0 - math.exp(-(i / n) * 200.0)) * 0.7
        for i in range(n)
    ]


def synth_click(freq=1500.0, dur=0.045):
    n = int(SR * dur)
    return [
        (math.sin(2 * math.pi * freq * (i / SR)) + 0.5 * math.sin(2 * math.pi * freq * 1.73 * (i / SR)))
        * math.exp(-(i / n) * 18.0) * 0.6
        for i in range(n)
    ]


def synth_thud(freq=135.0, dur=0.18, seed=2):
    rng, n, out, lp = random.Random(seed), int(SR * dur), [], 0.0
    for i in range(n):
        t, u = i / SR, i / n
        lp += 0.12 * (rng.uniform(-1.0, 1.0) - lp)
        out.append((0.75 * math.sin(2 * math.pi * freq * (1.0 - 0.55 * u) * t) + 0.5 * lp) * math.exp(-u * 12.0) * 0.85)
    return out


def synth_paper_rip(dur=0.28, seed=3):
    rng, n, out, prev = random.Random(seed), int(SR * dur), [], 0.0
    for i in range(n):
        u = i / n
        env = (math.sin(math.pi * u) ** 0.7) * (0.65 + 0.35 * math.sin(u * 42.0))
        x = rng.uniform(-1.0, 1.0)
        hp, prev = x - 0.82 * prev, x
        out.append(hp * env * 0.45)
    return out


def synth_marker(dur=0.34, seed=4):
    rng, n, out, lp, prev = random.Random(seed), int(SR * dur), [], 0.0, 0.0
    for i in range(n):
        u = i / n
        lp += 0.25 * (rng.uniform(-1.0, 1.0) - lp)
        bp, prev = lp - 0.7 * prev, lp
        out.append(bp * (math.sin(math.pi * u) ** 0.8) * 0.55)
    return out


def synth_marble_clink(freq=2400.0, dur=0.055):
    n = int(SR * dur)
    return [
        (0.65 * math.sin(2 * math.pi * freq * (i / SR))
         + 0.35 * math.sin(2 * math.pi * freq * 2.41 * (i / SR)) * math.exp(-(i / n) * 20.0))
        * math.exp(-(i / n) * 14.0) * 0.48
        for i in range(n)
    ]


def synth_radar_ping(freq=1240.0, dur=0.45):
    n = int(SR * dur)
    return [
        (0.8 * math.sin(2 * math.pi * freq * (i / SR)) + 0.2 * math.sin(4 * math.pi * freq * (i / SR)))
        * math.exp(-(i / n) * 6.5) * (1.0 - math.exp(-(i / n) * 140.0)) * 0.65
        for i in range(n)
    ]


def synth_wood_tap(freq=540.0, dur=0.065):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t, u = i / SR, i / n
        f = freq * (1.0 + 0.25 * math.exp(-u * 18.0))
        env = math.exp(-u * 16.0) * (1.0 - math.exp(-u * 260.0))
        out.append((0.75 * math.sin(2 * math.pi * f * t) + 0.3 * math.sin(2 * math.pi * f * 2.38 * t) * math.exp(-u * 18.0)) * env * 0.72)
    return out


def synth_coin(freq=2600.0, dur=0.18):
    n = int(SR * dur)
    return [
        (0.6 * math.sin(2 * math.pi * freq * (i / SR))
         + 0.35 * math.sin(2 * math.pi * freq * 1.51 * (i / SR))
         + 0.2 * math.sin(2 * math.pi * freq * 2.13 * (i / SR)))
        * math.exp(-(i / n) * 9.5) * (1.0 - math.exp(-(i / n) * 280.0)) * 0.55
        for i in range(n)
    ]


def synth_chord(freqs=(523.25, 659.25, 783.99, 1046.5), dur=1.1):
    n, out = int(SR * dur), [0.0] * int(SR * dur)
    for f in freqs:
        for i in range(n):
            t, u = i / SR, i / n
            env = math.exp(-u * 3.8) * (1.0 - math.exp(-u * 60.0))
            out[i] += (math.sin(2 * math.pi * f * t) + 0.2 * math.sin(4 * math.pi * f * t)) * env / len(freqs)
    return out


def synth_square_arp(notes, step_dur=0.09):
    out = []
    for f in notes:
        n = int(SR * step_dur)
        for i in range(n):
            u = i / n
            val = 0.45 if math.sin(2 * math.pi * f * (i / SR)) >= 0 else -0.45
            out.append(val * math.exp(-u * 3.2))
    return out


def synth_pop(freq=520.0, dur=0.09):
    n = int(SR * dur)
    return [
        math.sin(2 * math.pi * (freq * (0.65 + 0.8 * (i / n))) * (i / SR))
        * math.sin(math.pi * (i / n)) * 0.65
        for i in range(n)
    ]


def synth_servo_whir(dur=0.65, f0=240.0, f1=620.0):
    n, out, phase = int(SR * dur), [], 0.0
    for i in range(n):
        u = i / n
        f = f0 + (f1 - f0) * (math.sin(math.pi * u) ** 0.85)
        phase += 2 * math.pi * f / SR
        env = math.sin(math.pi * u) ** 1.15
        sig = 0.55 * math.sin(phase) + 0.28 * math.sin(phase * 2.02) + 0.14 * math.sin(phase * 4.0)
        out.append(sig * env * 0.42)
    return out


def synth_metal_latch(dur=0.22):
    n, out = int(SR * dur), []
    for i in range(n):
        t, u = i / SR, i / n
        click1 = (math.sin(2 * math.pi * 1680 * t) + 0.6 * math.sin(2 * math.pi * 3140 * t)) * math.exp(-u * 28.0)
        body = math.sin(2 * math.pi * 240 * (1 - 0.35 * u) * t) * math.exp(-u * 14.0)
        out.append((0.55 * click1 + 0.50 * body) * 0.82)
    return out


def synth_sub_drop(dur=0.95, f0=96.0, f1=32.0):
    n, out, phase = int(SR * dur), [], 0.0
    for i in range(n):
        u = i / n
        phase += 2 * math.pi * (f0 * ((f1 / f0) ** (u ** 0.48))) / SR
        env = math.exp(-u * 4.2) * (1.0 - math.exp(-u * 75.0))
        out.append((0.88 * math.sin(phase) + 0.22 * math.sin(phase * 2.0) * math.exp(-u * 10.0)) * env * 0.92)
    return out


def synth_laser_pulse(dur=0.32, freq=1480.0):
    n, out, phase = int(SR * dur), [], 0.0
    for i in range(n):
        u = i / n
        f = freq * (1.25 - 0.65 * u)
        phase += 2 * math.pi * f / SR
        env = math.exp(-u * 8.0) * (1.0 - math.exp(-u * 160.0))
        out.append((0.65 * math.sin(phase) + 0.3 * math.sin(phase * 2.5)) * env * 0.52)
    return out


def synth_deep_whoosh(dur=0.72, f_start=90.0, f_end=680.0, seed=7):
    rng, n, out, lp = random.Random(seed), int(SR * dur), [], 0.0
    for i in range(n):
        u = i / n
        env = math.sin(math.pi * u) ** 1.35
        fc = f_start * ((f_end / f_start) ** (math.sin(math.pi * u * 0.85)))
        lp += min(0.92, 2 * math.pi * fc / SR) * (rng.uniform(-1.0, 1.0) - lp)
        sub = 0.28 * math.sin(2 * math.pi * (55.0 + 30.0 * math.sin(math.pi * u)) * (i / SR))
        out.append((lp * 0.72 + sub) * env * 0.72)
    return out


def render_events(events, duration):
    buf = [0.0] * int(SR * max(1.0, duration))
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
        elif kind in ("chime", "ding"):
            add_buf(buf, t, synth_chime(freq, max(0.35, dur)), gain)
        elif kind == "click":
            add_buf(buf, t, synth_click(freq, 0.045), gain)
        elif kind == "type":
            for k in range(3):
                add_buf(buf, t + k * 0.085, synth_click(1900 + k * 140, 0.04), gain * 0.7)
        elif kind in ("thud", "hit"):
            add_buf(buf, t, synth_thud(freq if freq < 300 else 135.0, 0.20, seed=300 + idx), gain)
        elif kind in ("rip", "page_flip"):
            add_buf(buf, t, synth_paper_rip(dur, seed=400 + idx), gain)
        elif kind in ("marker", "scribble"):
            add_buf(buf, t, synth_marker(dur, seed=500 + idx), gain)
        elif kind == "radar_ping":
            add_buf(buf, t, synth_radar_ping(freq if freq > 400 else 1240.0, dur), gain)
        elif kind == "wood_tap":
            add_buf(buf, t, synth_wood_tap(freq if freq < 900 else 540.0, 0.065), gain)
        elif kind == "chord":
            add_buf(buf, t, synth_chord(dur=max(0.9, dur)), gain)
        elif kind == "pop":
            add_buf(buf, t, synth_pop(540.0, 0.09), gain)
        elif kind == "select":
            add_buf(buf, t, synth_square_arp([660, 880], 0.045), gain * 0.7)
        elif kind == "levelup":
            add_buf(buf, t, synth_square_arp([523.25, 659.25, 783.99, 1046.5], 0.095), gain * 0.7)
        elif kind == "save":
            add_buf(buf, t, synth_square_arp([440, 554.37, 659.25, 880], 0.11), gain * 0.65)
        elif kind == "freeze":
            add_buf(buf, t, synth_whoosh(0.32, 1600.0, 320.0, seed=600 + idx), gain)
        elif kind == "coin":
            add_buf(buf, t, synth_coin(2200.0, 0.22), gain)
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
        elif kind == "servo_whir":
            add_buf(buf, t, synth_servo_whir(max(0.45, dur)), gain)
        elif kind == "metal_latch":
            add_buf(buf, t, synth_metal_latch(0.22), gain)
        elif kind == "sub_drop":
            add_buf(buf, t, synth_sub_drop(max(0.75, dur)), gain)
        elif kind == "laser_pulse":
            add_buf(buf, t, synth_laser_pulse(dur, freq if freq > 500 else 1480.0), gain)
        elif kind == "deep_whoosh":
            add_buf(buf, t, synth_deep_whoosh(max(0.55, dur), seed=700 + idx), gain)
    return buf


def write_wav(path, samples):
    peak = max((abs(x) for x in samples), default=1.0)
    scale = 0.88 / max(peak, 1.0)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        raw = bytearray()
        for x in samples:
            v = int(max(-1.0, min(1.0, x * scale)) * 32767)
            raw += struct.pack("<hh", v, v)
        wf.writeframes(raw)


def prepare_bgm(bgm_in: str, bgm_out: str, duration: float, vacuums: list, vac_dur: float, vocal_carve: bool = False, start_sec: float = 0.0):
    filters = []
    if vocal_carve:
        # Normalize quiet ambient BGM to -14 LUFS first, then carve 2.4kHz so voice stays crystal-clear
        filters.append("loudnorm=I=-14:TP=-1.5:LRA=11")
        filters.append("equalizer=f=2400:width_type=q:width=1.1:g=-2.5")
    filters += [f"afade=t=in:st=0:d=0.35", f"afade=t=out:st={max(0.0, duration - 0.65):.2f}:d=0.60"]
    for vt in vacuums:
        s = max(0.0, vt - vac_dur)
        e = vt
        filters.append(f"volume=enable='between(t,{s:.3f},{e:.3f})':volume=0.02")
    cmd = ["ffmpeg", "-y", "-stream_loop", "-1"]
    if start_sec > 0.0:
        cmd += ["-ss", f"{start_sec:.2f}"]
    cmd += [
        "-i", bgm_in,
        "-t", f"{duration:.2f}", "-af", ",".join(filters),
        "-ar", "44100", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "160k", bgm_out
    ]
    subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"OK: BGM prepared ({duration:.2f}s, {len(vacuums)} vacuum dips) -> {bgm_out}")


def main():
    ap = argparse.ArgumentParser(description="Synthesize single consolidated SFX WAV + optional ducked BGM")
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--events", help="JSON file of timed SFX events")
    ap.add_argument("--out", help="Output consolidated SFX WAV path")
    ap.add_argument("--bgm-in", help="Source BGM MP3 to loop/trim and carve vacuum dips")
    ap.add_argument("--bgm-out", help="Output prepared BGM MP3")
    ap.add_argument("--vacuums", default="", help="Comma-separated timestamps (sec) for 0.25s pre-climax BGM silence")
    ap.add_argument("--vacuum-dur", type=float, default=0.25)
    ap.add_argument("--vocal-carve", action="store_true", help="Gently carve 2.4kHz on BGM for airy human podcast voice")
    ap.add_argument("--bgm-start", type=float, default=0.0, help="Start offset (sec) in source BGM to skip quiet intro")
    args = ap.parse_args()

    if args.events and args.out:
        events = json.load(open(args.events, encoding="utf-8"))
        buf = render_events(events, args.duration)
        write_wav(args.out, buf)
        print(f"OK: {len(events)} SFX events -> {args.out}")

    if args.bgm_in and args.bgm_out:
        vacs = [float(x) for x in args.vacuums.split(",") if x.strip()]
        prepare_bgm(args.bgm_in, args.bgm_out, args.duration, vacs, args.vacuum_dur, vocal_carve=args.vocal_carve, start_sec=args.bgm_start)


if __name__ == "__main__":
    main()
