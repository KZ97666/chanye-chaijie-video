#!/usr/bin/env python3
"""Compile an editorial plan against the actual spoken track. No API calls."""
import hashlib
import subprocess
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_video-core/scripts"))
from vo_batch import parse_script_sections, PROFILES
from hx_captions import captions, srt

GUIDE = re.compile("怎么看|看什么|怎么盯|盯什么|盯住看|接着看三件事|第[一二三四五六七八九十几0-9]+张图|原作者|原教程|原文")
TYPES = {"payment", "capital", "service", "dependency", "hypothesis"}
BEF_PROFILES = ("heixiang-bef", "feimao-bef")
VOICE_LABELS = {"heixiang-bef": "大壹 3.0 深度版", "feimao-bef": "刘飞 3.0 原速"}
CORE = Path(__file__).resolve().parents[1] / "_video-core/scripts"
CLEAN = re.compile(r"[^a-z0-9\u3400-\u9fff]")


def resolve_profile(proj, explicit=None):
    if explicit:
        require(explicit in BEF_PROFILES, f"不支持的 BEF 预设 {explicit}")
        return explicit
    tl_path = proj / "assets/audio/timeline.json"
    if tl_path.is_file():
        p = json.loads(tl_path.read_text(encoding="utf8")).get("profile")
        if p in BEF_PROFILES:
            return p
    dj_path = proj / "director.json"
    if dj_path.is_file():
        p = json.loads(dj_path.read_text(encoding="utf8")).get("profile")
        if p in BEF_PROFILES:
            return p
    return "heixiang-bef"


def require(test, msg):
    if not test:
        raise ValueError(msg)


def fields(row, names, where):
    for name in names.split():
        val = row.get(name)
        require(isinstance(val, str) and val.strip() and val.strip() not in {"?", "待填", "TODO"},
                f"{where} 缺少 {name}")


def clean(s):
    return CLEAN.sub("", s.lower())


def cue(words, term):
    chars, times = "", []
    for w in words:
        token = clean(w["word"])
        chars += token
        times.extend([w["start"]] * len(token))
    token = clean(term)
    require(token and chars.count(token) == 1, f"配音锚点缺失或不唯一，改用更完整的实际读法 → {term}")
    return times[chars.index(token)]


