#!/usr/bin/env python3
"""逻辑黑箱旧版单段入口，和批量生产共用大壹 3.0。"""
import argparse
import json
from pathlib import Path
import sys

# Repository and local skills each carry their own _video-core.
core = next(p / "_video-core/scripts" for p in Path(__file__).resolve().parents
            if (p / "_video-core/scripts/vo_batch.py").is_file())
sys.path.insert(0, str(core))
from vo_batch import PROFILES, synth_segment

PROFILE = "feimao-short"
DEFAULT_SPEAKER = PROFILES[PROFILE]["speaker"]

def synthesize(text, out_mp3, out_json, speaker, rate, tempo, lufs, *, mock=False, allow_paid_tts=False):
    if speaker != DEFAULT_SPEAKER:
        raise ValueError("逻辑黑箱固定用大壹 3.0，请去掉旧 --speaker")
    if not mock and not allow_paid_tts:
        raise ValueError("未启用付费语音。试排用 --mock")
    if tempo != 1.0:
        raise ValueError("保留自然语速，请去掉旧 --tempo，语速用 --rate 调整")
    if not text.strip():
        raise ValueError("没有台词")
    paths=[Path(out_mp3).resolve(),Path(out_json).resolve(),Path(str(out_mp3)+".hash").resolve()]
    if len(set(paths)) != len(paths) or any(p.exists() for p in paths):
        raise ValueError("输出已有文件或重名，请在独立目录试排")
    if any((d/"revision.json").exists() for p in paths for d in p.parents):
        raise ValueError("修订已锁原声")
    cfg=dict(PROFILES[PROFILE], rate=rate, lufs=lufs)
    if mock and rate==PROFILES[PROFILE]["rate"]:
        from director import SAMPLE_CPM
        cfg["sample_cpm"]=SAMPLE_CPM.get(PROFILE)
    for p in paths:
        p.parent.mkdir(parents=True, exist_ok=True)
    info=synth_segment(text, str(out_mp3), str(out_json), cfg, False, mock)
    info.update(profile=PROFILE,tempo=1.0,mock=mock)
    Path(out_json).write_text(json.dumps(info, ensure_ascii=False,indent=2),encoding="utf-8")
    return info

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input_txt")
    ap.add_argument("-o","--out",required=True)
    ap.add_argument("--json",required=True)
    ap.add_argument("--speaker",default=DEFAULT_SPEAKER)
    ap.add_argument("--rate",type=int,default=PROFILES[PROFILE]["rate"])
    ap.add_argument("--tempo",type=float,default=1.0)
    ap.add_argument("--lufs",type=float,default=-15.0)
    ap.add_argument("--mock",action="store_true")
    ap.add_argument("--allow-paid-tts",action="store_true",help="仅在明确获准计费后使用")
    args=ap.parse_args()
    try:
        synthesize(Path(args.input_txt).read_text(encoding="utf-8").strip(),args.out,args.json,
                   args.speaker,args.rate,args.tempo,args.lufs,mock=args.mock,allow_paid_tts=args.allow_paid_tts)
    except (ValueError,OSError) as exc:
        ap.error(str(exc))

if __name__=="__main__":
    main()
