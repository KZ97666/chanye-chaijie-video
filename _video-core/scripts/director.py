"""离线检查台本、时间轴、字幕与候选片。只读工程，输出到标准输出。"""
import argparse
from pathlib import Path
import html
import json
import math
import re
import subprocess
import sys

BRANDS = {'feimao-3d':'半只肥猫','feimao-bef':'半只肥猫','heixiang-bef':'逻辑黑箱',
          'feimao-short':'逻辑黑箱','panghu':'胖虎的花房','feimao-full':'逻辑黑箱'}
SAMPLE_CPM={'heixiang-bef':278.0,'feimao-bef':288.9,'feimao-full':278.0,'feimao-short':281.5,'feimao-3d':288.9,'panghu':321.0}
GUIDE = r'怎么看|看什么|怎么盯|盯什么|盯住看|接着看三件事|第[一二三四五六七八九十几\d]+张图|今天.{0,5}带你|今天只看|今天咱们|原作者|原教程|原文'
NUMBER = r'\d+(?:\.\d+)?%?|[一二三四五六七八九十百千万两零点]+[亿万千百块元成倍个台颗柜]|百分之[一二三四五六七八九十百零点]+'
FLAGS = [('删导读或幕后说明', GUIDE), ('亲历须有本人的记录', r'我(?:自己|亲自)?(?:实测|测了|试了|查了|采访|花了|去了|翻了)'),
         ('换成明确日期或给出处', r'前几天|去年|今年|明年|这个月|上个月|最新|上周'),
         ('核实范围与条件',r'只有.{0,8}能做|全球最|第一大|唯一|必然|直接反超|绝对|腰斩|现金流|净赚|垄断')]
FEIMAO_LIMIT_SECONDS = 300
# The voice timeline already includes its lead-in, inter-segment gaps and tail.
# Only the wide format appends an additional outro.
FEIMAO_OUTRO = {'feimao-3d':4, 'feimao-bef':0}


def check_feimao_length(profile, seconds, *, timeline=False):
    if profile not in FEIMAO_OUTRO:
        return
    total=float(seconds)+(FEIMAO_OUTRO[profile] if timeline else 0)
    if not math.isfinite(total) or total <= 0:
        raise ValueError('片长无效，请核对时间轴')
    if total > FEIMAO_LIMIT_SECONDS:
        raise ValueError(f'半只肥猫新片含首尾 {total:.3f} 秒，超过 5 分钟上限。'
                         '先删重复解释、无关背景和次要例子，保留关键条件、证据与结论。禁止提速或截尾。')


def estimate_feimao(profile, sections, cfg):
    voice=sum(max(1.8,round(len(clean(s['text']))*60/SAMPLE_CPM[profile],2)) for s in sections)
    return round(voice + cfg['cover_dur'] + max(0,len(sections)-1)*cfg['gap']
                 + cfg['tail_pad'] + FEIMAO_OUTRO[profile],2)


def clean(s):
    return re.sub(r'[^\w%\u4e00-\u9fff]', '', s)
def issues(body):
    out=[]
    for s in re.split(r'[。！？\n]',body):
        for name,pat in FLAGS:
            if re.search(pat,s): out.append([name,s.strip()])
        if len(re.findall(NUMBER,s)) >= 3: out.append(['多个数字，分清对象与单位',s.strip()])
    return out

def captions(f):
    raw=f.read_text(encoding='utf-8-sig')
    if f.suffix=='.js':
        return json.loads(raw.split('=',1)[1].strip().rstrip(';'))
    def seconds(t):
        h,m,s=t.replace(',','.').split(':')
        return int(h)*3600+int(m)*60+float(s)
    rows=[]
    for block in re.split(r'\n\s*\n',raw.strip()):
        lines=block.splitlines()
        if len(lines)<3: raise ValueError('SRT 缺行')
        a,b=lines[1].split(' --> ')
        rows.append([seconds(a),seconds(b),''.join(lines[2:])])
    return rows

def check_rows(rows):
    prev=0
    for a,b,x in rows:
        s=html.unescape(re.sub('<[^>]+>','',x)).strip()
        dur=round(b-a,3)
        n=len(clean(s))
        reason=''
        if not (math.isfinite(a) and math.isfinite(b) and 0<=a<b) or a<prev-.001:
            reason='时码重叠或无效'
        elif dur<.45 and n>=4: reason='闪字'
        elif n>=6 and n/dur>10: reason='读速偏高'
        if reason: yield [reason,a,b,s]
        prev=b

