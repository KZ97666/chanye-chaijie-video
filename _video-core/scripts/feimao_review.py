"""Half-cat 16:9 review. All media stays local. A report never grants approval."""
import argparse
from collections import Counter
import hashlib
import json
import math
import re
from pathlib import Path
import subprocess as sp
import sys

# Local owner masters, in series order. No copies in the repository.
REFS = {
    'NV1': ('07-英伟达NVL72*.mp4', [2.4, 6.6, 65.1, 178.5]),
    'NV2': ('05-英伟达VeraRubin*.mp4', [2.4, 13, 22, 589.1]),
    'NV3': ('04-AI服务器拆解*.mp4', [210, 303.3, 497.7, 575.5]),
    'HW1': ('01-华为昇腾950*.mp4', [2.4, 6.6, 153.9, 555]),
    'HW2': ('02-华为昇腾950*.mp4', [22, 252, 316.2, 488.1]),
    'HW3': ('03-华为昇腾950*.mp4', [13, 106.2, 413.8, 544.2])
}


def frame(movie, at, width):
    from PIL import Image
    from io import BytesIO
    return Image.open(BytesIO(sp.check_output([
        'ffmpeg','-nostdin','-v','error','-ss',str(at),'-i',str(movie),
        '-frames:v','1','-vf',f'scale={width}:-2:flags=lanczos',
        '-f','image2pipe','-c:v','png','-']))).convert('RGB')


def board(source, out):
    from PIL import Image, ImageDraw
    out.mkdir(exist_ok=True, parents=True)
    for code,(pattern,times) in REFS.items():
        paths = list(source.glob(pattern))
        if len(paths)!=1:
            raise ValueError(f'{pattern} 要求唯一母版，找到 {len(paths)} 份')
        sheet=Image.new('RGB',(1440,862))
        draw=ImageDraw.Draw(sheet)
        for i,t in enumerate(times):
            x,y=i%2*720,i//2*431
            sheet.paste(frame(paths[0],t,720),(x,y+26))
            draw.text((x+14,y+5),f'{code}  /  {t} s',fill='white')
        sheet.save(out/(code+'.jpg'),quality=96)


def asset(root, name):
    f=(root/name).resolve()
    if not name or not f.is_file() or f.stat().st_size==0 or root.resolve() not in f.parents:
        raise ValueError('项目内找不到文件 '+str(name))
    return f


def file_hash(path):
    part=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(2**20), b''):
            part.update(chunk)
    return part.digest()


def digest(paths, root):
    h=hashlib.sha256()
    for path in sorted(set(paths)):
        h.update(str(path.relative_to(root)).encode()+b'\0')
        h.update(file_hash(path))
    return h.hexdigest()


def phone(entries, where):
    # Simultaneously visible spans in actual 1920 x 1080 coordinates.
    issues=[]
    prev=[]
    floors={'headline':96,'number':128,'label':60,'subtitle':64,'cover':88}
    if not isinstance(entries,list):
        raise ValueError(where+' 缺少文字清单')
    if sum(c['role']!='subtitle' for c in entries)>2:
        issues.append(where+' 画面信息超过两组')
    if sum(c['role']=='subtitle' for c in entries)>1:
        issues.append(where+' 字幕多行')
    for item in entries:
        x,y,w,h=item['box']
        role,txt=item['role'],item['text'].strip()
        size=item['px']
        if not all(math.isfinite(n) for n in [x,y,w,h,size]) or not txt or '\n' in txt:
            raise ValueError(where+' 文字/边界无效')
        if role not in floors or size<floors[role] or h<.72*size or w<=0:
            issues.append(where+' 字号/实测字高不足 '+txt)
        if len(txt)>(18 if role=='subtitle' else 12):
            issues.append(where+' 字数过多 '+txt)
        margin=621 if role=='cover' else 116
        if x<margin or x+w>1920-margin or y<54 or y+h>1040:
            issues.append(where+' 超出手机安全区 '+txt)
        if role=='subtitle':
            if y<898 or abs(x+w/2-960)>60:
                issues.append(where+' 字幕偏位 '+txt)
        elif role!='cover' and (y+h>870 or not 360<=x+w/2<=1560):
            issues.append(where+' 关键信息挤在边角或字幕带 '+txt)
        if any(x<r+16 and x+w>l-16 and y<b+16 and y+h>t-16 for l,t,r,b in prev):
            issues.append(where+' 字块相碰 '+txt)
        prev.append((x,y,x+w,y+h))
    return issues


