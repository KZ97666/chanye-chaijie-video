"""Half-cat 16:9 review. All media stays local. A report never grants approval."""
import argparse
from collections import Counter
import hashlib
import json
import math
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


def plan(root, data):
    errors=[]
    if (data.get('model'),data.get('effort'))!=('Gemini Neon','High'):
        errors.append('Antigravity 应选 Gemini Neon / High，禁止代换')
    cover=data['cover']
    if not 1<=cover['frames']<=18 or not isinstance(cover['frames'],int):
        errors.append('首帧封面须在 1–18 帧内')
    if not cover['text'] or any(e['role']!='cover' for e in cover['text']) or sum(len(e['text']) for e in cover['text'])>16:
        errors.append('封面只留主体和一个问题，合计不超过 16 字')
    errors+=phone(cover['text'],'封面')
    if not cover['concept'].strip() or not cover['difference'].strip():
        errors.append('交代封面构图及与上期的区别')
    files=[asset(root,cover['image'])]
    refs=data['references']
    for key,ref in refs.items():
        if len(set(s.strip() for s in ref['features'] if s.strip()))<5 or not all(
                ref[k].strip() for k in ('model','source','date','rights','unknown')):
            errors.append(key+' 实物依据不完整')
    shots=data['shots']
    if not shots:
        raise ValueError('缺少分镜')
    start=cover['frames']
    durations=Counter()
    last={}
    used={}
    hashes={}
    file_seconds=Counter()
    for i,shot in enumerate(shots):
        tag=f'镜头 {i+1}'
        end=shot['end']
        if not isinstance(end,int) or end<=start:
            raise ValueError(tag+' 结束帧无效')
        if shot['benchmark'] not in REFS or shot['route'] not in ('cycles','footage','simulation'):
            errors.append(tag+' 缺少六期标杆或合法工艺')
        if shot['route']!='simulation' and shot.get('ref') not in refs:
            errors.append(tag+' 没有实物结构单')
        if not all(shot[k].strip() for k in ('subject','view','state','layout','background','action','result')):
            errors.append(tag+' 缺少主体、动作或结果')
        if shot['action']==shot['result'] or shot['action'] in ('扫光','呼吸','闪光','平移','缩放','换字','推镜'):
            errors.append(tag+' 缺乏有效动作')
        if end-start>120 or not start<=shot['first']<min(start+24,end):
            errors.append(tag+' 单段超过 4 秒或前 0.8 秒没有动作')
        if not shot['assets']:
            errors.append(tag+' 未登记资产')
        for v in shot['assets']:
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
        if end-bg_start>180:
            errors.append(tag+' 同一具体背景连续超过 6 秒')
        durations[(shot['subject'],shot['view'])]+=end-start
        start=end
    if not isinstance(data['frames'],int) or start!=data['frames']-120:
        errors.append('分镜须覆盖至最后四秒片尾之前')
    total=start-cover['frames']
    if total>=900:
        if max(durations.values())>min(360,total*.15):
            errors.append('同一主体同视角累计超过 12 秒或正文 15%')
        for a in range(cover['frames'],start-899,30):
            group=[s for j,s in enumerate(shots) if s['end']>a and
                   (shots[j-1]['end'] if j else cover['frames'])<a+900]
            if len({(s['subject'],s['view']) for s in group})<4 or len({s['background'] for s in group})<3:
                errors.append(f'{a/30:.1f}s 起 30 秒内不足四种主体视角或三处具体环境')
                break
    return errors,files


def validate(root, require=False):
    root=Path(root).resolve()
    try:
        index=asset(root,'visual-plan.json')
        data=json.loads(index.read_text())
        errors,files=plan(root,data)
        timeline=root/'assets/audio/timeline.json'
        if timeline.is_file():
            timing=json.loads(timeline.read_text())
            if 'cover_dur' in timing and round(float(timing['cover_dur'])*30)!=data['cover']['frames']:
                errors.append('封面与原声时间轴不一致，请保留已锁定原声并校准分镜')
        if not require:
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
        if any(s['route']=='cycles' for s in data['shots']):
            from blender_3d_guard import find_blender_scripts,find_gate_a_images
            if not find_blender_scripts(root) or len(find_gate_a_images(root))<2:
                errors.append("真 3D 缺工程脚本或接触前后原图")
        pilots=files[-3:]
        for pat in ('assets/audio/*.mp3','assets/audio/*.wav','assets/bgm/*','*.py','assets/**/*.js','assets/**/*.py','scripts/**/*.py','blender/**/*.py',
                    'compositions/**/*.html','index.html','assets/tex/**/*','assets/img/**/*',
                    'assets/clips/gateA_*.png','gateA/*.png','assets/audio/timeline.json'):
            files.extend(p for p in root.glob(pat) if p.is_file() and '_vs_benchmark' not in p.name)
        key=digest(files,root)
        print('审片版本',key)
        marker=root/'gateA.approved'
        note=json.loads(marker.read_text()) if marker.is_file() else {}
        invalid_media=bool(errors)
        if (note.get('sha256')!=key or note.get('reviewer') not in ('owner','Codex') or
            not all(isinstance(note.get(k),str) and len(note[k].strip())>=6
                    for k in ('authorization','material','mobile','motion','audio'))):
            errors.append('本版缺少审片授权与逐项结论。空文件、旧版记录和 --approved 均无效')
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
                    list(note['recheck'].values()).count(detail)>1):
                    errors.append(label+' '+reason+'，需逐段复核具体运动与遮挡')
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
    parser.add_argument('--board',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--project',type=Path)
    parser.add_argument('--release',action='store_true')
    parser.add_argument('--phone',type=Path)
    parser.add_argument('--times',nargs='+',type=float)
    a=parser.parse_args()
    if a.board and a.out:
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
        errors=validate(a.project,a.release)
        if errors:
            sys.exit('\n'.join(errors))
        print('分镜资料检查完成，画面、声音与模型设置另行实核')
    else:
        parser.error('请提供 --project 或 --board/--phone 与 --out，手机抽帧另需 --times')


if __name__=='__main__':
    main()
