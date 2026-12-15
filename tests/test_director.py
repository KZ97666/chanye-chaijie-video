"""Offline production checks. No private media or remote TTS."""
from pathlib import Path
import json
import subprocess as sp
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
CORE=ROOT/'_video-core/scripts'
sys.path.insert(0,str(CORE))
from director import check_rows, report
from vo_batch import parse_script_sections
from verify_ship import master,measure_loudness

class Director(unittest.TestCase):
    def setUp(self):
        wd=tempfile.TemporaryDirectory()
        self.addCleanup(wd.cleanup)
        self.p=Path(wd.name)
        self.s=self.p/'script.md'
        self.tl=self.p/'assets/audio/timeline.json'
        self.tl.parent.mkdir(parents=True)
        self.s.write_text('## 【1 开场】\n纸袋破了。\n## 【2 经手】\n店员拿了新袋。\n## 【3 结果】\n袋子装满了。\n## 【4 结尾】\n这里是胖虎的花房，下期见。')

    def run_cli(self,path,*args):
        return sp.run([sys.executable,path,*args],text=True,capture_output=True)

    def test_heading(self):
        self.assertEqual(len(parse_script_sections(self.s)),4)
        self.assertEqual(report(self.p,'panghu')['文稿段数'],4)
        self.s.write_text('## 普通标题\n~~~\n不该进旁白\n~~~\n【1 证据】正文。')
        self.assertEqual(parse_script_sections(self.s),[dict(label='1 证据',text='正文。')])

    def test_flash(self):
        rows=[[12.18,12.42,'从一颗芯片起步'],[12.42,15.7,'8颗装成一块刀片']]
        self.assertEqual([i[0] for i in check_rows(rows)],['闪字'])
        self.assertEqual(len(list(check_rows([[1,3,'正常'],[2,4,'重叠']]))),1)

    def test_panghu(self):
        cmd=ROOT/'panghu-huafang/scripts/qc_panghu.py'
        for text in ['ai_declare: \nkey: 其他字段', 'ai_declare: 合成配音\n---\n逻辑黑箱']:
            self.s.write_text('---\n'+text+'\n---\n这里是胖虎的花房，下期见。')
            self.assertNotEqual(self.run_cli(cmd,self.s).returncode,0)

    def test_unforced_style(self):
        for cmd in [ROOT/'scripts/qc.py',ROOT/'short-viral/scripts/qc.py']:
            body='【1 开场】\n机房里空了四个柜位。\n【2 回答】\n施工图给它们留了位置。\n我是逻辑黑箱。'
            self.s.write_text(body)
            r=self.run_cli(cmd,self.s,'--tier','short')
            self.assertEqual(r.returncode,0,r.stdout+r.stderr)
            for risk in ['半只肥猫','建议买入','稳赚']:
                self.s.write_text(body+risk)
                self.assertNotEqual(self.run_cli(cmd,self.s).returncode,0,risk)

    def test_protected(self):
        for profile in ['panghu','feimao-3d','feimao-short','heixiang-bef']:
            self.tl.write_text(json.dumps(dict(profile=profile,mock=False)))
            r=self.run_cli(CORE/'vo_batch.py',self.s,'--profile',profile,'--out',self.p,'--mock')
            self.assertIn('正式音轨',r.stderr)
            self.assertFalse(json.loads(self.tl.read_text())['mock'])
        r=self.run_cli(CORE/'scaffold_video.py','--style','ipad-sketch','--profile','panghu','--proj',self.p)
        self.assertIn('时间轴不属于',r.stderr)
        self.assertFalse((self.p/'index.html').exists())

    def test_audio(self):
        f=self.p/'signal.mp4'
        sp.run(['ffmpeg','-v','error','-f','lavfi','-i','color=s=160x120:d=4','-f','lavfi',
                '-i','sine=frequency=440:duration=4','-c:v','libx264','-c:a','aac',f],check=True)
        master(f,'feimao-3d',True)
        s=measure_loudness(f)
        self.assertTrue(-16.5<=float(s['input_i'])<=-14.5)
        self.assertLessEqual(float(s['input_tp']),-1.5)
