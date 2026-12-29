"""Black-studio 9:16 production CLI. Local by default, never publishes or uploads footage."""

import argparse, shutil
from common import *
import audit, voice
import sys
sys.path.insert(0, str(HOME.parents[2] / "scripts"))
import benchmark


def init(root, ep, title):
    require(
        ep.isdecimal() and int(ep) > 0 and title.strip() and len(title) <= 8, "核对集号与封面短标题"
    )
    record = benchmark.verify(root,title)
    root.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(record,root/"开工.json")
    for name in ["audio", "sound", "renders", "cuts", "reviews"]:
        (root / name).mkdir()
    write(
        root / "project.json",
        dict(
            episode=ep.zfill(2),
            title=title,
            brand="指标老掌柜",
            fps=24,
            content=[1080, 1920],
            poster=[1080, 1440],
            cover_frames=12,
            model=MODEL,
            speaker=SPEAKER,
            rate=-3,
        ),
    )
    write(root / "cases.json", [])
    write(
        root / "script.json",
        dict(hook=dict(tone="ask", pause=0.45, action="", lines=[dict(say="", sub="")])),
    )
    write(root / "design.json", dict(labels=[], sounds=[], duck=[]))
    for n in ("brief.md", "release.md", "review.json", "animation.py"):
        shutil.copyfile(HOME / "starter" / n, root / n)
    (root / ".gitignore").write_text(
        "audio/\nsound/\nrenders/\ncuts/\nreviews/\n*.env\n.env\n*.mp4\n*.wav\n*.mp3\n*.blend*\n开工.json\n__pycache__/\n"
    )


def editorial(root):
    script = read(root / "script.json")
    require(script, "未填台词")
    for k, v in script.items():
        slug(k)
        voice.fields(v)
        require(v["action"].strip(), f"{k} 尚未设计动作")
    cases = read(root / "cases.json")
    require(cases, "没有本集模拟算例，请填 cases.json")
    print("算例", check_numbers(cases))
    return script


def timed(root, script):
    plan = voice.timeline(root, script)
    plan["inputs"] = {
        str(name): digest(root / name)
        for name in ("script.json", "project.json", "cases.json", "animation.py", "design.json")
    }
    plan["inputs"]["开工.json"] = digest(root/"开工.json")
    for shot in plan["shots"]:
        shot["hash"] = digest(root / shot["file"])
    design = read(root / "design.json")
    for field in ("labels", "sounds", "duck"):
        plan[field] = design[field]
    for event in plan["sounds"]:
        name = event["file"]
        require(Path(name).name == name, "音频须为本集 sound 目录内的文件")
        event["hash"] = digest(root / "sound" / name)
    for e in plan["labels"]:
        x, y, r, b = e["box"]
        require(
            0 <= e["start"] < e["stop"] <= plan["frames"] / FPS
            and math.ceil(e["start"] * FPS) < math.ceil(e["stop"] * FPS)
            and 60 <= x < r <= 1000
            and 225 <= y < b <= 1490
            and e["size"] >= 30,
            "标注越界",
        )
        for f in plan["labels"]:
            if e is f or e["stop"] <= f["start"] or f["stop"] <= e["start"]:
                continue
            l, t, h, v = f["box"]
            require(r <= l or h <= x or b + 14 <= t or v + 14 <= y, "标注相撞或净空不足")
    return plan


def inputs(cut):
    return [cut / f for f in ("final.mp4", "final.srt", "cover.png")]


def verify(cut, plan, ep01=False):
    pin = read(HOME / "ep01/lock.json")["master"] if ep01 else None
    report = audit.inspect(*inputs(cut), plan, head=cut / "head.mp4", pin=pin)
    report["timeline"] = digest(cut / "timeline.json")
    return report