ROUTES = ('studio','footage','simulation')
STILLS = {'.png','.jpg','.webp','.jpeg'}
MOVIES = {'.mov','.mp4','.mkv'}
LEGACY = re.compile(r'(?:^|[/_. -])(?:blender|cycles|d1)(?:$|[/_. -])|\.blend\d*$',re.I)


def production_errors(root):
    root=Path(root)
    errors=[]
    for pat in ('*','assets/**/*','scripts/**/*','blender/**/*'):
        for path in root.glob(pat):
            if not path.is_file():
                continue
            name=path.relative_to(root).as_posix()
            blocked=LEGACY.search(name)
            if path.suffix=='.py':
                blocked=blocked or re.search(r'\b(?:import\s+bpy|from\s+bpy|feimao_cycles_3d)\b',path.read_text())
            if blocked:
                errors.append('半只肥猫停用 Blender / Cycles / D1，另建干净工作副本并保留旧工程 '+name)
    return errors


def plate_image(path):
    from PIL import Image, ImageOps
    with Image.open(path) as raw:
        im=ImageOps.exif_transpose(raw).convert('RGB')
    if im.width<1200 or im.height<675:
        raise ValueError('原图不足 1200×675，禁止拿缩略图开工 '+str(path))
    return im


def lookdev(source, code, at, plate, out):
    from PIL import Image, ImageOps
    pattern,times=REFS[code]
    paths=list(source.glob(pattern))
    if len(paths)!=1 or at not in times:
        raise ValueError(f'{code} 需要唯一母版和同类参照秒数 {times}')
    im=plate_image(plate)
    ref=frame(paths[0],at,1920)
    out.mkdir(exist_ok=True,parents=True)
    for w,h in [(1920,1080),(360,203)]:
        sheet=Image.new('RGB',(w*2+8,h),'#262626')
        for j,image in enumerate((ref,im)):
            sheet.paste(ImageOps.pad(image,(w,h),method=3,color='black'),(j*(w+8),0))
        sheet.save(out/f'{plate.stem}-{code}-{at:g}-{w}.png')
    print('左为标杆，右为候选。须另看原图，未签收。原图 SHA256', file_hash(plate).hex())


def shot_inputs(root,shot,tag,design=False):
    errors=[]
    names=shot['assets']
    if any(LEGACY.search(v) for v in names):
        errors.append(tag+' 禁用旧制作路径 Blender / Cycles / D1')
    stills=[v for v in names if Path(v).suffix.lower() in STILLS]
    videos=[v for v in names if Path(v).suffix.lower() in MOVIES]
    scripts=[v for v in names if Path(v).suffix.lower() in {'.js','.mjs','.py'}]
    route=shot['route']
    if route=='studio':
        if shot.get('plate') not in stills:
            errors.append(tag+' 缺无字写实底材')
        elif not design:
            plate_image(asset(root,shot['plate']))
        if not videos and not any(v.endswith(('.js','.mjs')) for v in scripts):
            errors.append(tag+' 只有底图，缺独立运动源')
    if route=='footage' and not videos:
        errors.append(tag+' 必须登记原生运动视频')
    if route=='simulation' and (not scripts or stills or videos):
        errors.append(tag+' 仿真须提供逐帧演算代码，含实物底材请走 studio 或 footage')
    if design:
        return errors
    for video in videos:
        info=probe(asset(root,video))
        if not info or float(info.get('duration',0))<=0:
            errors.append(tag+' 运动视频无有效画面 '+video)
    return errors


