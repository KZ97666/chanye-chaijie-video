"""Check the protected portions of a 24 fps picture-only recut against its approved cut."""
import json
import re
import subprocess as sp
import tempfile
from pathlib import Path

from bef_media import audio_hash, digest, inspect_video


def intervals(values, count):
    spans = []
    for raw in values:
        if not re.fullmatch(r"[0-9]+:[0-9]+", raw):
            raise ValueError("修改区间须为起帧:止帧，含起不含止")
        a, b = map(int, raw.split(":"))
        if not 0 <= a < b <= count or (a < 12 and (a,b) != (0,12)):
            raise ValueError("修改区间越界或横跨封面。封面修改单独列出 0:12")
        spans.append((a, b))
    spans.sort()
    if not spans or any(a[1] > b[0] for a,b in zip(spans,spans[1:])):
        raise ValueError("修改区间缺失或重叠")
    if sum(b-a for a,b in spans) >= count:
        raise ValueError("局部修改必须有保留区间")
    return spans


def lock(project, approved, allow, why):
    if not why.strip():
        raise ValueError("请注明本次局部修改的理由")
    ref = approved.resolve(strict=True)
    n = inspect_video(ref, True)[0]
    intervals(allow,n)
    data = dict(approved=str(ref), sha256=digest(ref), frames=n, allow=allow, why=why)
    project.mkdir(exist_ok=True, parents=True)
    with (project/"revision.json").open("x", encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    print("已锁定认可版，画面允许修改", allow, "。AAC 与片长保持原样。")


def checked_plan(project):
    data = json.loads((project/"revision.json").read_text(encoding="utf-8"))
    ref = Path(data["approved"])
    if digest(ref) != data["sha256"]:
        raise ValueError("认可版文件已变，停止合成")
    n = inspect_video(ref,True)[0]
    if n != data["frames"] or not data["why"].strip():
        raise ValueError("底版帧数或修改理由不符")
    return ref,n,intervals(data["allow"],n)


def low_scores(lines, spans, count):
    checked = seen = 0
    issues = []
    worst = 1.0
    for line in lines:
        m = re.search(r"^n:(\d+) .*?All:([0-9.]+)",line)
        if not m or int(m[1]) != seen+1:
            raise ValueError("帧比较输出不完整")
        i = seen
        seen += 1
        if any(a <= i < b for a,b in spans):
            continue
        score = float(m[2])
        worst = min(worst,score)
        checked += 1
        if score < 0.985:
            if issues and issues[-1][1]==i:
                issues[-1][1] += 1
            else:
                issues.append([i,i+1])
    if seen != count or not checked:
        raise ValueError("比较帧数与底版不符")
    return dict(protected_frames=checked, min_ssim=worst, suspect=issues)


def compare_cut(project, movie):
    ref,n,spans = checked_plan(project)
    if ref.samefile(movie):
        raise ValueError("请另存候选版")
    if inspect_video(movie,True)[0] != n or audio_hash(ref) != audio_hash(movie):
        raise ValueError("局部改画面造成片长或原声变化")
    # Attached art can change independently of the first twelve frames.
    if not any(a==0 and b==12 for a,b in spans):
        def cover(p):
            return [sp.check_output(["ffmpeg","-nostdin","-v","error","-i",p,
                                     "-map",f"0:{s['index']}","-c","copy","-f","hash","-"])
                    for s in inspect_video(p,True)[1] if s["disposition"].get("attached_pic")]
        if cover(ref) != cover(movie):
            raise ValueError("未授权更换内嵌封面")
    with tempfile.TemporaryDirectory() as tmp:
        # Every frame, full-size. Do not use averages to hide a single bad cut.
        graph = ("[0:V:0]settb=1/24,setpts=N[a];[1:V:0]settb=1/24,setpts=N[b];"
                 "[a][b]ssim=stats_file=frames.log:shortest=1[out]")
        sp.run(["ffmpeg","-nostdin","-v","error","-xerror","-threads","3","-i",ref,
                "-threads","3","-i",movie.resolve(),"-filter_complex_threads","2",
                "-filter_complex",graph,"-map","[out]","-f","null","-"],cwd=tmp,check=True)
        with (Path(tmp)/"frames.log").open() as f:
            report = low_scores(f,spans,n)
    report.update(candidate=digest(movie), approved=digest(ref), allowed=spans, audio_locked=True)
    folder = project/".bef"
    folder.mkdir(exist_ok=True)
    target = folder/("revision-"+report["candidate"][:16]+".json")
    target.write_text(json.dumps(report,indent=2))
    print("保留区逐帧复核",target)
    if report["suspect"]:
        raise ValueError(f"修改区间外的疑似变化（帧）{report['suspect'][:8]}。先复查并恢复越界改动，勿扩大范围。")
    return report
