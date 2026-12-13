#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_video-core/scripts/vo_batch.py
Universal batch Doubao Seed-TTS 3.0 / 2.0 synthesizer + long-script auto-chunker +
global timeline.json + automatic semantic captions.js generator.

Default profile (`feimao-3d`) uses Doubao Seed-TTS 3.0 (`doubao-seed-tts-3.0`)
with 刘飞 3.0 (`multi_male_liufei2_v3_uranus_bigtts`), fallback H3 大壹 3.0
(`multi_male_dayi_v3_uranus_bigtts`), while retaining Seed-TTS 2.0 support for
legacy 2.0 voice profiles (`feimao-full`, `feimao-short`, `panghu`).

Supports short (45-65s) AND long (3-10+ min) scripts without hitting TTS length
limits or socket hangs.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid

PROFILES = {
    "feimao-full": {
        "api_version": "v2",
        "model": "seed-tts-2.0",
        "speaker": "zh_male_yuanboxiaoshu_uranus_bigtts",
        "rate": 6,
        "lufs": -15.0,
        "gap": 0.30,
        "cover_dur": 0.60,
        "tail_pad": 0.50,
        "bgm": "01-tech-live.mp3",
        "bgm_vol": 0.14,
        "context": "用自然从容的硬核科技产业解说语气，像给懂行的朋友拆解关键工序和物理卡点，重点技术词略作停顿，不要播音腔",
    },
    "feimao-short": {
        "api_version": "v2",
        "model": "seed-tts-2.0",
        "speaker": "zh_male_yuanboxiaoshu_uranus_bigtts",
        "rate": 9,
        "lufs": -15.0,
        "gap": 0.22,
        "cover_dur": 0.55,
        "tail_pad": 0.50,
        "bgm": "01-tech-live.mp3",
        "bgm_vol": 0.14,
        "context": "用干脆紧凑的硬核科技快拆语气，像给懂行的朋友拆穿关键物理瓶颈，核心技术词与反差处重音利落，不要播音腔",
    },
    "panghu": {
        "api_version": "v2",
        "model": "seed-tts-2.0",
        "speaker": "zh_female_xiaohe_uranus_bigtts",
        "rate": 3,
        "lufs": -15.0,
        "gap": 0.28,
        "cover_dur": 0.60,
        "tail_pad": 0.50,
        "bgm": "03-inspired.mp3",
        "bgm_vol": 0.13,
        "context": "像真实的短视频女博主面对面跟朋友聊干货，语速轻快自然、干脆利落，有真实停顿和口语感，绝对不要朗诵腔、不要端着",
    },
    "feimao-3d": {
        "api_version": "v3",
        "model": "doubao-seed-tts-3.0",
        "speaker": "multi_male_liufei2_v3_uranus_bigtts",
        "rate": 0,
        "lufs": -15.0,
        "gap": 0.30,
        "cover_dur": 0.60,
        "tail_pad": 0.60,
        "bgm": "04-ambiment.mp3",
        "bgm_vol": 0.30,
        "studio_eq": True,
        "context": "就像你坐在麦克风前跟懂行的朋友录一期科技播客，语速松弛自然，带一点真实的换气、连读和轻重变化，完全像随口聊明白一件硬核的事，绝对不要念稿子、不要播音腔",
    },
    "feimao-3d-h3": {
        "api_version": "v3",
        "model": "doubao-seed-tts-3.0",
        "speaker": "multi_male_dayi_v3_uranus_bigtts",
        "rate": 0,
        "lufs": -15.0,
        "gap": 0.30,
        "cover_dur": 0.60,
        "tail_pad": 0.60,
        "bgm": "04-ambiment.mp3",
        "bgm_vol": 0.30,
        "studio_eq": True,
        "context": "就像你坐在麦克风前跟懂行的朋友录一期深度科技播客，沉稳松弛自然，带一点真实的换气、连读和轻重变化，完全像随口聊透一件硬核的事，绝对不要念稿子、不要播音腔",
    },
}

