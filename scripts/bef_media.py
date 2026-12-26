"""24 fps compositor. All shot times are integer frames [start, end)."""
from fractions import Fraction
from pathlib import Path
import html
import json
import re
import shutil
import subprocess as sp
import tempfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"_video-core/scripts"))
from visual_check import audit, digest

FEIMAO_OUTRO_4X3 = Path.home() / ".gemini/config/skills/_video-core/brands/feimao/feimao_outro_4s_4x3_24fps.mp4"


def write_feimao_ass(srt_path, ass_path):
    """Convert SRT to locked 1920x1440 PingFang SC Regular (Bold=0) cinema ASS for feimao-bef."""
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1920\n"
        "PlayResY: 1440\n"
        "WrapStyle: 2\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Default,PingFang SC Medium,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,"
        "0,0,0,0,100,100,1.5,0,1,2.8,1.8,2,100,100,64,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    def srt_to_ass_time(tc):
        h, m, rest = tc.split(":")
        s, ms = rest.split(",")
        return f"{int(h)}:{m}:{s}.{int(ms)//10:02d}"
    rows = []
    blocks = srt_path.read_text(encoding="utf-8-sig").strip().split("\n\n")
    for block in blocks:
        lines = block.splitlines()
        if len(lines) < 3:
            continue
        a, b = lines[1].split(" --> ")
        txt = r"\N".join(lines[2:]).replace("{", r"\{").replace("}", r"\}")
        rows.append(f"Dialogue: 0,{srt_to_ass_time(a)},{srt_to_ass_time(b)},Default,,0,0,0,,{txt}\n")
    ass_path.write_text(header + "".join(rows), encoding="utf-8")


def probe(path):
    return json.loads(sp.check_output(["ffprobe","-v","error","-show_streams",
                                      "-of","json",path]))["streams"]


def inspect_video(path, audio=False):
    streams = probe(path)
    video = next((s for s in streams if s["codec_type"]=="video" and
                  not s["disposition"]["attached_pic"]), None)
    track = next((s for s in streams if s["codec_type"]=="audio"), None)
    if not video or (video["width"],video["height"]) != (1920,1440) or any(
            Fraction(video[k]) != 24 for k in ("avg_frame_rate","r_frame_rate")):
        raise ValueError(f"{path.name} 须为 1920×1440、恒定 24 帧")
    frames = int(video["nb_frames"])
    if audio and (not track or track["codec_name"]!="aac" or
                  abs(float(track["duration"])-frames/24)>1/24 or
                  abs(float(track["start_time"])-float(video["start_time"]))>1/24):
        raise ValueError("底片应有等长、同步的 AAC 声轨")
    return frames, streams


def validate(items, shots, frames):
    last = 12
    if frames <= last:
        raise ValueError("底片短于封面与正文所需时间")
    for shot in shots:
        k, a, b = shot["id"], shot["start"], shot["end"]
        x = items[k]
        if set(shot) - {"id","start","end","cue","label","side"}:
            raise ValueError("出镜表中存在不支持的字段")
        if type(a)!=int or type(b)!=int or not last <= a < b <= frames:
            raise ValueError(f"{k} 帧序、片长、封面区间或重叠错误")
        if not shot.get("cue","").strip() or re.search(r"[\r\n]",shot.get("label","")):
            raise ValueError("填写旁白锚点，画面短标题限单行")
        if x["mode"]=="scene":
            if b-a > x["frames"] or len(shot.get("label",""))>8:
                raise ValueError(f"{k} 素材过短或标签超过八字")
        elif x["mode"]=="overlay":
            if shot.get("side",x["side"]) not in ("左侧","右侧") or shot.get("label"):
                raise ValueError("透明图层仅选站位，文字在底片完成")
        else:
            raise ValueError(f"{k} 是参考图或封面，请选动态场景或透明素材")
        last = b


def audio_hash(path):
    return sp.check_output(["ffmpeg","-v","error","-i",path,"-map","0:a:0",
                            "-c","copy","-f","hash","-hash","sha256","-"])


