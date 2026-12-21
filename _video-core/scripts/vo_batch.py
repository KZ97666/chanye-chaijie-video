#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_video-core/scripts/vo_batch.py
Universal batch Doubao Seed-TTS 3.0 / 2.0 synthesizer + long-script auto-chunker +
global timeline.json + automatic semantic captions.js generator.

半只肥猫使用刘飞 3.0。逻辑黑箱深度、旧版和快拆统一大壹 3.0。
胖虎的花房保留独立的小何配置。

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

HEIXIANG_PROFILES = frozenset(("heixiang-bef", "feimao-short", "feimao-full"))
HEIXIANG_VOICE = dict(
    api_version="v3", model="doubao-seed-tts-3.0",
    speaker="multi_male_dayi_v3_uranus_bigtts",
    rate=2, lufs=-15.0, gap=0.30, studio_eq=True,
    bgm="01-tech-live.mp3", bgm_vol=0.14, cover_dur=0.60, tail_pad=0.50,
    context="像和一位朋友当面核对一笔账，平静、自然、有轻重。数字连着单位读清，换分母前略停，结论收稳，不要播音腔或刻意压嗓。",
)
FEIMAO_BEF_PROFILES = frozenset(("feimao-bef",))
FEIMAO_BEF_VOICE = dict(
    api_version="v3", model="doubao-seed-tts-3.0",
    speaker="multi_male_liufei2_v3_uranus_bigtts",
    rate=0, lufs=-15.0, gap=0.30, studio_eq=True,
    bgm="", bgm_vol=0.14, cover_dur=0.10, tail_pad=0.60,
    context="就像你坐在麦克风前跟懂行的朋友录一期科技播客，语速松弛自然，带一点真实的换气、连读和轻重变化，完全像随口聊明白一件硬核的事，绝对不要念稿子、不要播音腔",
)