def material_review(root,shots):
    """Validate optional first-plate record when present, without blocking dialog-approved flow."""
    plates={(s.get('plate'),s.get('benchmark')) for s in shots if s['route']=='studio'}
    if not plates:
        return []
    path=Path(root)/'review/first-plate.json'
    if not path.is_file():
        # Dialog-confirmed flow: verify any already-generated studio plates meet native resolution floor.
        for plate_rel,_ in plates:
            if not plate_rel:
                continue
            cand=Path(root)/plate_rel
            if cand.is_file():
                try:
                    plate_image(cand)
                except (OSError,ValueError) as exc:
                    return [str(exc)]
        return []
    try:
        record=json.loads(path.read_text())
        key=record['plate'],record['benchmark']
        if (key in plates and record['at'] in REFS[key[1]][1]
                and record['reviewer'] in ('owner',)
                and isinstance(record['material'],str) and len(record['material'].strip())>=10
                and file_hash(asset(root,key[0])).hex()==record['sha256']):
            plate_image(asset(root,key[0]))
            return []
    except (OSError,ValueError,TypeError,KeyError):
        pass
    return ['可选原图记录 review/first-plate.json 与当前原图版本不符，请更新或移除过期记录']


def cover_design(cover):
    errors=[]
    layout=cover.get('layout')
    if layout not in ('lower','negative-space','series'):
        errors.append('封面需按主体留白明确选择布局，不套默认版')
    if layout=='series':
        if not cover.get('series','').strip():
            errors.append('系列封面须有实际系列名')
    elif not cover.get('alternative','').strip() or cover['alternative'].strip()==cover['concept'].strip():
        errors.append('独立选题先比较两种不同主物或留白方案')
    if len(cover['text'])>2:
        errors.append('封面最多两行')
    return errors


def plate_signature(path):
    # A compact difference hash is insensitive to JPEG recompression and exposure.
    image=plate_image(path).convert('L').resize((25,16),3)
    pixels=image.tobytes()
    bits=0
    count=0
    for i,level in enumerate(pixels):
        if i%25:
            delta=level-pixels[i-1]
            bits=(bits<<1) | int(delta>2)
            count+=abs(delta)>5
    return bits if count>30 else None


