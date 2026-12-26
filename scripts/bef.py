#!/usr/bin/env python3
"""逻辑黑箱 BEF · 素材登记、工程初始化、离线合成与复核。"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from hx_story import story, active, resolve_profile, BEF_PROFILES
from bef_revision import checked_plan, compare_cut, lock
from bef_media import audit, inspect_video, render, verify, validate

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/heixiang/bef"
DEFAULT = Path.home() / "Movies/逻辑黑箱/BEF"


BUNDLED = ROOT / "assets/heixiang/bef"


def library(override, command):
    if override is not None:
        return Path(override).expanduser().resolve()
    if command == "install" or DEFAULT.exists():
        return DEFAULT.resolve()
    return BUNDLED.resolve()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
        return h.hexdigest()


def safely(base, name):
    path = (base / name).resolve()
    if not path.is_relative_to(base.resolve()) or not path.is_file():
        raise ValueError(f"素材路径无效或缺失 {name}")
    return path


def catalog(home):
    entries = load(EXAMPLE / "catalog.json")
    if (home / "extra.json").exists():
        entries += load(home / "extra.json")
    result = {x["key"]: x for x in entries}
    if len(result) != len(entries):
        raise ValueError("素材编号重复")
    return result


def check(home):
    entries = catalog(home)
    expected_files = set()
    for folder in ("BEF人物库", "动效素材包"):
        data = load(home / folder / "manifest.json")
        if folder == "BEF人物库":
            data = {x["file"]: x["sha256"] for x in data["items"]}
        for file, expected in data.items():
            expected_files.add(folder + "/" + file)
            if digest(safely(home / folder, file)) != expected:
                raise ValueError("素材校验失败 " + file)
    for key, item in entries.items():
        if item["file"] not in expected_files and not item.get("sha256"):
            raise ValueError("缺少素材校验值 " + key)
        file = safely(home, item["file"])
        if item["mode"] == "scene":
            if inspect_video(file)[0] != item["frames"]:
                raise ValueError("帧数不符 " + key)
        elif item["mode"] in {"reference", "cover", "overlay"}:
            with file.open("rb") as f:
                header = f.read(26)
            if (header[:8] != b"\x89PNG\r\n\x1a\n" or
                [int.from_bytes(header[i:i+4], "big") for i in (16,20)] !=
                    [item["width"], item["height"]] or
                    (item["mode"] == "overlay" and header[25] != 6)):
                raise ValueError("图片格式、透明通道或尺寸异常 " + key)
        else:
            raise ValueError("未知素材类型 " + key)
        if item.get("sha256") and digest(file) != item["sha256"]:
            raise ValueError("扩展素材校验失败 " + key)
        item["src"] = file
    print(f"素材检查通过，共 {len(entries)} 个编号")
    return entries


def install(home, stills, motion):
    if home.exists():
        raise ValueError("素材库已存在，保留原库。可用 --home 指定新版本位置")
    home.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=home.parent) as tmp:
        staging = Path(tmp) / "library"
        staging.mkdir(mode=0o700)
        for folder, src in (("BEF人物库", stills), ("动效素材包", motion)):
            if any(p.is_symlink() for p in src.rglob("*")):
                raise ValueError("导入前请移除符号链接")
            shutil.copytree(src, staging / folder, ignore=shutil.ignore_patterns(
                "node_modules", ".git", ".DS_Store", "*.env", "*.onnx"))
        check(staging)
        staging.rename(home)
    print("已安装", home)


def show_constraints():
    """从负面清单读取开工提示，不改已有工程或命令的标准输出。"""
    path = ROOT / "_video-core/docs/VIDEO-REDLINES.md"
    rules = path.read_text(encoding="utf-8")
    _, heading, rest = rules.partition("## 制作前先排除\n")
    block = rest.partition("\n## ")[0].strip()
    if not heading or not block:
        raise ValueError(f"未找到开工禁做项，请检查 {path}")
    print("【制作前先排除】", block,
          "先锁定保留项，再按时码修改。新片独立设计。完整清单见 " + str(path),
          sep="\n", file=sys.stderr, flush=True)


def init(project, profile=None):
    project.mkdir(parents=True, exist_ok=True)
    if not any(x.name != ".DS_Store" for x in project.iterdir()):
        raw = (EXAMPLE/"director.template.json").read_text(encoding="utf-8")
        if profile == "feimao-bef":
            tpl = json.loads(raw)
            ordered = {"profile": "feimao-bef", **tpl}
            raw = json.dumps(ordered, ensure_ascii=False, indent=2) + "\n"
        (project/"director.json").write_text(raw, encoding="utf-8")
    for name, text in {
        "bef.json": '{"shots": []}\n',
        "script.md": "【1 开场】\n\n【2 机制】\n\n【3 回答】\n",
        "分镜与来源.md": (EXAMPLE / "brief.md").read_text(encoding="utf-8"),
    }.items():
        path = project / name
        if not path.exists():
            path.write_text(text, encoding="utf-8")
    print("已准备", project, "。已有文件保持原样。")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--home", type=Path, default=os.getenv("BEF_HOME") or None)
    sub = cli.add_subparsers(dest="cmd", required=True)
    board = sub.add_parser("story", help="新片编导单、逐词分镜、拟音点和复查时码")
    board.add_argument("project", type=Path)
    board.add_argument("--profile", choices=list(BEF_PROFILES), default=None, help="BEF 账号预设（默认自动识别或 heixiang-bef）")
    mode = board.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="配音前仅检查台本、证据和问题回收")
    mode.add_argument("--mock", action="store_true", help="新目录静音试排，自动编译并装配")
    mode.add_argument("--verify", action="store_true", help="只读检查分镜是否仍匹配本版")
    edit = sub.add_parser("lock", help="等时局部改画面，锁定认可版和原声")
    edit.add_argument("project",type=Path)
    edit.add_argument("approved",type=Path)
    edit.add_argument("--allow",action="append",required=True,metavar="START:END")
    edit.add_argument("--why",required=True)
    diff = sub.add_parser("compare",help="核对修改范围外的画面、音轨和封面")
    diff.add_argument("project",type=Path)
    diff.add_argument("movie",type=Path)
    add = sub.add_parser("install")
    add.add_argument("stills", type=Path)
    add.add_argument("motion", type=Path)
    for cmd in ("list", "check", "init", "plan", "render", "verify"):
        task = sub.add_parser(cmd)
        if cmd in {"init","plan","render"}:
            task.add_argument("project", type=Path)
        if cmd in {"init", "render", "verify"}:
            task.add_argument("--profile", choices=list(BEF_PROFILES), default=None, help="BEF 账号预设（默认逻辑黑箱 heixiang-bef，半只肥猫商业正片用 feimao-bef）")
        if cmd == "render":
            task.add_argument("--preview", action="store_true", help="允许静音预演和分幕占位")
        if cmd == "verify":
            task.add_argument("movie", type=Path)
            task.add_argument("--baseline", type=Path)
            task.add_argument("--project", type=Path, help="候选片另存时指定原工程和局部修改记录")
    args = cli.parse_args()
    if args.cmd in {"init", "plan", "render", "lock", "story"}:
        show_constraints()
    if args.cmd == "story":
        story(args.project, args.check, args.mock, args.verify, profile=args.profile)
        print("编导结构检查通过。来源真伪、成片画面与声音须另行核实。")
        return
    if args.cmd in {"plan", "render"} and active(args.project):
        story(args.project, verify=True, profile=getattr(args, "profile", None))
    if args.cmd == "lock":
        return lock(args.project,args.approved,args.allow,args.why)
    if args.cmd == "compare":
        return compare_cut(args.project,args.movie)
    if args.cmd in {"plan","render"} and (args.project/"revision.json").is_file():
        checked_plan(args.project)
    home = library(args.home, args.cmd)
    if args.cmd in {"check", "list", "plan", "render"}:
        print("素材库", home)
    if args.cmd == "list":
        for key, x in catalog(home).items():
            print(key, x["mode"], x["label"], x.get("usage", ""), x.get("frames", ""),
                  "✓" if (home / x["file"]).is_file() else "未安装")
    elif args.cmd == "init":
        init(args.project, profile=args.profile)
    elif args.cmd == "install":
        if home.is_relative_to(ROOT):
            raise ValueError("请将私人素材安装在仓库之外")
        install(home, args.stills, args.motion)
    elif args.cmd == "verify":
        project = args.project or args.movie.parent
        if not project.is_dir():
            raise ValueError("工程目录不存在")
        if (args.movie.parent/"revision.json").exists() and project.resolve()!=args.movie.parent.resolve():
            raise ValueError("候选片目录已有修改锁，请在该目录验证")
        active_profile = resolve_profile(project, args.profile)
        outro_frames = 96 if (active_profile == "feimao-bef" and args.baseline) else 0
        verify(args.movie, args.baseline, profile=active_profile, outro_frames=outro_frames)
        if active(project):
            story(project, verify=True, profile=active_profile)
        revision_of = None
        if (project/"revision.json").is_file():
            revision_of = compare_cut(project,args.movie)["approved"]
        audit(args.movie, project, active_profile, revision_of=revision_of)
    else:
        items = check(home)
        if args.cmd == "check":
            return
        p = args.project.resolve()
        shots = load(p / "bef.json")["shots"]
        count, _ = inspect_video(p / "base.mp4", audio=True)
        validate(items, shots, count)
        print(f"{count} 帧 · {len(shots)} 个出镜区间")
        if args.cmd == "render":
            active_profile = resolve_profile(p, args.profile)
            render(p, items, shots, home / "动效素材包/字体/heavy.otf", args.preview, profile=active_profile)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"BEF 未完成 · {exc}") from exc