PROFILES = {
    # Legacy names identify the layout, not the account.
    "feimao-full": dict(HEIXIANG_VOICE),
    "feimao-short": dict(HEIXIANG_VOICE, rate=5, gap=0.22, cover_dur=0.55,
        context="像对朋友解释一个刚发现的反差，轻快自然。数字和单位连读，关键差额稍慢，句尾收住，不喊口号，不要播音腔。"),
    # First 12 frames overlap the voice lead-in. Preserve the BEF timing.
    "heixiang-bef": dict(HEIXIANG_VOICE, cover_dur=0.10, tail_pad=0.60, bgm=""),
    "feimao-bef": dict(FEIMAO_BEF_VOICE),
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
        "cover_dur": 0.50,
        "tail_pad": 0.60,
        "bgm": "05-industrial-cinematic.mp3",
        "bgm_vol": 0.14,
        "studio_eq": True,
        "context": "就像你坐在麦克风前跟懂行的朋友录一期科技播客，语速松弛自然，带一点真实的换气、连读和轻重变化，完全像随口聊明白一件硬核的事，绝对不要念稿子、不要播音腔",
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
    with open(md_path, encoding="utf-8") as f:
        raw = f.read()
    fm = re.match(r"^---[\s\S]*?---\s*", raw)
    body = raw[fm.end():] if fm else raw
    sections = []
    cur_label, cur_lines = None, []

    def flush():
        if cur_lines:
            text = "".join(cur_lines).strip()
            if text:
                sections.append({"label": cur_label or f"seg{len(sections)+1}", "text": text})

    fence = None
    for line in body.splitlines():
        marker = re.match(r"^ *(`{3,}|~{3,})", line)
        if marker:
            if fence is None:
                fence = marker[1][0]
            elif marker[1][0] == fence:
                fence = None
            continue
        if fence:
            continue
        s = line.strip().replace("〔金句〕", "")  # 文案手册的金句标记，配音时自动去掉
        s = re.sub(r"^#{1,6}\s*(?=(?:\*\*)?【\s*\d+)", "", s)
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


TTS_PRONUNCIATION_MAP = [
    ("昇腾", "升腾"),
    ("灵衢", "灵渠"),
    ("μm", "微米"),
    ("℃", "摄氏度"),
]

# High-risk heteronyms, rare semiconductor/industrial terms & symbols that must be audited after TTS
PRONUNCIATION_WATCH_TERMS = [
    "昇腾", "灵衢", "翘曲", "鳍片", "阈值", "栅极", "载板", "键合", "良率", "模组",
    "耦合", "拓扑", "母排", "吞吐", "掺杂", "外延", "衬底", "光栅", "衍射", "串扰",
    "砷化镓", "氮化镓", "碳化硅", "硅光", "微凸块", "倒装", "钌", "铪", "钼", "钇",
    "钕", "钽", "铌", "镓", "锗", "硒", "碲", "铟",
]
SPOKEN_SYMBOL_RISK_RE = [
    (re.compile(r"\b\d+/\d+\b"), "分数斜杠（如 1/3 易读成一斜杠三，口播稿请写中文如'三分之一'）"),
    (re.compile(r"\d+\s*[-~～]\s*\d+"), "数字范围符（如 35-70 易读成减号，口播稿请写'35 到 70'）"),
    (re.compile(r"[<>≥≤≈±×]"), "数学比较/乘号符号（口播稿请改写为'大于/小于/约/乘以'）"),
]


def apply_pronunciation_map(text: str) -> str:
    for orig, pron in TTS_PRONUNCIATION_MAP:
        text = text.replace(orig, pron)
    return text


def audit_script_pronunciation(sections: list) -> dict:
    """Scan spoken sections for mapped terms, high-risk polyphones/rare words, unsafe symbols & acronyms."""
    mapped_hits, watch_hits, symbol_hits, acronym_hits = {}, {}, [], {}
    for idx, sec in enumerate(sections, 1):
        txt = sec["text"]
        for orig, pron in TTS_PRONUNCIATION_MAP:
            cnt = txt.count(orig)
            if cnt:
                mapped_hits[f"{orig}->{pron}"] = mapped_hits.get(f"{orig}->{pron}", 0) + cnt
        for term in PRONUNCIATION_WATCH_TERMS:
            cnt = txt.count(term)
            if cnt:
                watch_hits[term] = watch_hits.get(term, 0) + cnt
        for rx, reason in SPOKEN_SYMBOL_RISK_RE:
            found = rx.findall(txt)
            if found:
                symbol_hits.append(f"seg{idx}: {found[:4]} -> {reason}")
        for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9]{2,}\b", txt):
            tok = m.group(0)
            if tok not in KEEP_WORDS:
                acronym_hits[tok] = acronym_hits.get(tok, 0) + 1
    return {
        "mapped": mapped_hits,
        "watch": watch_hits,
        "symbols": symbol_hits,
        "acronyms": acronym_hits,
    }