def plan(root, data, design=False):
    from director import check_feimao_length
    errors=[]
    if isinstance(data['frames'],int) and data['frames']>0:
        try:
            check_feimao_length('feimao-3d',data['frames']/30)
        except ValueError as exc:
            errors.append(str(exc))
    cover=data['cover']
    errors+=cover_design(cover)
    if not 1<=cover['frames']<=18 or not isinstance(cover['frames'],int):
        errors.append('首帧封面须在 1–18 帧内')
    if not cover['text'] or any(e['role']!='cover' for e in cover['text']) or sum(len(e['text']) for e in cover['text'])>16:
        errors.append('封面只留主体和一个问题，合计不超过 16 字')
    errors+=phone(cover['text'],'封面')
    if not cover['concept'].strip() or not cover['difference'].strip():
        errors.append('交代封面构图及与上期的区别')
    files=[] if design else [asset(root,cover['image'])]
    refs=data['references']
    for key,ref in refs.items():
        if len(set(s.strip() for s in ref['features'] if s.strip()))<5 or not all(
                ref[k].strip() for k in ('model','source','date','rights','unknown','secondView')):
            errors.append(key+' 实物依据不完整')
        if ref['source'].strip()==ref['secondView'].strip() or '开工前替换' in ref['secondView']:
            errors.append(key+' 补充不同角度的结构依据')
    shots=data['shots']
    if not shots:
        raise ValueError('缺少分镜')
    start=cover['frames']
    durations=Counter()
    last={}
    used={}
    hashes={}
    file_seconds=Counter()
    backgrounds={}
    signatures={}
    model_time=Counter()
    for i,shot in enumerate(shots):
        tag=f'镜头 {i+1}'
        end=shot['end']
        if not isinstance(end,int) or end<=start:
            raise ValueError(tag+' 结束帧无效')
        if shot['benchmark'] not in REFS or shot['route'] not in ROUTES:
            errors.append(tag+' 缺少六期标杆或合法工艺')
        if shot['route']!='simulation' and shot.get('ref') not in refs:
            errors.append(tag+' 没有实物结构单')
        if not all(shot[k].strip() for k in ('subject','view','state','layout','background','action','result')):
            errors.append(tag+' 缺少主体、动作或结果')
        if (shot['action']==shot['result'] or shot['action'] in ('扫光','呼吸','闪光','平移','缩放','换字','推镜')
                or re.search('背景闪|呼吸光|静图[推拉平移缩放]|只换字|背景扫光|灯光闪|扫光划过',shot['action'])):
            errors.append(tag+' 缺乏有效动作')
        if end-start>120 or not start<=shot['first']<min(start+24,end):
            errors.append(tag+' 单段超过 4 秒或前 0.8 秒没有动作')
        if not shot['assets']:
            errors.append(tag+' 未登记资产')
        errors+=shot_inputs(root,shot,tag,design)
        if not design and shot['route']=='studio' and shot.get('plate') in shot['assets']:
            name=shot['plate']
            if name not in signatures:
                sig=plate_signature(asset(root,name))
                if sig is not None:
                    for other,bits in signatures.items():
                        if bits is not None and bin(sig^bits).count('1')<=10:
                            errors.append(tag+' 底材高度相似，核查是否换色或重编码复贴 '+other+' / '+name)
                signatures[name]=sig
        if shot['route']!='simulation':
            model=shot.get('modelId','').strip()
            if not model:
                errors.append(tag+' 缺少稳定的主体素材编号 modelId')
            model_time[model]+=end-start
        for v in shot['assets']:
            if design:
                if Path(v).suffix.lower() in STILLS | MOVIES:
                    file_seconds[v]+=end-start
                    if file_seconds[v]>180 or (v in used and start>used[v]):
                        errors.append(tag+' 分镜已安排重播或过度复用 '+v)
                    used[v]=end
                continue
            f=asset(root,v)
            files.append(f)
            if f.suffix.lower() not in ('.png','.jpg','.webp','.jpeg','.mov','.mp4','.mkv'):
                continue
            if f not in hashes:
                hashes[f]=file_hash(f)
            fingerprint=hashes[f]
            if fingerprint in used and start-used[fingerprint]>0:
                errors.append(tag+' 重播同一成片素材或底图 '+v)
            used[fingerprint]=end
            file_seconds[fingerprint]+=end-start
            if file_seconds[fingerprint]>180:
                errors.append(tag+' 同一画面文件累计超过 6 秒 '+v)
        if any(e['role']=='cover' for e in shot['text']):
            errors.append(tag+' 正文误用封面角色')
        errors+=phone(shot['text'],tag)
        key=tuple(shot[k] for k in ('subject','view','state'))
        if key in last:
            errors.append(tag+' 原样重放同一主体、视角与状态')
        last[key]=end
        if i>=2 and shots[i-2]['layout']==shots[i-1]['layout']==shot['layout']:
            errors.append(tag+' 连续三段重复构图')
        if i==0 or shot['background']!=shots[i-1]['background']:
            bg_start=start
            prior=backgrounds.get(shot['background'])
            if prior is not None and start-prior<900:
                errors.append(tag+' 相同环境机位离开后 30 秒内重复使用')
        backgrounds[shot['background']]=end
        if end-bg_start>180:
            errors.append(tag+' 同一具体背景连续超过 6 秒')
        durations[(shot['subject'],shot['view'])]+=end-start
        start=end
    if not isinstance(data['frames'],int) or start!=data['frames']-120:
        errors.append('分镜须覆盖至最后四秒片尾之前')
    total=start-cover['frames']
    if total>=1800 and any(t>total*.20 for t in model_time.values()):
        errors.append('同一主体素材累计超过正文 20%，请补充不同实体或子组件')
    if total>=900:
        if max(durations.values())>min(360,total*.15):
            errors.append('同一主体同视角累计超过 12 秒或正文 15%')
        for a in range(cover['frames'],start-899,30):
            group=[s for j,s in enumerate(shots) if s['end']>a and
                   (shots[j-1]['end'] if j else cover['frames'])<a+900]
            if sum(s['route']!='simulation' for s in group)>=5 and len({
                    s.get('modelId') for s in group if s['route']!='simulation'})<3:
                errors.append(f'{a/30:.1f}s 起 30 秒内不足三种实物主体素材')
                break
            if len({(s['subject'],s['view']) for s in group})<4 or len({s['background'] for s in group})<3:
                errors.append(f'{a/30:.1f}s 起 30 秒内不足四种主体视角或三处具体环境')
                break
    return errors,files