def media(file):
    spec=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',file]))
    v=next(s for s in spec['streams'] if s['codec_type']=='video' and not s.get('disposition',{}).get('attached_pic'))
    res={'画幅':[v['width'],v['height']],'帧率':v['avg_frame_rate'],'片长秒':float(spec['format']['duration'])}
    if not any(s['codec_type']=='audio' for s in spec['streams']): return dict(res,警报='无声轨')
    p=subprocess.run(['ffmpeg','-nostdin','-nostats','-hide_banner','-i',file,'-map','0:a:0','-af',
        'ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True)
    tail=p.stderr.split('Summary:')[-1]
    for label,key in [('I','LUFS'),('LRA','LRA'),('Peak','dBTP')]:
        m=re.search(r'\b'+label+r':\s+([-\d.inf]+)',tail)
        if not m or not math.isfinite(float(m[1])): return dict(res,警报='静音或无法测量')
        res[key]=float(m[1])
    if not -16.5<=res['LUFS']<=-14.5 or res['dBTP']>-1: res['警报']='复核响度或真峰值'
    return res

def report(p,profile=None,movie=None,cap=None):
    from vo_batch import parse_script_sections
    timeline=p/'assets/audio/timeline.json'
    data=json.loads(timeline.read_text()) if timeline.exists() else {}
    segs=data.get('segments',[])
    profile=profile or data.get('profile')
    notes=[]
    if profile not in BRANDS: raise ValueError('请指定 --profile')
    if data.get('profile',profile)!=profile: notes.append('指定账号与声音时间轴不匹配')
    result={'账号':BRANDS[profile],'预设':profile,'提醒':notes}
    if data:
        from vo_batch import HEIXIANG_PROFILES, HEIXIANG_VOICE, FEIMAO_BEF_PROFILES, FEIMAO_BEF_VOICE
        if profile in HEIXIANG_PROFILES and any(data.get(k)!=HEIXIANG_VOICE[k]
                for k in ('speaker','model','api_version')):
            notes.append('此时间轴非当前大壹 3.0 配置或记录不完整。旧片保留原声，新配音另开目录。')
        if profile in FEIMAO_BEF_PROFILES and any(data.get(k)!=FEIMAO_BEF_VOICE[k]
                for k in ('speaker','model','api_version')):
            notes.append('此时间轴非当前刘飞 3.0 配置或记录不完整。旧片保留原声，新配音另开目录。')
    script=p/'script.md'
    if not script.exists() and not segs and not movie: raise ValueError('缺台本、时间轴及视频')
    if script.exists():
        sections=parse_script_sections(str(script))
        body=''.join(s['text'] for s in sections)
        result.update(文稿段数=len(sections),正文字符=len(clean(body)),首句=re.split('[。！？]',body)[0],
                      送审句=issues(body))
        # 单条同预设样片实测值。改文案且重新配音后由本片时间轴取代。
        sample=SAMPLE_CPM.get(profile)
        if sample and (not data or not notes):
            result['样本粗估']={'段内字符每分':sample,'旁白秒':round(len(clean(body))*60/sample,1),
                              '首段秒':round(len(clean(sections[0]['text']))*60/sample,1)}
        if segs and len(segs)!=len(sections): notes.append('旁白分段数与现稿不同，核对合段和版本')
        if segs and clean(body)!=clean(''.join(s['text'] for s in segs)): notes.append('时间轴文本与台本不同，复核版本')
    if segs:
        result['声音段']=[[s['label'],s['start'],s['end']] for s in segs]
        result['字时异常']=[[w['word'],w['start'],w['end']] for s in segs for w in s.get('words',[])
            if 0<len(clean(w['word']))<=2 and w['end']-w['start']>1.5]
        if data.get('mock'): notes.append('静音试排，不能用作成片或实测速率')
        else:
            duration=sum(s['end']-s['start'] for s in segs)
            if duration>0: result['段内每分钟字符']=round(sum(len(clean(s['text'])) for s in segs)*60/duration,1)
    if cap is None:
        candidates=['captions.srt','assets/captions.js'] if profile in ('heixiang-bef','feimao-bef') else ['assets/captions.js','captions.srt']
        cap=next((p/f for f in candidates if (p/f).is_file()),None)
    if cap:
        rows=captions(cap)
        result.update(字幕来源=cap.name,字幕数=len(rows),字幕疑点=list(check_rows(rows)))
        if not rows: notes.append('无字幕条目')
    elif segs or movie: notes.append('未提供字幕，未查读速')
    if movie:
        info=media(movie)
        result['实测']=info
        if profile.startswith('feimao-3d') and info.get('dBTP',-99)>-1.5: notes.append('真峰值高于半只肥猫内部目标 −1.5 dBTP')
        if cap and rows and rows[-1][1]>info['片长秒']+.05: notes.append('末条字幕超出成片')
    if profile in FEIMAO_OUTRO:
        if movie:
            total,source=info['片长秒'],'候选片实测'
        elif 'total_duration' in data:
            total=float(data['total_duration'])+FEIMAO_OUTRO[profile]
            source='离线试排' if data.get('mock') else '声音时间轴加片尾'
        elif script.exists():
            from vo_batch import PROFILES
            total=estimate_feimao(profile,sections,PROFILES[profile])
            source='台本粗估'
        else:
            return result
        result['新片时长']={'依据':source,'含首尾秒':round(total,3),'上限秒':FEIMAO_LIMIT_SECONDS}
        if total>FEIMAO_LIMIT_SECONDS:
            notes.append('新片超过 5 分钟预算，先精简重复内容并按原速复核。旧片只读，不截尾。')
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('project',type=Path)
    ap.add_argument('--profile',choices=BRANDS)
    ap.add_argument('--movie',type=Path)
    ap.add_argument('--captions',type=Path)
    args=ap.parse_args()
    try:
        r=report(args.project,args.profile,args.movie,args.captions)
        print(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False))
    except (OSError,ValueError,KeyError,IndexError,StopIteration,subprocess.CalledProcessError) as e:
        sys.exit('未完成检查，请核对输入文件。'+str(e))

if __name__=='__main__':
    main()