def validate(plan, sections):
    fields(plan, "object promise answer boundary", "全片")
    beats = plan["beats"]
    require(len(beats) == len(sections) >= 2, "每个配音段对应一行分镜，至少两段")
    require(plan["route"] in ("return", "layers"), "route 选 return 或 layers")
    claims = plan["claims"]
    seen, opened, closed = set(), set(), set()
    for ident, claim in claims.items():
        fields(claim, "source scope limit", ident)
        require(claim["status"] in ("reported", "estimate", "plan", "example", "verified"), f"{ident} 证据状态不明确")
    for i, (b, sec) in enumerate(zip(beats, sections), 1):
        tag = f"第 {i} 段"
        fields(b, "title anchor expect change visual delivery note", tag)
        require(clean(b["anchor"]) and clean(sec["text"]).count(clean(b["anchor"])) == 1, tag + " 锚词必须在本段唯一")
        if "fx" in b:
            fields(b, "fx", tag + " 实录拟音")
        require(b.get("claim") in claims, tag + " 缺证据索引")
        seen.add(b["claim"])
        if "plate" in b:
            plate = b["plate"]
            fields(plate, "file source license credit kind", tag + " 素材")
            require(plate["kind"] in ("实景资料", "通用示意", "AI 示意"), tag + " 未声明图片用途")
            require(re.fullmatch(r"assets/plates/[a-zA-Z0-9_-]+\.(jpg|png|webp)", plate["file"]),
                    tag + " 只允许 assets/plates 下的本地图片")
        public = [sec["text"], b["title"], b["note"]]
        for key in b.get("open", []):
            require(key and key not in opened, tag + " 问题重复")
            opened.add(key)
        for key, quote in b.get("pay", {}).items():
            require(key in opened - closed and key not in b.get("open", []), tag + " 未铺垫或重复回答 " + key)
            require(quote and quote in sec["text"], tag + " 回答没有落到实际口播 " + key)
            closed.add(key)
        kind = b["scene"]
        if kind == "flow":
            fields(b, "left right verb", tag)
            require(b["left"] != b["right"] and b["edge"] in TYPES, tag + " 关系不清楚")
            require(b["edge"] != "hypothesis" or "假设" in b["note"], tag + " 情景必须常驻标注假设")
            actual = [b["left"], b["verb"], b["right"], b["edge"]]
            require(actual in claims[b["claim"]].get("relations", []), tag + " 箭头方向、动词或类别与证据表冲突")
            public += actual[:3]
        elif kind == "compare":
            fields(b, "unit basis", tag)
            require(len(b["values"]) == 2, tag + " 需要两项")
            for label, v, ref in b["values"]:
                require(type(v) in (float, int) and math.isfinite(v) and v >= 0, tag + " 数值无效")
                fact = claims[ref]
                require((v, b["unit"], b["basis"]) == (fact["value"], fact["unit"], fact["basis"]), tag + " 数值、单位或比较基准冲突")
                public += [label, b["unit"], b["basis"]]
                seen.add(ref)
            require(max(row[1] for row in b["values"]) > 0, tag + " 无有效比例尺")
        elif kind in ("ticket", "stack"):
            fields(b, "hero detail", tag)
            public += [b["hero"], b["detail"]]
        else:
            require(kind == "custom", tag + " 未知场景")
        for phrase in public:
            hit = GUIDE.search(phrase)
            require(not hit, tag + " 存在导读或幕后参照 " + (hit[0] if hit else ""))
    require(seen == set(claims), "证据表存在未使用项目")
    require("main" in beats[0].get("open", []) and opened == closed, f"首段需提出 main，每个问题应有回答 {opened - closed}")
    main = next(b["pay"]["main"] for b in beats if "main" in b.get("pay", {}))
    require(plan["answer"] == main, "主问题的回答必须和结论相符")
    if plan["route"] == "layers":
        require(len(opened) >= 2, "分层判断需要明确第二个问题")
    else:
        require(any(b["scene"] in ("flow", "custom") for b in beats), "角色重现需要呈现一次关系")
    terms = plan.get("objectTerms", [plan["object"]])
    require(isinstance(terms, list) and terms and all(isinstance(t,str) and clean(t) for t in terms),
            "objectTerms 仅填首尾实际说出的同义词")
    for sec in (sections[0], sections[-1]):
        require(any(clean(t) in clean(sec["text"]) for t in terms), "首尾缺少同一具体对象，请登记真实说法")
    keywords = plan.get("keywords", [])
    require(isinstance(keywords, list) and all(isinstance(t,str) and t.strip() for t in keywords),
            "keywords 仅填须连读的实际专名")


def compile_plan(plan, sections, timeline):
    validate(plan, sections)
    segments = timeline["segments"]
    require(len(segments) == len(sections), "时间轴段数变化，请重新对齐受影响的段落")
    total = timeline["total_duration"]
    shots, events, review = [], [], []
    last = 0
    for i, (sec, seg, b) in enumerate(zip(sections, segments, plan["beats"]), 1):
        require(sec["text"] == seg["text"], f"第 {i} 段已改稿，请核对本段语音缓存和时间轴")
        start, end = seg["start"], seg["end"]
        require(last <= start < end <= total, f"第 {i} 段时间越界或重叠")
        prev = start
        for word in seg["words"]:
            require(prev <= word["start"] < end and word["start"] <= word["end"] <= end+.05,
                    f"第 {i} 段词时间戳倒序或越界，请校准")
            prev = word["start"]
        t = cue(seg["words"], b.get("spoken", b["anchor"]))
        require(start <= t < end, f"第 {i} 段配音锚点越界")
        shot = {k: b[k] for k in ("scene", "title", "hero", "detail", "left", "right", "verb",
                "edge", "values", "basis", "unit", "note") if k in b}
        if "plate" in b:
            shot["plate"] = {"file": b["plate"]["file"], "kind": b["plate"]["kind"]}
        # The first 12 frames are hidden by the built-in cover, even when narration starts early.
        visual_cue = max(.5, t)
        if b.get("fx"):
            events.append({"t": visual_cue, "foley": b["fx"], "segment": i})
        require(visual_cue < end, f"第 {i} 段主体动作被封面完全遮挡")
        shot.update(start=start if i > 1 else 0, cue=visual_cue, spokenCue=t,
                    end=end, action=b["visual"], claim=b["claim"])
        shots.append(shot)
        answers = {key: cue(seg["words"], b.get("paySpoken", {}).get(key, quote))
                   for key,quote in b.get("pay", {}).items()}
        require(all(start <= x < end for x in answers.values()), f"第 {i} 段回收点越界")
        shot["answers"] = answers
        review.append({"answers": answers, "scene": b["scene"], "cueFrame": round(visual_cue*24),
                       "seg": i, "cue": visual_cue, "spokenCue": t, "anchor": b["anchor"], "claim": b["claim"],
                       "pay": list(b.get("pay", {})), "frames": [round(x, 3) for x in
                       (max(start, visual_cue-.16), visual_cue, min(visual_cue+.85, end-.01), max(start, end-.08))]})
        last = end
    positions = {}
    for shot in shots:
        if shot["scene"] == "flow":
            a,b = shot["left"], shot["right"]
            rightward = positions.get(a, not positions.get(b, False))
            shot["reverse"] = not rightward
            positions[a], positions[b] = rightward, not rightward
    return shots, events, review