def review_matches(note, version):
    return (note.get('sha256')==version and note.get('reviewer') in ('owner',)
            and all(isinstance(note.get(k),str) and len(note[k].strip())>=6
                    for k in ('authorization','material','mobile','motion','audio','cover','variety')))


def validate(root, require=False, *, pilots_only=False):
    root=Path(root).resolve()
    try:
        index=asset(root,'visual-plan.json')
        data=json.loads(index.read_text())
        errors,files=plan(root,data,design=pilots_only)
        errors+=production_errors(root)
        errors+=material_review(root,data['shots'])
        timeline=root/'assets/audio/timeline.json'
        if timeline.is_file():
            timing=json.loads(timeline.read_text())
            if 'total_duration' in timing and not timing.get('mock'):
                from director import check_feimao_length
                check_feimao_length('feimao-3d',timing['total_duration'],timeline=True)
            if (require or pilots_only) and timing.get('mock'):
                errors.append('离线试排不得作为三支带原声样片或整片依据')
            if 'cover_dur' in timing and round(float(timing['cover_dur'])*30)!=data['cover']['frames']:
                errors.append('封面与原声时间轴不一致，请保留已锁定原声并校准分镜')
        if not (require or pilots_only):
            return errors
        for key in ('opening','mechanism','ending'):
            if not isinstance(data['pilots'].get(key),str):
                errors.append('缺少运动样片 '+key)
        if errors:
            return errors
        files.append(index)
        for key in ('opening','mechanism','ending'):
            clip=asset(root,data['pilots'][key])
            files.append(clip)
            if clip.suffix.lower() not in ('.mov','.mp4','.mkv'):
                errors.append(key+' 必须提交运动样片')
                continue
            info=probe(clip)
            if not (info['width']==1920 and info['height']==1080 and
                    rate(info)==30 and float(info['duration'])>=3 and info['has_audio']):
                errors.append(key+' 样片须原生 1080p30，至少三秒且含原声音轨')
        if len({file_hash(p) for p in files[-3:]})<3:
            errors.append('三段样片重复')
        pilots=files[-3:]
        # Bind the actual pilot outputs, the cover and the material decision.
        # Future act files must neither be required now nor invalidate an unchanged pilot.
        pilot_files=[index,asset(root,data['cover']['image']),*pilots]
        decision=root/'review/first-plate.json'
        if decision.is_file():
            pilot_files.extend([decision,asset(root,json.loads(decision.read_text())['plate'])])
        if timeline.is_file():
            pilot_files.append(timeline)
        pilot_key=digest(pilot_files,root)
        marker=root/'review/pilots.approved'
        note=json.loads(marker.read_text()) if marker.is_file() else {}
        print('三支样片版本',pilot_key)
        invalid_media=bool(errors)
        if not invalid_media:
            from visual_check import analyse
            checks={}
            for name,clip in zip(('opening','mechanism','ending'),pilots):
                for flag in analyse(clip,strict=True)['flags']:
                    label=f"{name}-{flag['start']:.2f}-{flag['end']:.2f}"
                    checks[label]=flag['reason']
            for label,reason in checks.items():
                detail=note.get('recheck',{}).get(label,'')
                if (not isinstance(detail,str) or len(detail.strip())<10 or
                    list(note.get('recheck',{}).values()).count(detail)>1):
                    errors.append(label+' '+reason+'，需逐段复核具体运动与遮挡')
        if pilots_only or errors:
            return errors
        if marker.is_file():
            files.append(marker)
        for pat in ('review/first-plate.json','assets/audio/*.mp3','assets/audio/*.wav','assets/bgm/*','*.py','assets/**/*.js','assets/**/*.py','scripts/**/*.py','blender/**/*.py',
                    'compositions/**/*.html','index.html','assets/tex/**/*','assets/img/**/*',
                    'assets/clips/gateA_*.png','gateA/*.png','assets/audio/timeline.json'):
            files.extend(p for p in root.glob(pat) if p.is_file() and '_vs_benchmark' not in p.name)
        key=digest(files,root)
        print('整片工程版本',key)
        return errors
    except (OSError,ZeroDivisionError,ValueError,KeyError,TypeError,AttributeError,IndexError,sp.SubprocessError) as e:
        return ['visual-plan.json 或审片证据无效 '+str(e)]


