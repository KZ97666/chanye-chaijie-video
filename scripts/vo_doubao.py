#!/usr/bin/env python3
"""
Doubao Seed-TTS 2.0 Voiceover Synthesizer + Character-Level Timestamp Extractor
Reads DOUBAO_API_KEY from ~/.config/vo/doubao.env (or env var).
Default locked voice: zh_male_yuanboxiaoshu_uranus_bigtts (渊博小叔 2.0, speech_rate=25, atempo=1.08, -15 LUFS).
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.request
import uuid

DEFAULT_SPEAKER = "zh_male_yuanboxiaoshu_uranus_bigtts"
DEFAULT_CONTEXT = "用干脆利落的财经产业解说语气，像给懂行的朋友拆账，节奏紧凑，句间停顿短，不要播音腔"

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
    sys.exit("Missing DOUBAO_API_KEY. Set env var or write DOUBAO_API_KEY=... to ~/.config/vo/doubao.env")

def synthesize(text: str, out_mp3: str, out_json: str, speaker: str, rate: int, tempo: float, lufs: float):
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
                st = float(w.get("startTime", 0)) / tempo
                ed = float(w.get("endTime", 0)) / tempo
                words.append({"word": w.get("word", ""), "start": round(st, 3), "end": round(ed, 3)})
            if code == 20000000:
                break

    if not audio:
        sys.exit("Doubao TTS returned empty audio.")
    with open(raw_mp3, "wb") as f:
        f.write(bytes(audio))

    af_chain = []
    if abs(tempo - 1.0) > 1e-3:
        af_chain.append(f"atempo={tempo}")
    af_chain.append(f"loudnorm=I={lufs}:TP=-1.5:LRA=9")
    af_chain.append("highpass=f=70")

    subprocess.check_call([
        "ffmpeg", "-y", "-i", raw_mp3, "-af", ",".join(af_chain),
        "-ar", "44100", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", out_mp3
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(raw_mp3)

    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", out_mp3
    ]).decode().strip())

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"duration": round(dur, 3), "speaker": speaker, "rate": rate, "tempo": tempo, "text": text, "words": words}, f, ensure_ascii=False, indent=2)
    print(f"OK: {out_mp3} ({dur:.2f}s, {len(words)} char timestamps)")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_txt", help="UTF-8 text file to synthesize")
    ap.add_argument("-o", "--out", required=True, help="Output MP3 path")
    ap.add_argument("--json", required=True, help="Output word timestamps JSON path")
    ap.add_argument("--speaker", default=DEFAULT_SPEAKER)
    ap.add_argument("--rate", type=int, default=25)
    ap.add_argument("--tempo", type=float, default=1.08)
    ap.add_argument("--lufs", type=float, default=-15.0)
    args = ap.parse_args()
    text = open(args.input_txt, encoding="utf-8").read().strip()
    synthesize(text, args.out, args.json, args.speaker, args.rate, args.tempo, args.lufs)

if __name__ == "__main__":
    main()