def verify(path, baseline=None, preview=False, profile="heixiang-bef", outro_frames=0):
    n, streams = inspect_video(path, True)
    if baseline:
        base_n = inspect_video(baseline, True)[0]
        if outro_frames > 0 and profile == "feimao-bef":
            if n != base_n + outro_frames:
                raise ValueError(f"帧数不符：期望底片 {base_n} + 统一片尾 {outro_frames} = {base_n + outro_frames}，实测 {n}")
        else:
            if base_n != n or audio_hash(path) != audio_hash(baseline):
                raise ValueError("帧数或 AAC 内容发生变化")
    cmd = ["ffmpeg","-nostdin","-xerror","-nostats","-i",path,"-map","0:v:0","-map","0:a:0",
           "-vf","scale=480:360,blackdetect=d=0.18:pix_th=0.07",
           "-af","silencedetect=n=-55dB:d=0.8,ebur128=peak=true:framelog=verbose",
           "-progress","pipe:1","-f","null","-"]
    r = sp.run(cmd,capture_output=True,text=True,check=True)
    if int(re.findall(r"^frame=(\d+)",r.stdout,re.M)[-1])!=n:
        raise ValueError("解码帧数不符")
    issues = [line for line in r.stderr.splitlines() if "black_start:" in line or "silence_start:" in line]
    loud = re.findall(r"I:\s+([-\d.inf]+) LUFS",r.stderr)[-1]
    peak = re.findall(r"Peak:\s+([-\d.inf]+) dBFS",r.stderr)[-1]
    if not (-16.5<=float(loud)<=-14.5 and float(peak)<=-1):
        issues.append("复查响度或峰值")
    attached = any(s["disposition"]["attached_pic"] for s in streams)
    if not attached:
        issues.append("缺少内嵌封面")
    report = dict(frames=n, seconds=n/24, lufs=loud, true_peak=peak, attached_cover=attached,
                  audio=audio_hash(path).decode().strip(), baseline_checked=bool(baseline), warnings=issues)
    print(json.dumps(report,ensure_ascii=False))
    if issues and not preview:
        raise ValueError("请复核上述音画异常")
    return report


def captions(project, work, count):
    target = work/"captions.srt"
    if (project/"captions.srt").is_file():
        shutil.copyfile(project/"captions.srt",target)
    elif (project/"director.json").is_file() and (project/"director.srt").is_file():
        shutil.copyfile(project/"director.srt",target)
    else:
        js = (project/"assets/captions.js").read_text(encoding="utf-8")
        rows = json.loads(js.split("=",1)[1].strip().rstrip(";"))
        def stamp(sec):
            m, ms = divmod(round(sec*1000), 60000)
            return f"{m//60:02}:{m%60:02}:{ms//1000:02},{ms%1000:03}"
        out = []
        for a,b,text in rows:
            if b<=0.5:
                continue
            line = html.unescape(re.sub(r"<[^>]+>","",text))
            out.append(f"{len(out)+1}\n{stamp(max(a,.5))} --> {stamp(b)}\n{line}\n\n")
        target.write_text("".join(out),encoding="utf-8")
    prev = 0
    blocks = target.read_text(encoding="utf-8-sig").strip().split("\n\n")
    for block in blocks:
        lines = block.splitlines()
        if len(lines)<3 or not lines[0].isdigit():
            raise ValueError("SRT 格式错误")
        def sec(code):
            if not re.fullmatch(r"\d\d:[0-5]\d:[0-5]\d,\d{3}",code):
                raise ValueError("字幕时间格式错误")
            h,m,s = code.replace(",",".").split(":")
            return int(h)*3600+int(m)*60+float(s)
        a,b = map(sec,lines[1].split(" --> "))
        if not prev<=a<b<=count/24+.001:
            raise ValueError("字幕重叠、倒序或超长 "+lines[1])
        prev = b
    from director import captions as read_subs, check_rows
    for reason,a,b,s in check_rows(read_subs(target)):
        print(f"[字幕复查] {a:.3f}–{b:.3f} {reason} {s}，按原声核对")
    print(len(blocks),"条字幕通过时码检查")