def signoff(review, report):
    require(review["status"] == "通过" and review["reviewer"].strip(), "未完成人工复核")
    require(
        all(review.get(k) == report[k] for k in ("mp4", "cover", "srt", "timeline")),
        "人工审核记录与这版画面、声音、字幕或封面不一致",
    )
    expected = read(HOME / "starter/review.json")["checks"]
    for item in expected:
        row = review["checks"][item]
        require(row["ok"] is True and row["evidence"].strip(), "缺复核记录 " + item)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="op", required=True)
    for name in ("init", "check", "voice", "align", "cover", "build", "audit", "seal", "baseline"):
        p = sub.add_parser(name)
        p.add_argument("root", type=Path)
        if name == "init":
            p.add_argument("--ep", required=True)
            p.add_argument("--title", required=True)
        if name == "voice":
            p.add_argument("--segment", required=True)
            p.add_argument("--allow-paid-tts", action="store_true")
        if name == "cover":
            p.add_argument("hero", type=Path)
        if name == "build":
            p.add_argument("frames", type=Path)
            p.add_argument("poster", type=Path)
        if name in ("build", "cover", "seal"):
            p.add_argument("dest", type=Path)
        if name in ("audit", "baseline"):
            p.add_argument("--evidence", type=Path)
        if name == "seal":
            p.add_argument("review", type=Path)
    a = ap.parse_args()
    op = a.op
    root = a.root
    if op == "init":
        return init(root, a.ep, a.title)
    if op in ("baseline", "audit", "seal"):
        plan = read(HOME / "ep01/edit.json" if op == "baseline" else root / "timeline.json")
        if op == "baseline":
            print(check_numbers(read(HOME / "ep01/cases.json")))
            files = []
            for ext in ["mp4", "srt", "png"]:
                options = list(root.glob("*." + ext))
                require(len(options) == 1, "请使用仅有一套终版的交付目录")
                files.append(options[0])
            report = audit.inspect(*files, plan, pin=read(HOME / "ep01/lock.json")["master"])
        else:
            files = inputs(root)
            report = verify(root, plan)
        print(json.dumps(report, ensure_ascii=False))
        if op == "seal":
            require(digest(root/"开工.json") == plan["inputs"]["开工.json"], "缺少匹配的开工记录")
            review = read(a.review)
            signoff(review, report)
            a.dest.mkdir(parents=True, exist_ok=False)
            for p in files + [root / "timeline.json", root / "head.mp4"]:
                shutil.copyfile(p, a.dest / p.name)
            shutil.copyfile(root/"开工.json",a.dest/"开工.json")
            write(a.dest / "review.json", review)
            report["manual"] = "已记录人工复核"
            write(a.dest / "lock.json", report)
        elif a.evidence:
            audit.evidence(files[0], plan, a.evidence)
            write(a.evidence / "technical.json", report)
            rev = read(HOME / "starter/review.json")
            rev.update({k: report[k] for k in ("mp4", "srt", "cover", "timeline") if k in report})
            write(a.evidence / "review.json", rev)
        return
    meta = read(root / "project.json")
    require(digest(benchmark.verify(root,meta["title"])) == digest(root/"开工.json"), "开工记录已变，请核查项目版本")
    require(
        meta["brand"] == "指标老掌柜"
        and meta["speaker"] == SPEAKER
        and meta["model"] == MODEL
        and meta["rate"] == -3,
        "账号音色设置已变",
    )
    require(
        meta["fps"] == FPS
        and meta["cover_frames"] == HEAD
        and meta["content"] == [1080, 1920]
        and meta["poster"] == [1080, 1440],
        "画幅或帧率已变",
    )
    if op == "cover":
        import picture

        return picture.cover(meta, a.hero, a.dest)
    script = editorial(root)
    if op == "check":
        for k, v in script.items():
            print(k, len(voice.fields(v)[0]), "字", voice.cache(root, k, v).name)
        return
    if op == "voice":
        return print(voice.synth(root, a.segment, script[a.segment], a.allow_paid_tts))
    plan = timed(root, script)
    if op == "align":
        write(root / "timeline.json", plan)
        (root / "timed.srt").write_bytes(subtitles(plan["cues"]))
        return
    import picture, sound

    picture.check_poster(meta, a.poster)
    require({"music", "foley"} <= {e["kind"] for e in plan["sounds"]}, "请补齐配乐和节点拟音")
    require(plan == read(root / "timeline.json"), "设计或口播已变，请重新对时和复查动作")
    require(
        read(a.frames / "render.json")
        == {"timeline": digest(root / "timeline.json"), "animation": digest(root / "animation.py")},
        "帧序列与时间轴或动画脚本不一致",
    )
    a.dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(root/"开工.json",a.dest/"开工.json")
    write(a.dest / "timeline.json", plan)
    (a.dest / "final.srt").write_bytes(subtitles(plan["cues"]))
    picture.compose(meta, plan, a.frames, a.dest / "body.mp4")
    sound.mix(root, plan, a.dest)
    sound.master(a.poster, a.dest)
    print(verify(a.dest, plan))


if __name__ == "__main__":
    main()