def rate(info):
    from fractions import Fraction
    return Fraction(info['avg_frame_rate'])


def probe(path):
    streams=json.loads(sp.check_output(['ffprobe','-v','error',
        '-show_entries','stream=codec_type,width,height,duration,avg_frame_rate','-of','json',str(path)]))['streams']
    video=next((s for s in streams if s['codec_type']=='video'),{})
    return dict(video,has_audio=any(s['codec_type']=='audio' for s in streams))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--plate',type=Path)
    parser.add_argument('--benchmark',choices=REFS)
    parser.add_argument('--at',type=float)
    parser.add_argument('--board',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--project',type=Path)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--pilots',action='store_true',help='仅验三支样片，未制作的分幕文件不参与')
    modes.add_argument('--release',action='store_true')
    modes.add_argument('--design',action='store_true',help='出图前只查分镜、查证、文字、动作和复用计划')
    parser.add_argument('--phone',type=Path)
    parser.add_argument('--times',nargs='+',type=float)
    a=parser.parse_args()
    if a.plate:
        if not (a.board and a.out and a.benchmark and a.at is not None):
            parser.error('--plate 需要 --board --benchmark --at --out')
        lookdev(a.board,a.benchmark,a.at,a.plate,a.out)
    elif a.board and a.out:
        board(a.board,a.out)
    elif a.phone and a.out and a.times:
        a.out.mkdir(exist_ok=True,parents=True)
        for t in a.times:
            image=frame(a.phone,t,1920)
            image.save(a.out/f'{t:g}-native.png')
            image.resize((360,203),3).save(a.out/f'{t:g}-360.png')
            if t==0:
                image.crop((555,0,1365,1080)).resize((270,360),3).save(a.out/'center-3x4.png')
    elif a.project:
        if a.design:
            try:
                errors,_=plan(a.project,json.loads(asset(a.project,'visual-plan.json').read_text()),design=True)
                errors+=production_errors(a.project)
            except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError) as e:
                sys.exit('分镜无效 '+str(e))
        else:
            errors=validate(a.project,a.release,pilots_only=a.pilots)
        if errors:
            sys.exit('\n'.join(errors))
        print('分镜资料检查完成，画面与声音另行实核')
    else:
        parser.error('请提供 --project 或 --board/--phone 与 --out，手机抽帧另需 --times')


if __name__=='__main__':
    main()