def render(p, items, shots, font, preview, profile="heixiang-bef"):
    name = "preview" if preview else "final"
    dest = p/(name+".mp4")
    if not preview and any((p/name).exists() for name in ("final.srt", "final.qc.json")):
        raise ValueError("已有交付字幕或报告，请另存工程版本")
    if dest.exists():
        raise ValueError("请另存版本，保留已有 " + dest.name)
    tl = p/"assets/audio/timeline.json"
    if not preview and ((tl.exists() and json.loads(tl.read_text()).get("mock")) or any(
            "待填充本幕核心视觉" in f.read_text() for f in (p/"assets").glob("act*.js"))):
        raise ValueError("静音预演或占位幕禁止作为成片")
    base, cover = p/"base.mp4", p/"cover.jpg"
    count = inspect_video(base,True)[0]
    img = probe(cover)[0]
    if (img["width"],img["height"],img["codec_name"])!=(1920,1440,"mjpeg"):
        raise ValueError("请从工作台导出 4∶3 高清 JPG")
    attach_outro = False
    outro_frames = 0
    if profile == "feimao-bef":
        if FEIMAO_OUTRO_4X3.is_file():
            outro_frames = inspect_video(FEIMAO_OUTRO_4X3, True)[0]
            attach_outro = True
            if count + outro_frames > 7200:
                raise ValueError(f"成片含 4 秒统一片尾共 {(count + outro_frames)/24:.1f}s，超过 300s 上限")
        elif not preview:
            raise ValueError(f"缺少半只肥猫统一 4 秒 4:3 片尾母版，禁止无片尾或自造片尾出片：{FEIMAO_OUTRO_4X3}")
    with tempfile.TemporaryDirectory(dir=p) as tmp:
        wd = Path(tmp)
        captions(p,wd,count)
        if profile == "feimao-bef":
            write_feimao_ass(wd/"captions.srt", wd/"captions.ass")
        (wd/"fonts").mkdir()
        shutil.copyfile(font,wd/"fonts/heavy.otf")
        cmd = ["ffmpeg","-nostdin","-v","error","-filter_complex_threads","3","-i",base,"-i",cover]
        chain = ["[0:v:0]settb=1/24,setpts=N[v0]"]
        for i,s in enumerate(shots):
            x = items[s["id"]]
            a,b = s["start"],s["end"]
            cmd.extend(["-threads","2","-i",x["src"]])
            where = "0:0"
            period = f"gte(t,{a}/24)*lt(t,{b}/24)"
            if x["mode"]=="scene":
                chain.append(f"[{i+2}:v]trim=end_frame={b-a},settb=1/24,setpts=N+{a}[im{i}]")
            else:
                left = s.get("side",x["side"])=="左侧"
                portrait = s["id"].startswith("B")
                where = ("80" if left else "W-w-80")+(":H-h" if portrait else ":H-h-270")
                size = "850:1170" if portrait else "720:880"
                chain.append(f"[{i+2}:v]scale={size}:force_original_aspect_ratio=decrease,format=rgba[im{i}]")
            fx = f"[v{i}][im{i}]overlay={where}:enable='{period}'"
            font_arg = "font='PingFang SC'" if profile == "feimao-bef" else "fontfile=fonts/heavy.otf"
            text = f"drawtext={font_arg}:expansion=none:shadowx=2:shadowy=2:shadowcolor=black@0.7:"
            if s.get("label"):
                (wd/f"{i}.txt").write_text(s["label"],encoding="utf-8")
                fx += f",{text}textfile={i}.txt:fontsize=78:x=108:y=388:fontcolor=0xffedcb:enable='{period}'"
            top = 58 if x["mode"]=="scene" else 138
            fx += f",{text}text='AI 生成画面':fontsize=30:x=w-tw-80:y={top}:fontcolor=white:enable='{period}'"
            chain.append(fx+f"[v{i+1}]")
        if profile == "feimao-bef":
            chain.append(f"[v{len(shots)}]ass=captions.ass[text]")
        else:
            sub_style = "Fontname=Noto Sans CJK SC Black,FontSize=13,Outline=0.55,MarginV=17,Shadow=0.4"
            chain.append(f"[v{len(shots)}]subtitles=captions.srt:fontsdir=fonts:"
                         f"force_style='{sub_style}'[text]")
        if attach_outro:
            outro_idx = len(shots) + 2
            cmd.extend(["-i", str(FEIMAO_OUTRO_4X3)])
            chain.append("[text][1:v]overlay=0:0:enable='lt(t,0.5)',setsar=1,settb=1/24,setpts=PTS-STARTPTS[vmain]")
            chain.append("[0:a:0]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS[amain]")
            chain.append(f"[{outro_idx}:v:0]scale=1920:1440,fps=24,setsar=1,settb=1/24,setpts=PTS-STARTPTS[vout]")
            chain.append(f"[{outro_idx}:a:0]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS[aout]")
            chain.append("[vmain][amain][vout][aout]concat=n=2:v=1:a=1[v][a]")
            audio_map = ["-map","[a]","-c:a","aac","-b:a","192k","-ar","48000"]
        else:
            chain.append("[text][1:v]overlay=0:0:enable='lt(t,0.5)',setsar=1[v]")
            audio_map = ["-map","0:a:0","-c:a","copy"]
        cmd += ["-filter_complex",";".join(chain),"-map","[v]",*audio_map,"-map","1:v:0",
                "-map_metadata","0","-map_chapters","0","-c:v:0","libx264","-pix_fmt:v:0","yuv420p",
                "-preset","veryfast","-crf","16","-threads:v:0","6","-c:v:1","copy",
                "-disposition:v:1","attached_pic","-movflags","+faststart","cut.mp4"]
        sp.run(cmd,cwd=wd,check=True)
        report = verify(wd/"cut.mp4",base,preview,profile=profile,outro_frames=outro_frames)
        if not preview:
            try:
                if (p/"revision.json").exists():
                    from bef_revision import compare_cut
                    report["revision"] = compare_cut(p,wd/"cut.mp4")
                report["visual"] = audit(wd/"cut.mp4", p, profile, record=True,
                                         revision_of=report.get("revision",{}).get("approved"))
            except (OSError, ValueError):
                review = p/".bef"/(digest(wd/"cut.mp4")+".mp4")
                review.parent.mkdir(exist_ok=True)
                if not review.exists():
                    (wd/"cut.mp4").rename(review)
                print("保留待审样片", review)
                raise
        else:
            print("预览未作正式画面验收，禁止交付。")
        (wd/"cut.mp4").rename(dest)
        (p/(name+".qc.json")).write_text(json.dumps(report,ensure_ascii=False,indent=2))
        shutil.copyfile(wd/"captions.srt",p/(name+".srt"))
        print(dest)
