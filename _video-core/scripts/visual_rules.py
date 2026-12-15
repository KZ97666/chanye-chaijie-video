"""Shared editorial preflight. Names, literal copy and measured pixels are separate signals."""
from difflib import SequenceMatcher
from hashlib import sha256
from pathlib import Path
import re

TOKEN = re.compile(r"""//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`""")
IMAGE = re.compile(r'\b(drawPhoto|drawImage|drawBitmap|drawStill|drawPicture|drawPNG)\s*\(',re.I)
# Line drawing, subtitles, wipes, sparks, shadows, camera movement and badges
# alone cannot demonstrate that an object or relationship has changed.
ACTION = re.compile(r'\b(draw(?:RackMatrixExpand|TrackLaps|DetourMap|'
                    r'Exploded\w*|Mechanism\w*|Simulation\w*|Video\w*|Waveform\w*|Chart\w*)|'
                    r'renderVideo|requestVideoFrameCallback|putImageData|updatePhysics)\s*\(')
CAMERA = re.compile(r'\b(?:zoom\w*|pan[XY]|kenBurns\w*|translate|scale|rotate|transform|setTransform)\b',re.I)
CARDS = re.compile(r'\b(drawCenteredCard|drawKpiCard|drawMetricCard|drawInfoCard|drawSlide|drawBulletList)\s*\(',re.I)
TIME = re.compile(r'\b(?:lt|gt|p|t|time|elapsed|progress|frame)\b')


def scrub(src):
    return TOKEN.sub(lambda m: " " if m[0].startswith("/") else " STRING ",src)


def structure(src):
    code = re.sub(r'\b\d+(?:\.\d+)?\b', '#',scrub(src))
    return sha256(re.sub(r'\s+','',code).encode()).hexdigest()


def inspect_act(src, name):
    code = scrub(src)
    errors, warnings = [], []
    if "待填充本幕核心视觉" in src:
        errors.append(f"[PLACEHOLDER] {name} 仍是脚手架占位幕")
    if re.search(r'\b(?:kenBurns|zoompan)\w*\s*\(',code,re.I):
        errors.append(f"[NO_STATIC_PAN_PPT] {name} 使用图片运镜代替主体动作")
    # Scope the common registerAct format per act, so one valid act cannot clear another.
    for block in re.split(r'\bregisterAct\s*\(',code):
        if CARDS.search(block):
            errors.append(f"[PPT_MASTER] {name} 使用汇报卡片或大纲母版")
        if len(re.findall(r'\b(?:fillRoundRect|roundRect)\s*\(',block))>=3:
            warnings.append(f"[BOX_REVIEW] {name} 复核是否为并排指标框或多列卡片")
        if not IMAGE.search(block):
            continue
        video = re.search(r'\bdrawImage\s*\(\s*(?:\w+\.)*(?:video\w*|\w+Video|canvas|frames\s*\[)',block,re.I)
        if video or ACTION.search(block):
            continue
        moves = CAMERA.search(block) or re.search(r'\bdraw(?:Image|Photo|Still|Picture|PNG|Bitmap)\s*\([^;]{1,350}\b(?:lt|gt|t|p|progress|time|elapsed|frame)\b',block)
        if moves or not TIME.search(block):
            errors.append(f"[NO_STATIC_PAN_PPT] {name} 检出静图或图片变换，未识别到主体动作。换实拍、动态拆解或审查自定义绘制")
        else:
            warnings.append(f"[STILL_REVIEW] {name} 逐镜确认主体动作，文字、呼吸光、划线均不能替代")
    return errors,warnings


def layout_risks(project):
    """Review cues, never an automatic aesthetic verdict. Include custom JS shot files."""
    findings = {}
    for path in sorted((Path(project)/"assets").glob("*.js")):
        if not re.fullmatch(r"(?:act.*|.*part[-_]?\d+|scene-director.*)\.js",path.name,re.I):
            continue
        code = scrub(path.read_text(encoding="utf-8"))
        count = lambda pattern: len(re.findall(pattern,code,re.I))
        plates = count(r"\b(?:drawCgiPlate|drawPhoto|drawStill|drawPicture)\s*\(")
        labels = count(r"\b(?:drawHeader|drawTitle|drawKPI|drawMetric|drawOdometer|fillText)\s*\(")
        if (plates and labels) or plates >= 3:
            findings["layout-"+path.name] = (
                f"检测到 {plates} 处底图调用、{labels} 处标题或数据调用。逐段静音并遮字，"
                "写清主体或关系如何变化。换图、灯光、换文案不能代替演示。")
        if not path.name.startswith("act") and CARDS.search(code):
            findings["cards-"+path.name] = "自定义分段包含卡片或大纲，核对连续画面的论证过程"
    return findings


def acts(project):
    return sorted((Path(project)/"assets").glob("act*.js"),
                  key=lambda f: re.sub(r"\d+",lambda m:m[0].zfill(8),f.name))


def shape(project):
    return [structure(f.read_text(encoding="utf-8")) for f in acts(project)]


def repeated(signatures):
    return any(a==b==c for a,b,c in zip(signatures,signatures[1:],signatures[2:]))


def compare(current,old):
    """Find the same source skeleton or a similar sequence of layout histograms."""
    a,b = current.get("acts",[]),old.get("acts",[])
    results = []
    if a and b:
        similarity = SequenceMatcher(None,a,b,autojunk=False).ratio()
        if similarity>=.8:
            results.append("分幕结构重合 %.0f%%"%(100*similarity))
    entrances = current.get("entrances",[])
    if len(entrances)>=2 and entrances==old.get("entrances"):
        results.append("人物出场次序和起止帧照搬旧片")
    x,y = current.get("layout",[]),old.get("layout",[])
    if len(x)==len(y) and len(x)>=12:
        scores = [sum(i*j for i,j in zip(u,v))/10000 for u,v in zip(x,y)]
        if sum(s>.91 for s in scores)>=.80*len(scores):
            results.append("多数时段构图和出现顺序高度相似")
    return results
