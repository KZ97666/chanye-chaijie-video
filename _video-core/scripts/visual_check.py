"""Offline rendered-motion and cross-episode audit; history contains no raw frames."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from visual_rules import layout_risks, acts, compare, inspect_act, repeated, shape

HERE = Path(__file__).resolve().parent
HISTORY = Path(os.environ.get("VIDEO_QC_HOME") or Path.home()/".local/share/video-quality/history")
ALIASES = {"feimao-full":"heixiang", "heixiang-bef":"heixiang", "feimao-bef":"feimao-3d"}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()


def analyse(movie, strict=False):
    venv = Path.home()/".local/share/video-quality/bin/python"
    python = os.environ.get("VIDEO_QC_PYTHON") or (venv if venv.exists() else sys.executable)
    run = subprocess.run([python,HERE/"shot_motion.py",movie]+(["--feimao"] if strict else []),capture_output=True,text=True)
    if run.returncode:
        raise ValueError("成片画面检测未完成。检查 ffmpeg、ffprobe 和 requirements-visual.txt\n"+run.stderr[-600:])
    return json.loads(run.stdout)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile("w",encoding="utf-8",dir=path.parent,delete=False) as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    Path(f.name).replace(path)


def history_for(profile,project):
    account = ALIASES.get(profile,profile)
    if account not in {"heixiang","feimao-3d","feimao-short","panghu"}:
        raise ValueError("未知出片配置 "+profile)
    idfile = project/"episode-id.txt"
    identity = idfile.read_text().strip() if idfile.exists() else str(project.resolve())
    if not identity:
        raise ValueError("episode-id.txt 不能为空")
    return HISTORY/account/(hashlib.sha256(identity.encode()).hexdigest()+".json")


def previous(target):
    for p in sorted(HISTORY.glob("*/*.json")):
        if p != target:
            ref = read(p)
            yield p.parent.name+"-"+ref["sha256"][:12],ref


def reference(movie):
    """Register a prior example for comparison only, never as a passed audit."""
    movie = Path(movie).resolve()
    key = digest(movie)
    result = analyse(movie)
    save(HISTORY/"references"/(key+".json"),dict(layout=result["layout"],sha256=key))
    print("已保存旧片构图参照，未作验收",key[:12])


def audit(movie,project,profile,*,record=False,against=None,revision_of=None):
    movie,project = Path(movie).resolve(),Path(project).resolve()
    target = history_for(profile,project)
    if profile in ("feimao-3d","feimao-bef") and not revision_of and not (project/"revision.json").exists():
        from director import check_feimao_length
        duration=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
                                          "-of","default=nw=1:nk=1",str(movie)],text=True)
        check_feimao_length(profile,duration)
    current = analyse(movie,strict=True) if profile=="feimao-3d" else analyse(movie)
    current["acts"] = shape(project)
    if (project/"bef.json").exists():
        shots = read(project/"bef.json")["shots"]
        # Compare entrance choreography even if a new PNG or cue was substituted.
        current["entrances"] = [[s["id"][0],s["start"],s["end"]] for s in shots]
    current["sha256"] = digest(movie)
    pending = {f"{f['start']:.2f}-{f['end']:.2f}":f["reason"] for f in current["flags"]}
    if current["pairs"] and current["unknown_pairs"] > current["pairs"]*.5:
        pending["low-texture"] = "低纹理过多，请直接查看主体变化"
    if repeated(current["acts"]):
        pending["same-act"] = "连续三幕只替换字面内容，复核版式与动作"
    if profile in ("heixiang-bef", "feimao-bef"):
        pending.update(layout_risks(project))
    blocked = []
    for path in acts(project):
        errors,warnings = inspect_act(path.read_text(encoding="utf-8"),path.name)
        blocked.extend(errors)
        if warnings:
            pending[path.name] = " / ".join(warnings)
    refs = [(name,old) for name,old in previous(target)
            if old["sha256"] != revision_of and not (name.startswith("references-") and current["sha256"]==old["sha256"])]
    if against:
        other = Path(against).resolve()
        refs.append(("explicit-"+digest(other)[:10],analyse(other)))
    for name, old in refs:
        reasons = compare(current,old)
        if reasons:
            pending["similar-"+name] = "；".join(reasons)
    report = {k:v for k,v in current.items() if k not in ("layout","acts","flags","entrances")}
    report.update(compared=len(refs),review=pending,blocked=blocked)
    # Tie observations to this exact cut. Never carry approval over to a changed file.
    verdict = project/"visual-review.json"
    notes = read(verdict) if verdict.exists() else {}
    evidence = notes.get("evidence",{}) if notes.get("sha256")==report["sha256"] else {}
    if not isinstance(evidence,dict):
        raise ValueError("逐项核对依据必须按报告中的键填写")
    unresolved = [key for key in pending if not isinstance(evidence.get(key),str)
                  or len(evidence[key].strip()) < 8 or list(evidence.values()).count(evidence[key]) > 1]
    report["unresolved"] = unresolved
    save(project/"visual-qc.json",report)
    print(f"[画面复核] 源码阻断 {len(blocked)} 项，比对 {len(refs)} 条历史或指定影片，待查 {len(unresolved)} 处。报告 {project/'visual-qc.json'}")
    if not refs:
        print("缺少跨片样本，禁止声称已排除撞版。另与旧片对照，可使用 --against。")
    if blocked:
        raise ValueError("\n".join(blocked))
    if unresolved:
        for k in unresolved:
            print("  ",k,pending[k])
        raise ValueError("需逐段查实。确属图片运镜、PPT 或模板复用不能通过，范围内修复，范围外单列。误报按制作手册记录依据。")
    if record:
        save(target,current)
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie",type=Path)
    parser.add_argument("--project",type=Path)
    parser.add_argument("--profile",default="heixiang-bef")
    parser.add_argument("--against",type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--record",action="store_true")
    mode.add_argument("--reference-only",action="store_true",help="只登记旧片构图，不作验收")
    args=parser.parse_args()
    try:
        if args.reference_only:
            reference(args.movie)
        else:
            project = args.project or args.movie.parent
            if any((p/"revision.json").exists() for p in (project,args.movie.parent)):
                raise ValueError("已锁局部修订。用 scripts/bef.py verify 候选片 --project 工程目录 核对保留区和画面")
            audit(args.movie,project,args.profile,
                  record=args.record,against=args.against)
    except (ValueError,OSError) as e:
        sys.exit(str(e))