def export_pronunciation_audit_clips(global_segs: list, audio_dir: str, terms: list):
    """Slice 2.2s audio verification clips around every occurrence of specified/mapped terms."""
    if not terms:
        return []
    audit_dir = os.path.join(audio_dir, "audio_audit")
    os.makedirs(audit_dir, exist_ok=True)
    # Build search targets including both original spelling and TTS mapped pronunciation spelling
    search_pairs = []
    map_dict = dict(TTS_PRONUNCIATION_MAP)
    for t in terms:
        t = t.strip()
        if not t:
            continue
        search_pairs.append((t, map_dict.get(t, t)))
    exported = []
    for seg in global_segs:
        mp3_path = os.path.join(audio_dir, f"{seg['id']}.mp3")
        js_path = os.path.join(audio_dir, f"{seg['id']}.json")
        if not (os.path.exists(mp3_path) and os.path.exists(js_path)):
            continue
        seg_data = json.load(open(js_path, encoding="utf-8"))
        words = seg_data.get("words") or []
        if not words:
            continue
        # Concatenate words with char->word index map for exact timestamp lookup
        joined, char_to_w = [], []
        for wi, w in enumerate(words):
            wt = w.get("word", "")
            joined.append(wt)
            char_to_w.extend([wi] * len(wt))
        full_s = "".join(joined)
        for orig, lookup in search_pairs:
            pos = 0
            hit_idx = 0
            while True:
                found = full_s.find(lookup, pos)
                if found < 0:
                    break
                w_start = words[char_to_w[found]]["start"]
                clip_s = max(0.0, w_start - 0.8)
                safe_name = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "_", orig)
                out_clip = os.path.join(audit_dir, f"{seg['id']}_{safe_name}_{hit_idx}.mp3")
                subprocess.run([
                    "ffmpeg", "-y", "-ss", f"{clip_s:.2f}", "-t", "2.2", "-i", mp3_path,
                    "-c:a", "libmp3lame", "-b:a", "128k", out_clip
                ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                exported.append({"term": orig, "seg": seg["id"], "at": round(w_start, 2), "file": out_clip})
                hit_idx += 1
                pos = found + len(lookup)
    return exported


def protect_tts_text(text: str) -> str:
    text = apply_pronunciation_map(text)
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


def synth_mock(text: str, out_mp3: str, rate: int, cpm=None):
    cps = 4.6 if rate >= 11 else (4.2 if rate >= 6 else 4.4)
    from director import clean
    seconds = len(clean(text))*60/cpm if cpm else len(text)/cps
    dur = max(1.8, round(seconds, 2))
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
    tts_text = apply_pronunciation_map(text) if api_ver == "v3" else protect_tts_text(text)
    sig = hashlib.sha256(json.dumps([tts_text, api_ver, model, cfg["speaker"], cfg["rate"], cfg["lufs"], cfg.get("studio_eq", False), cfg["context"], ["mock-v2",cfg.get("sample_cpm")] if mock else False], ensure_ascii=False).encode()).hexdigest()[:16]
    hash_path = out_mp3 + ".hash"
    if not force and os.path.exists(out_mp3) and os.path.exists(out_json) and os.path.exists(hash_path):
        if open(hash_path).read().strip() == sig:
            data = json.load(open(out_json, encoding="utf-8"))
            print(f"CACHE: {os.path.basename(out_mp3)} ({data['duration']:.2f}s)")
            return data

    if mock:
        dur, words = synth_mock(text, out_mp3, cfg["rate"], cfg.get("sample_cpm"))
    else:
        api_key = load_api_key()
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
            seg_orig_text = seg.get("text", "")
            for orig, pron in TTS_PRONUNCIATION_MAP:
                if orig in seg_orig_text:
                    html = html.replace(pron, orig)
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
    ap.add_argument("--audit-words", default="", help="Comma-separated terms to slice 2.2s audio clips for pronunciation verification (use 'auto' for all mapped/watchlist terms)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--mock", action="store_true", help="Offline silent mock mode for testing pipeline")
    ap.add_argument("--allow-paid-tts", action="store_true", help="仅在已获用户明确计费授权后使用")
    args = ap.parse_args()
    if os.path.isfile(os.path.join(args.out, "revision.json")):
        ap.error("局部画面修订已锁原声，不能在该工程重新配音或写模拟音轨")
    if args.profile == "feimao-3d":
        for key in ("speaker", "model", "api_version", "rate"):
            value = getattr(args, key)
            if value is not None and value != PROFILES[args.profile][key]:
                ap.error("半只肥猫横版只用刘飞 3.0 原速，禁止替换音色、语速或模型")
        if not 1 <= args.max_chars <= 18:
            ap.error("半只肥猫字幕单行最多 18 字")
        if args.cover_dur is not None and not 1/30 <= args.cover_dur <= .6:
            ap.error("半只肥猫横版封面必须在 1 至 18 帧内")
    if args.profile in HEIXIANG_PROFILES:
        for key in ("speaker", "model", "api_version"):
            override = getattr(args, key)
            if override is not None and override != HEIXIANG_VOICE[key]:
                ap.error("逻辑黑箱固定使用豆包大壹 3.0，禁止旧模型或音色覆盖。")
    if args.profile in FEIMAO_BEF_PROFILES:
        for key in ("speaker", "model", "api_version"):
            override = getattr(args, key)
            if override is not None and override != FEIMAO_BEF_VOICE[key]:
                ap.error("半只肥猫商业正片（feimao-bef）固定使用豆包刘飞 3.0，禁止旧模型或音色覆盖。")
    protected = HEIXIANG_PROFILES | FEIMAO_BEF_PROFILES | {"feimao-3d"}
    if args.profile in protected and not args.mock and not args.allow_paid_tts:
        ap.error("未启用付费语音。保留原声，离线试排用 --mock。")
    track = os.path.join(args.out, "assets/audio/timeline.json")
    if os.path.isfile(track):
        with open(track,encoding="utf-8") as fp:
            old = json.load(fp)
        if args.mock and not old.get("mock"):
            ap.error("正式音轨已存在，请在新的试排目录运行 --mock")
        if old.get("profile", args.profile) != args.profile:
            ap.error("时间轴账号不匹配，请另开目录")
        if args.profile in HEIXIANG_PROFILES and not old.get("mock") and any(
                old.get(k) != HEIXIANG_VOICE[k] for k in ("speaker","model","api_version")):
            ap.error("旧配音保留。请在独立副本生成大壹 3.0 旁白。")
        if args.profile in FEIMAO_BEF_PROFILES and not old.get("mock") and any(
                old.get(k) != FEIMAO_BEF_VOICE[k] for k in ("speaker","model","api_version")):
            ap.error("旧配音保留。请在独立副本生成刘飞 3.0 旁白。")
        if args.profile == "feimao-3d" and not old.get("mock"):
            if args.force or any(old.get(k) != PROFILES[args.profile][k]
                                 for k in ("speaker","model","api_version","rate")):
                ap.error("保留已有原声，禁强制全片重配或覆盖旧声纹")
    elif args.mock or args.profile in protected:
        import glob
        if glob.glob(os.path.join(args.out, "assets/audio/seg*.mp3")):
            ap.error("已有分段音频，试排请另开目录")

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

    if args.mock and cfg == PROFILES[args.profile]:
        from director import SAMPLE_CPM
        cfg["sample_cpm"] = SAMPLE_CPM.get(args.profile)
        if cfg["sample_cpm"]:
            print(f"[试排估算] 单片参考 {cfg['sample_cpm']} 字符/分，正式分镜须以实际音轨重校。")
    audio_dir = os.path.join(args.out, "assets", "audio")
    os.makedirs(audio_dir, exist_ok=True)
    sections = parse_script_sections(args.script_md)
    from director import FEIMAO_OUTRO, FEIMAO_LIMIT_SECONDS, estimate_feimao
    if args.profile in FEIMAO_OUTRO:
        estimate=estimate_feimao(args.profile,sections,cfg)
        print(f'[台本粗估] 含首尾约 {estimate:.1f} 秒，最多 5 分钟，不设最低时长。')
        if estimate>FEIMAO_LIMIT_SECONDS:
            print('[提醒] 估时偏长，精简重复内容，按实际原声与成片复核。')
    pron_report = audit_script_pronunciation(sections)
    print("PRONUNCIATION AUDIT:")
    if pron_report["mapped"]:
        print(f"  [AUTO-MAPPED] {pron_report['mapped']}")
    if pron_report["watch"]:
        print(f"  [WATCHLIST]   {pron_report['watch']} (建议合成后抽听复核)")
    if pron_report["symbols"]:
        print("  [SYMBOL-RISK] 发现口播未口语化符号（建议改中文防误读）:")
        for s_warn in pron_report["symbols"]:
            print(f"    - {s_warn}")
    if pron_report["acronyms"]:
        print(f"  [ACRONYMS]    {pron_report['acronyms']}")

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
    if args.profile in FEIMAO_OUTRO:
        length=total_dur+FEIMAO_OUTRO[args.profile]
        print(f'[含首尾] {length:.2f} 秒。'+('超出 5 分钟，保留音频并回到剪辑复核。' if length>FEIMAO_LIMIT_SECONDS else '讲完整就收尾。'))
    acts = plan_acts(global_segs, cfg["cover_dur"], total_dur)
    timeline = {
        "profile": args.profile,
        "mock": args.mock,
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
    from director import check_rows
    for issue, start, end, text in check_rows(cap_lines):
        print(f"[重听] {issue} {start:.2f}–{end:.2f}s {text}，按原声校时后复查")
    if args.audit_words and not args.mock:
        if args.audit_words.strip().lower() == "auto":
            audit_terms = list(pron_report["watch"].keys()) + [k.split("->", 1)[0] for k in pron_report["mapped"].keys()]
            audit_terms = sorted(set(audit_terms))
        else:
            audit_terms = [w.strip() for w in args.audit_words.split(",") if w.strip()]
        clips = export_pronunciation_audit_clips(global_segs, audio_dir, audit_terms)
        print(f"AUDIO AUDIT: sliced {len(clips)} verification clips into {os.path.join(audio_dir, 'audio_audit')}")


if __name__ == "__main__":
    main()
