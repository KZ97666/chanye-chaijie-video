"""Offline preparation and verification of per-job viewing notes. Never certifies viewing."""
import argparse, hashlib, json, shutil, subprocess
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
LIB = KIT / "references"
CAT = json.loads((KIT / "references/标杆.json").read_text())
FIELDS = ("画面先后", "实听口播与停顿", "本集如何改用")
TIP = f'请先运行 python3 "{Path(__file__).resolve()}" prepare "工程路径" --title "本集短题" --ref 专项编号，实看实听后填开工记录。'

def check(ok, msg):
    if not ok:
        raise SystemExit(msg)

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    return h.hexdigest()

def folder(job):
    return job.with_name(job.name + ".对标")

def info(n):
    v = CAT[n]
    p = LIB / "标杆片" / v["file"]
    check(p.is_file() and digest(p) == v["sha256"], f"标杆 {n} 缺失或版本已变。停止，核对 {p} 与登记值。")
    return p

def required(n):
    check(n in CAT and n != "01", "请选择 03、05、10、13、15 中的一集专项片")
    for ep, segs in (("01",CAT["01"]["segments"][:2]), (n,CAT[n]["segments"])):
        p = info(ep)
        for start,end,key,*_ in segs:
            yield dict(片号=ep,文件=str(p),sha256=CAT[ep]["sha256"],秒=[start,end],原帧秒=key)

def prepare(job, title, n):
    check(title.strip(), "题名为空")
    dst = folder(job)
    check(not dst.exists(), f"已有对标记录，继续核对或使用新版本目录。{dst}")
    ff = shutil.which("ffmpeg") or str(Path.home()/".local/bin/ffmpeg")
    check(Path(ff).is_file(), "缺少本机 FFmpeg，停止。")
    rows = list(required(n))
    import tempfile
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        d=Path(tmp)
        for r in rows:
            a,b = r["秒"]
            stem = f'{r["片号"]}_{a}-{b}'
            def extract(sec, *args):
                subprocess.run([ff,"-nostdin","-v","error","-xerror","-n","-ss",str(sec),"-i",r["文件"],*args],check=True)
            extract(r["原帧秒"],"-frames:v","1", str(d/(stem+".png")))
            extract(a,"-t",str(b-a),"-vn","-ac","1","-ar","24000",str(d/(stem+".wav")))
            count = 2*(b-a)
            cols = next((x for x in (6,8,5,4,7,9,10) if count%x == 0),6)
            extract(a,"-vf",f"fps=2,trim=end_frame={count},scale=180:320,tile={cols}x{(count+cols-1)//cols}:color=black","-frames:v","1","-q:v","2", str(d/(stem+".jpg")))
            r.update(dict.fromkeys(FIELDS,""))
        doc = dict(工程=str(job),题名=title,专项=n,片段=rows,本集避免照搬="",已逐段实看实听=False)
        (d/"开工.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n")
        d.rename(dst)
    print(LIB/"标杆放映室.html",dst/"开工.json",sep="\n")
    print("仅备好材料。逐段看原片或连续帧、审原尺寸 PNG、实听 WAV，补记观察后才可开工。")

def verify(job, title=None, record=None):
    job = Path(job).expanduser().resolve()
    p = record or folder(job)/"开工.json"
    check(p.is_file(), TIP)
    try:
        doc=json.loads(p.read_text())
        check(doc["工程"] == str(job) and doc["题名"].strip() and (title is None or doc["题名"]==title),"工程或题名不符，不能沿用别集记录")
        req=list(required(doc["专项"]))
        check(len(doc["片段"])==len(req),"缺标杆片段")
        seen=set()
        for r,spec in zip(doc["片段"],req):
            # Previously prepared jobs can still refer to the original local library.
            previous = Path.home() / "Movies/指标老掌柜/制作标准/标杆片" / CAT[spec["片号"]]["file"]
            if r.get("文件") == str(previous) and previous.is_file() and digest(previous) == spec["sha256"]:
                spec["文件"] = str(previous)
            check(all(r.get(k)==v for k,v in spec.items()), "标杆片源或时间段不符")
            for key in FIELDS:
                val=r[key].strip()
                check(len(val)>=6 and not any(w in val for w in ("待填","未看","未听","未验","占位")) and val not in seen, f"请补写具体观察，每段分别填 {key}。{p}")
                seen.add(val)
        check(doc["已逐段实看实听"] is True and len(doc["本集避免照搬"].strip())>=4, "请实看实听，说明本集不复用什么，再确认记录")
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise SystemExit(f"开工记录格式不完整 {p} {e}")
    return p

def notes(job):
    p=folder(job)/"开工.json"
    check(p.is_file(),TIP)
    doc=json.loads(p.read_text())
    check(doc.get("已逐段实看实听") is False,"已有确认记录，勿覆盖")
    for row in doc["片段"]:
        print(row["片号"],row["秒"],"秒，请先看完并听完该段。")
        for key in FIELDS:
            row[key]=input(key+"  ").strip()
    doc["本集避免照搬"]=input("本集避免照搬  ").strip()
    doc["已逐段实看实听"]=input("已逐段实看实听请填 y  ").strip()=="y"
    if not doc["已逐段实看实听"]:
        raise SystemExit("停止，未确认观看。")
    tmp=p.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n")
    try:
        verify(job,record=tmp)
        tmp.replace(p)
    finally:
        tmp.unlink(missing_ok=True)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="cmd", required=True)
    pr=sub.add_parser("prepare")
    pr.add_argument("job",type=Path)
    pr.add_argument("--title",required=True)
    pr.add_argument("--ref",choices=list(CAT)[1:],required=True)
    sub.add_parser("verify").add_argument("job",type=Path)
    sub.add_parser("list")
    sub.add_parser("notes").add_argument("job",type=Path)
    args=ap.parse_args()
    if args.cmd=="prepare":
        prepare(args.job.expanduser().resolve(),args.title,args.ref)
    elif args.cmd=="notes":
        notes(args.job.expanduser().resolve())
    elif args.cmd=="verify":
        print("片源和记录完整。实际观看由记录人负责。",verify(args.job))
    else:
        for n,v in CAT.items():
            print(n,v["name"],v["tag"], info(n))
            for a,b,_,t,*_ in v["segments"]:
                print(f"  {a}–{b} 秒  {t}")