ACRONYM_RE = re.compile(r"(?<![A-Za-z])([A-Z]{2,5})(?![A-Za-z])")
KEEP_WORDS = {"OK", "APP", "IT", "PC", "TV"}
NUM_HL_RE = re.compile(
    r"(\d+(?:\.\d+)?(?:万亿|亿元|万元|亿|万|倍|成|年|天|小时|分钟|毫秒|微秒|秒|℃|度|瓦|千瓦|兆瓦|伏|安|字节|纳米|微米|毫米|厘米|公里|米|颗|层|%|GHz|MHz|THz|Hz|Gbps|Tbps|Mbps|G|T|W|kW|MW|KB|MB|GB|TB|nm|μm|mm|cm)?)"
)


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


def parse_script_sections(md_path: str):
    raw = open(md_path, encoding="utf-8").read()
    fm = re.match(r"^---[\s\S]*?---\s*", raw)
    body = raw[fm.end():] if fm else raw
    sections = []
    cur_label, cur_lines = None, []

    def flush():
        if cur_lines:
            text = "".join(cur_lines).strip()
            if text:
                sections.append({"label": cur_label or f"seg{len(sections)+1}", "text": text})

    for line in body.splitlines():
        s = line.strip().replace("〔金句〕", "")  # 文案手册的金句标记，配音时自动去掉
        if not s or s.startswith(("#", ">", "<!--", "|", "```")):
            continue
        m = re.match(r"^(?:\*\*)?【([^】]+)】(?:\*\*)?(.*)$", s)
        if m:
            flush()
            cur_label = m.group(1).strip()
            cur_lines = []
            rest = m.group(2).strip(" ：:—-")
            if rest:
                cur_lines.append(rest)
            continue
        if s.startswith(("- ", "* ")) and "：" in s[:14]:
            continue
        cur_lines.append(s)
    flush()
    if not sections:
        sys.exit(f"No spoken text parsed from {md_path}")
    return sections


def protect_tts_text(text: str) -> str:
    def repl(m):
        w = m.group(1)
        return w if w in KEEP_WORDS else " ".join(list(w))
    return ACRONYM_RE.sub(repl, text)


def split_chunks(text: str, max_len: int = 210):
    if len(text) <= max_len:
        return [text]
    sents = [s for s in re.split(r"(?<=[。！？；])", text) if s.strip()]
    chunks, buf = [], ""
    for s in sents:
        if buf and len(buf) + len(s) > max_len:
            chunks.append(buf)
            buf = s
        else:
            buf += s
    if buf:
        chunks.append(buf)
    return chunks


def call_doubao_v3_chunk(text: str, speaker: str, rate: int, context: str, api_key: str, model: str = "doubao-seed-tts-3.0"):
    speed = round(max(0.5, min(2.0, 1.0 + rate / 100.0)), 2)
    payload = {
        "model_id": model,
        "text": text,
        "enable_subtitle": True,
        "output_format": {
            "format": "mp3",
            "sample_rate": 24000,
        },
        "voice_settings": {
            "speed": speed,
        },
    }
    if context:
        payload["context_texts"] = [context]
    url = f"https://voice.cn-beijing.volces.com/api/v3/text-to-speech/{speaker}/streaming"
    last_err = None
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                method="POST",
                headers={
                    "Content-Type": "application/json",
                    "X-Api-Key": api_key,
                    "X-Request-Id": str(uuid.uuid4()),
                },
            )
            audio, words = bytearray(), []
            with urllib.request.urlopen(req, timeout=45) as r:
                for raw in r:
                    raw = raw.strip()
                    if not raw:
                        continue
                    obj = json.loads(raw)
                    ev = obj.get("event")
                    if ev == "error":
                        err_info = obj.get("error") or obj
                        raise RuntimeError(f"Doubao 3.0 error: {err_info}")
                    code = obj.get("code")
                    if code not in (0, 20000000, None):
                        raise RuntimeError(f"Doubao 3.0 error {code}: {obj.get('message')}")
                    if ev == "audio" and obj.get("audio"):
                        audio.extend(base64.b64decode(obj["audio"]))
                    elif ev == "alignment":
                        for w in (obj.get("words") or []):
                            words.append({
                                "word": w.get("word", ""),
                                "start": round(float(w.get("startTime", 0)), 3),
                                "end": round(float(w.get("endTime", 0)), 3),
                            })
                    elif ev == "final" or obj.get("is_final"):
                        break
            if not audio:
                raise RuntimeError("Empty audio from Doubao 3.0 TTS")
            return bytes(audio), words
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")[:300]
            last_err = RuntimeError(f"HTTP {e.code}: {body}")
            if attempt < 3:
                time.sleep(1.5 * attempt)
        except Exception as e:
            last_err = e
            if attempt < 3:
                time.sleep(1.5 * attempt)
    sys.exit(f"Doubao 3.0 TTS failed after 3 retries: {last_err}")


