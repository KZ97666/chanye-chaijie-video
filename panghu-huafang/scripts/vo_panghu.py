#!/usr/bin/env python3
"""
胖虎的花房 · 豆包 Seed-TTS 2.0 真人口语女声合成脚本
默认音色: zh_female_xiaohe_uranus_bigtts (小何 2.0, speech_rate=8, -15 LUFS)
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.request
import uuid

DEFAULT_SPEAKER = "zh_female_xiaohe_uranus_bigtts"
DEFAULT_CONTEXT = "像真实的短视频女博主面对面跟朋友聊干货，语速轻快自然、干脆利落，有真实停顿和口语感，绝对不要朗诵腔、不要端着"

def load_api_key() -> str:
    key = os.environ.get("DOUBAO_API_KEY", "").strip()
    if key:
        return key
    conf = os.path.expanduser("~/.config/vo/doubao.env")
    if os.path.exists(conf):
        for line in open(conf, encoding="utf-8"):
            line = line.strip()
            if line.startswith("DOUBAO_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("Missing DOUBAO_API_KEY in env or ~/.config/vo/doubao.env")

def synthesize(text: str, out_mp3: str, out_json: str, speaker: str, rate: int, lufs: float):
    key = load_api_key()
    raw_mp3 = out_mp3 + ".raw.mp3"
    hdr = {
        "Content-Type": "application/json",
        "X-Api-Resource-Id": "seed-tts-2.0",
        "X-Api-Request-Id": str(uuid.uuid4()),
        "X-Api-Key": key,
    }
    payload = {
        "req_params": {
            "text": text,
            "speaker": speaker,
            "audio_params": {
                "format": "mp3",
                "sample_rate": 24000,
                "speech_rate": rate,
                "enable_subtitle": True,
            },
            "context_texts": [DEFAULT_CONTEXT],
        }
    }
    req = urllib.request.Request(
        "https://openspeech.bytedance.com/api/v3/tts/unidirectional",
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers=hdr,
    )
    audio = bytearray()
    words = []
    with urllib.request.urlopen(req, timeout=180) as r:
        for raw in r:
            raw = raw.strip()
            if not raw:
                continue
            obj = json.loads(raw)
            code = obj.get("code")
            if code not in (0, 20000000, None):
                sys.exit(f"Doubao TTS error {code}: {obj.get('message')}")
            if obj.get("data"):
                audio.extend(base64.b64decode(obj["data"]))
            sen = obj.get("sentence") or {}
            for w in (sen.get("words") or []):
                words.append({
                    "word": w.get("word", ""),
                    "start": round(float(w.get("startTime", 0)), 3),
                    "end": round(float(w.get("endTime", 0)), 3),
                })
            if code == 20000000:
                break

    if not audio:
        sys.exit("Doubao TTS returned empty audio.")
    with open(raw_mp3, "wb") as f:
        f.write(bytes(audio))

    subprocess.check_call([
        "ffmpeg", "-y", "-i", raw_mp3,
        "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=9,highpass=f=70",
        "-ar", "44100", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", out_mp3
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(raw_mp3)

    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", out_mp3
    ]).decode().strip())

    if out_json:
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump({"speaker": speaker, "duration": round(dur, 3), "words": words}, f, ensure_ascii=False, indent=2)
    print(f"OK: {out_mp3} ({dur:.2f}s, {len(words)} char timestamps, speaker={speaker})")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("txt", help="Input text file")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--json", default="")
    ap.add_argument("--speaker", default=DEFAULT_SPEAKER)
    ap.add_argument("--rate", type=int, default=3)
    ap.add_argument("--lufs", type=float, default=-15.0)
    args = ap.parse_args()
    synthesize(open(args.txt, encoding="utf-8").read().strip(), args.out, args.json, args.speaker, args.rate, args.lufs)