def build(proj, check_only=False, verify=False, profile=None):
    require(not (proj/"revision.json").exists(), "已锁的局部修改不可重装分镜")
    plan = json.loads((proj / "director.json").read_text(encoding="utf8"))
    plan_profile = plan.get("profile")
    if plan_profile is not None:
        require(plan_profile in BEF_PROFILES, f"不支持的 BEF 预设 {plan_profile}")
    if profile is not None:
        require(profile in BEF_PROFILES, f"不支持的 BEF 预设 {profile}")
        if plan_profile is not None:
            require(profile == plan_profile, f"director.json 预设为 {plan_profile}，与指定的 {profile} 冲突")
    sections = parse_script_sections(str(proj / "script.md"))
    validate(plan, sections)
    for beat in plan["beats"]:
        if "plate" in beat:
            source = (proj / beat["plate"]["file"]).resolve()
            require(proj.resolve() in source.parents and source.is_file(), f"实景图片缺失或不在项目内 {source}")
            beat["plate"]["sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    if check_only:
        return
    assets = proj / "assets"
    tl = json.loads((assets / "audio/timeline.json").read_text())
    active_profile = profile or plan_profile or tl.get("profile") or "heixiang-bef"
    require(active_profile in BEF_PROFILES, "仅适用于 BEF 深度片预设")
    cfg = PROFILES[active_profile]
    require(tl.get("profile") == active_profile, f"时间轴不属于 {active_profile}")
    require(all(tl.get(k) == cfg[k] for k in ("speaker","rate","model","api_version")),
            f"新片请用{VOICE_LABELS[active_profile]}配置")
    shots, events, review = compile_plan(plan, sections, tl)
    data = {"shots": shots, "duration": tl["total_duration"], "mock": tl.get("mock", False)}
    enc = lambda v: json.dumps(v, ensure_ascii=False, allow_nan=False)
    inputs = hashlib.sha256(enc([plan, sections, tl]).encode()).hexdigest()
    notes = ["# 剪辑交接单", "", "静音试排 · 禁止交付" if tl.get("mock") else "按实录时间轴复听",
             "", plan["route"] + " · " + plan["object"], "", plan["promise"], "", plan["answer"], "", "证据边界　"+plan["boundary"]]
    for i, (b, r) in enumerate(zip(plan["beats"], review), 1):
        item = plan["claims"][b["claim"]]
        notes.extend(["", f"## {i:02}　{b['title']}　·　口播 {r['spokenCue']:.3f} s",
                      "", f'动作第 {r["cueFrame"]} 帧 · {r["anchor"]} · {b["note"]}'])
        if b["scene"] == "flow":
            notes.append(f'{b["left"]} → {b["verb"]} → {b["right"]} · {b["edge"]}')
        for key, at in r["answers"].items():
            notes.append(f'回答 {key} · {at:.3f} s · {b["pay"][key]}')
        if "fx" in b:
            notes.append("现场声待配 · " + b["fx"])
        notes.extend(["", b["expect"] + " → " + b["change"], "",
                      b["visual"] + "　/　" + b["delivery"], "",
                      item["status"]+"　"+item["source"]+"　"+item["scope"]+"　"+item["limit"]])
        for _,_,ref in b.get("values", []):
            fact = plan["claims"][ref]
            notes.extend(["", " · ".join(str(fact[k]) for k in ("value","unit","basis","source","limit"))])
        if "plate" in b:
            plate = b["plate"]
            notes.extend(["", " · ".join(plate[k] for k in ("kind","file","credit","source","license","sha256"))])
    # Split on the actual word that starts each answer, including spoken aliases.
    rows = []
    for seg, r in zip(tl["segments"], review):
        starts = set(r["answers"].values())
        words = seg["words"]
        edges = [0] + [i for i,w in enumerate(words) if i and w["start"] in starts] + [len(words)]
        for a, b in zip(edges, edges[1:]):
            part = dict(seg, words=words[a:b], label=str(r["seg"]))
            rows.extend(captions([part], 14, plan.get("keywords", [])))
    for i, row in enumerate(rows):
        row[1] = min(row[1], rows[i+1][0] if i+1 < len(rows) else tl["total_duration"])
        require(row[1] > row[0], "字幕重叠，请核对词时间")
    require(rows and rows[0][1] > .5, "首句字幕完全被封面遮挡，请调整断句")
    rows[0][0] = max(.5, rows[0][0])
    notes.extend(["", "## 复核记录", "", "片头、最难比较、身份变化、片尾各自试镜。核实来源、实听专名和数字，检查结尾限定。未验不得签发。", "", "输入摘要 " + inputs])
    files = {proj/"director-notes.md": "\n".join(notes)+"\n",
             assets/"direction.js": "window.HEIXIANG = " + enc(data) + ";\n",
             assets/"audio/director-events.json": enc(events),
             proj/"director.srt": srt(rows), proj/"review.json": enc(review)}
    for path, body in files.items():
        require(not path.is_symlink() and proj.resolve() in path.resolve().parents, "输出必须位于工程内")
        if verify:
            require(path.is_file() and path.read_text() == body, f"{path.name} 缺失或已失效，请核对修改段并重新编译")
    if verify and (proj/"captions.srt").is_file():
        from review_cut import captions as read_captions
        custom = read_captions(proj/"captions.srt")
        for r in review:
            for key, at in r["answers"].items():
                answer = clean(plan["beats"][r["seg"]-1]["pay"][key])
                # Catch verbatim early reveals, also across multiple caption lines.
                text, starts = "", []
                for a, _, line in custom:
                    phrase = clean(line)
                    text += phrase
                    starts.extend([a]*len(phrase))
                idx = text.find(answer)
                require(idx < 0 or starts[idx] >= at-1/24, f"手工字幕提前揭晓 {key}，请复听 {at:.3f}s")
    if not verify:
        for path, body in files.items():
            path.write_text(body, encoding="utf8")


def story(project, check=False, mock=False, verify=False, profile=None):
    p = project.resolve()
    active_profile = resolve_profile(p, profile)
    if check or mock:
        build(p, check_only=True, profile=profile)
    if check:
        return
    if mock:
        require(not any((p/name).exists() for name in
                ("assets", "index.html", "base.mp4", "final.mp4", "captions.srt", "director.srt",
                 "review.json", "director-notes.md")), "试排只在新目录运行，保留现有工程")
        subprocess.run([sys.executable, CORE/"vo_batch.py", p/"script.md", "--out", p,
                        "--profile", active_profile, "--mock"], check=True)
    build(p, verify=verify, profile=active_profile)
    if mock:
        name = json.loads((p/"director.json").read_text())["object"]
        subprocess.run([sys.executable, CORE/"scaffold_video.py", "--profile", active_profile,
                        "--proj", p, "--style", "news-blackgold", "--company", name], check=True)
        build(p, verify=True, profile=active_profile)
        print("已生成静音试排和分镜数据。分幕仍是占位，逐镜完成主体动作后再审。")


def active(project):
    return not (project/"revision.json").exists() and any(
        (project/name).exists() for name in ("director.json", "assets/direction.js", "director.srt"))