def call_doubao_v2_chunk(text: str, speaker: str, rate: int, context: str, api_key: str, model: str = "seed-tts-2.0"):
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
            "context_texts": [context],
        }
    }
    last_err = None
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(
                "https://openspeech.bytedance.com/api/v3/tts/unidirectional",
                data=json.dumps(payload).encode("utf-8"),
                method="POST",
                headers={
                    "Content-Type": "application/json",
                    "X-Api-Resource-Id": model,
                    "X-Api-Request-Id": str(uuid.uuid4()),
                    "X-Api-Key": api_key,
                },
            )
            audio, words = bytearray(), []
            with urllib.request.urlopen(req, timeout=45) as r:
                for raw in r:
                    raw = raw.strip()
                    if not raw:
                        continue
                    obj = json.loads(raw)
                    code = obj.get("code")
                    if code not in (0, 20000000, None):
                        raise RuntimeError(f"Doubao error {code}: {obj.get('message')}")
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
                raise RuntimeError("Empty audio from Doubao TTS")
            return bytes(audio), words
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")[:300]
            last_err = RuntimeError(f"HTTP {e.code}: {body}")
            if attempt < 3:
                time.sleep(1.5 * attempt)
        except Exception as e:
            last_err = e
            if attempt < 3:
                time.sleep(1.5 * attempt)
    sys.exit(f"Doubao 2.0 TTS failed after 3 retries: {last_err}")


def call_doubao_chunk(text: str, speaker: str, rate: int, context: str, api_key: str, api_version: str = "v3", model: str = "doubao-seed-tts-3.0"):
    if api_version == "v2":
        return call_doubao_v2_chunk(text, speaker, rate, context, api_key, model=model or "seed-tts-2.0")
    return call_doubao_v3_chunk(text, speaker, rate, context, api_key, model=model or "doubao-seed-tts-3.0")


def probe_dur(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", path
    ]).decode().strip()
    return float(out)


def synth_mock(text: str, out_mp3: str, rate: int):
    cps = 4.6 if rate >= 11 else (4.2 if rate >= 6 else 4.4)
    dur = max(1.8, round(len(text) / cps, 2))
    subprocess.check_call([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-t", str(dur), "-c:a", "libmp3lame", "-b:a", "128k", out_mp3
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    chars = [c for c in text if not c.isspace()]
    step = dur / max(1, len(chars))
    words = [{"word": c, "start": round(i * step, 3), "end": round((i + 1) * step, 3)} for i, c in enumerate(chars)]
    return dur, words


def synth_segment(text: str, out_mp3: str, out_json: str, cfg: dict, force: bool, mock: bool):
    api_ver = cfg.get("api_version", "v3")
    model = cfg.get("model", "doubao-seed-tts-3.0" if api_ver == "v3" else "seed-tts-2.0")
    sig = hashlib.sha256(json.dumps([text, api_ver, model, cfg["speaker"], cfg["rate"], cfg["lufs"], cfg.get("studio_eq", False), cfg["context"], mock], ensure_ascii=False).encode()).hexdigest()[:16]
    hash_path = out_mp3 + ".hash"
    if not force and os.path.exists(out_mp3) and os.path.exists(out_json) and os.path.exists(hash_path):
        if open(hash_path).read().strip() == sig:
            data = json.load(open(out_json, encoding="utf-8"))
            print(f"CACHE: {os.path.basename(out_mp3)} ({data['duration']:.2f}s)")
            return data

    if mock:
        dur, words = synth_mock(text, out_mp3, cfg["rate"])
    else:
        api_key = load_api_key()
        tts_text = text if api_ver == "v3" else protect_tts_text(text)
        chunks = split_chunks(tts_text, 210)
        raw_parts, all_words, offset = [], [], 0.0
        for idx, ch in enumerate(chunks):
            audio_bytes, wlist = call_doubao_chunk(
                ch, cfg["speaker"], cfg["rate"], cfg["context"], api_key,
                api_version=api_ver, model=model,
            )
            part_path = f"{out_mp3}.part{idx}.mp3"
            open(part_path, "wb").write(audio_bytes)
            part_dur = probe_dur(part_path)
            for w in wlist:
                all_words.append({
                    "word": w["word"],
                    "start": round(w["start"] + offset, 3),
                    "end": round(w["end"] + offset, 3),
                })
            offset += part_dur
            raw_parts.append(part_path)

        if len(raw_parts) == 1:
            merged_raw = raw_parts[0]
        else:
            list_file = out_mp3 + ".concat.txt"
            with open(list_file, "w", encoding="utf-8") as lf:
                for p in raw_parts:
                    lf.write(f"file '{os.path.abspath(p)}'\n")
            merged_raw = out_mp3 + ".raw.mp3"
            subprocess.check_call([
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file,
                "-c", "copy", merged_raw
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            os.remove(list_file)
            for p in raw_parts:
                os.remove(p)

        af_chain = (
            f"highpass=f=65,equalizer=f=175:width_type=q:width=1.2:g=1.6,highshelf=f=9500:g=-1.8,loudnorm=I={cfg['lufs']}:TP=-1.5:LRA=11"
            if cfg.get("studio_eq") else
            f"loudnorm=I={cfg['lufs']}:TP=-1.5:LRA=9,highpass=f=70"
        )
        subprocess.check_call([
            "ffmpeg", "-y", "-i", merged_raw,
            "-af", af_chain,
            "-ar", "44100", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", out_mp3
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.remove(merged_raw)
        dur = probe_dur(out_mp3)
        words = all_words

    data = {
        "duration": round(dur, 3),
        "api_version": api_ver,
        "model": model,
        "speaker": cfg["speaker"],
        "rate": cfg["rate"],
        "text": text,
        "words": words,
    }
    json.dump(data, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(hash_path, "w").write(sig)
    print(f"OK: {os.path.basename(out_mp3)} ({dur:.2f}s, {len(words)} words)")
    return data


def join_words(items: list) -> str:
    out = []
    for x in items:
        w = x["word"]
        if not w:
            continue
        if out and out[-1][-1].isascii() and out[-1][-1].isalpha() and w[0].isascii() and w[0].isalpha():
            out.append(" " + w)
        else:
            out.append(w)
    return "".join(out)


def build_captions(segments: list, max_chars: int, keywords: list):
    lines = []
    punc_break = set("，。！？；：、,.!?;:")
    for seg in segments:
        words = seg["words"]
        if not words:
            continue
        clauses, buf = [], []
        for w in words:
            ch = w["word"]
            if not ch or ch.isspace():
                continue
            buf.append(w)
            if ch[-1] in punc_break and not re.match(r"^\d+\.$", ch):
                clauses.append(buf)
                buf = []
        if buf:
            clauses.append(buf)

        # Merge tiny clauses (<=3 chars) with previous or split overlong clauses
        refined = []
        for cl in clauses:
            txt = join_words(cl).rstrip("，。！？；：、,.!?;:")
            if not txt:
                continue
            if len(txt) <= max_chars:
                if refined and len(txt) <= 3 and len(refined[-1]["txt"]) + len(txt) + 1 <= max_chars:
                    refined[-1]["txt"] += "，" + txt
                    refined[-1]["end"] = cl[-1]["end"]
                else:
                    refined.append({"start": cl[0]["start"], "end": cl[-1]["end"], "txt": txt})
            else:
                # Split cleanly into balanced halves without breaking numbers/ASCII tokens
                n_parts = max(2, (len(txt) + max_chars - 1) // max_chars)
                target = len(cl) / n_parts
                prev = 0
                for k in range(1, n_parts + 1):
                    idx = len(cl) if k == n_parts else int(round(k * target))
                    while idx < len(cl) - 1 and re.match(r"[0-9A-Za-z.%]", cl[idx]["word"]):
                        idx += 1
                    sub = cl[prev:idx]
                    prev = idx
                    stxt = join_words(sub).strip("，。！？；：、,.!?;:")
                    if stxt:
                        refined.append({"start": sub[0]["start"], "end": sub[-1]["end"], "txt": stxt})

        for idx_i, item in enumerate(refined):
            html = item["txt"]
            html = NUM_HL_RE.sub(r"<span class='hl'>\1</span>", html)
            for kw in keywords:
                if kw and kw in html and f">{kw}<" not in html:
                    html = html.replace(kw, f"<span class='hl'>{kw}</span>")
            end_t = item["end"] + 0.08
            if idx_i + 1 < len(refined):
                end_t = min(end_t, refined[idx_i + 1]["start"] - 0.01)
            lines.append([round(item["start"], 2), round(max(item["start"] + 0.12, end_t), 2), html])
    return lines


def plan_acts(segments: list, cover_dur: float, total_dur: float):
    """Auto-plan acts: 1 per segment for <=75s, or ~18-24s acts for 3-4 min long videos."""
    acts = []
    target_act_dur = 21.0
    if total_dur <= 78.0:
        for i, seg in enumerate(segments):
            s = cover_dur if i == 0 else seg["start"]
            e = total_dur if i == len(segments) - 1 else segments[i + 1]["start"]
            acts.append({"id": f"act{i+1:02d}", "segment": seg["label"], "start": round(s, 2), "end": round(e, 2), "text": seg["text"]})
        return acts

    for seg_idx, seg in enumerate(segments):
        seg_s = cover_dur if seg_idx == 0 else seg["start"]
        seg_e = total_dur if seg_idx == len(segments) - 1 else segments[seg_idx + 1]["start"]
        dur = seg_e - seg_s
        n_sub = max(1, int(round(dur / target_act_dur)))
        if n_sub == 1 or not seg["words"]:
            acts.append({"id": f"act{len(acts)+1:02d}", "segment": seg["label"], "start": round(seg_s, 2), "end": round(seg_e, 2), "text": seg["text"]})
            continue
        # Snap split points to sentence endings
        ends = [w["end"] for w in seg["words"] if any(c in "。！？" for c in w["word"])]
        cur_s = seg_s
        for k in range(1, n_sub + 1):
            if k == n_sub:
                nxt_e = seg_e
            else:
                ideal = seg_s + dur * (k / n_sub)
                cands = [t for t in ends if cur_s + 8.0 < t < seg_e - 6.0]
                nxt_e = min(cands, key=lambda x: abs(x - ideal)) if cands else ideal
            sub_txt = "".join(w["word"] for w in seg["words"] if cur_s - 0.05 <= w["start"] < nxt_e)
            acts.append({"id": f"act{len(acts)+1:02d}", "segment": seg["label"], "start": round(cur_s, 2), "end": round(nxt_e, 2), "text": sub_txt.strip() or seg["text"]})
            cur_s = nxt_e
    return acts


def main():
    ap = argparse.ArgumentParser(description="Batch Doubao TTS (3.0 default / 2.0 compatible) + timeline + captions generator")
    ap.add_argument("script_md", help="Path to script.md")
    ap.add_argument("--profile", choices=list(PROFILES.keys()), default="feimao-3d", help="Voice profile (default: feimao-3d, Doubao 3.0 + 刘飞 3.0)")
    ap.add_argument("--out", required=True, help="Project directory")
    ap.add_argument("--speaker", default=None, help="Optional speaker ID override")
    ap.add_argument("--api-version", choices=["v2", "v3"], default=None, help="Optional API version override (v3=Doubao 3.0, v2=Seed-TTS 2.0)")
    ap.add_argument("--model", default=None, help="Optional model/resource override (e.g. doubao-seed-tts-3.0)")
    ap.add_argument("--rate", type=int, default=None)
    ap.add_argument("--cover-dur", type=float, default=None)
    ap.add_argument("--max-chars", type=int, default=14, help="Max chars per caption line (14 vertical, 18 16:9)")
    ap.add_argument("--keywords", default="", help="Comma-separated highlight keywords")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--mock", action="store_true", help="Offline silent mock mode for testing pipeline")
    args = ap.parse_args()

    cfg = dict(PROFILES[args.profile])
    if args.speaker is not None:
        cfg["speaker"] = args.speaker
    if args.api_version is not None:
        cfg["api_version"] = args.api_version
    if args.model is not None:
        cfg["model"] = args.model
    if args.rate is not None:
        cfg["rate"] = args.rate
    if args.cover_dur is not None:
        cfg["cover_dur"] = args.cover_dur

    audio_dir = os.path.join(args.out, "assets", "audio")
    os.makedirs(audio_dir, exist_ok=True)
    sections = parse_script_sections(args.script_md)

    cursor = cfg["cover_dur"]
    global_segs = []
    for i, sec in enumerate(sections, 1):
        mp3 = os.path.join(audio_dir, f"seg{i}.mp3")
        js = os.path.join(audio_dir, f"seg{i}.json")
        open(os.path.join(audio_dir, f"seg{i}.txt"), "w", encoding="utf-8").write(sec["text"])
        data = synth_segment(sec["text"], mp3, js, cfg, args.force, args.mock)
        shifted_words = [
            {"word": w["word"], "start": round(w["start"] + cursor, 3), "end": round(w["end"] + cursor, 3)}
            for w in data["words"]
        ]
        global_segs.append({
            "index": i,
            "id": f"seg{i}",
            "file": f"assets/audio/seg{i}.mp3",
            "label": sec["label"],
            "start": round(cursor, 3),
            "end": round(cursor + data["duration"], 3),
            "duration": data["duration"],
            "text": sec["text"],
            "words": shifted_words,
        })
        cursor += data["duration"] + cfg["gap"]

    total_dur = round(global_segs[-1]["end"] + cfg["tail_pad"], 2)
    acts = plan_acts(global_segs, cfg["cover_dur"], total_dur)
    timeline = {
        "profile": args.profile,
        "api_version": cfg.get("api_version", "v3"),
        "model": cfg.get("model", "doubao-seed-tts-3.0"),
        "speaker": cfg["speaker"],
        "rate": cfg["rate"],
        "cover_dur": cfg["cover_dur"],
        "tail_pad": cfg["tail_pad"],
        "total_duration": total_dur,
        "bgm": cfg["bgm"],
        "bgm_vol": cfg["bgm_vol"],
        "segments": global_segs,
        "suggested_acts": acts,
    }
    tl_path = os.path.join(audio_dir, "timeline.json")
    json.dump(timeline, open(tl_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    kws = [k.strip() for k in args.keywords.split(",") if k.strip()]
    cap_lines = build_captions(global_segs, args.max_chars, kws)
    cap_js = os.path.join(args.out, "assets", "captions.js")
    with open(cap_js, "w", encoding="utf-8") as f:
        f.write("window.__CAPTIONS = " + json.dumps(cap_lines, ensure_ascii=False, indent=2) + ";\n")

    print(f"DONE: {len(global_segs)} segs | {total_dur:.2f}s | {len(acts)} acts | {len(cap_lines)} caption lines")
    print(f"Timeline: {tl_path}")


if __name__ == "__main__":
    main()
