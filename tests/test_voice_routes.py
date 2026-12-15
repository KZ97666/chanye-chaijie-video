"""Offline only. Verify all new Heixiang voice routes."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
CORE=ROOT/'_video-core/scripts'
sys.path.insert(0,str(CORE))
import vo_batch as vo

class VoiceRoutes(unittest.TestCase):
    def test_request(self):
        for profile,rate in [('heixiang-bef',2),('feimao-full',2),('feimao-short',5)]:
            cfg=vo.PROFILES[profile]
            self.assertEqual(cfg['rate'],rate)
            response=io.BytesIO(b'{"event":"audio","audio":"AQ=="}\n{"event":"final"}\n')
            with patch.object(vo.urllib.request,'urlopen',return_value=response) as http:
                vo.call_doubao_chunk('测试',cfg['speaker'],rate,cfg['context'],'fake',cfg['api_version'],cfg['model'])
                req=http.call_args.args[0]
                self.assertTrue(req.full_url.endswith('/multi_male_dayi_v3_uranus_bigtts/streaming'))
                self.assertEqual(json.loads(req.data)['model_id'],'doubao-seed-tts-3.0')
        self.assertIn('liufei2_v3',vo.PROFILES['feimao-3d']['speaker'])
        self.assertIn('xiaohe',vo.PROFILES['panghu']['speaker'])

    def test_no_downgrade(self):
        with tempfile.TemporaryDirectory() as d:
            for profile in vo.HEIXIANG_PROFILES:
                for key,value in [('--api-version','v2'),('--speaker','zh_male_yuanboxiaoshu_uranus_bigtts'),('--model','seed-tts-2.0')]:
                    r=subprocess.run([sys.executable,CORE/'vo_batch.py','unused','--out',d,'--profile',profile,'--mock',key,value],capture_output=True,text=True)
                    self.assertIn('固定使用豆包大壹',r.stderr)
            self.assertFalse((Path(d)/'assets').exists())

    def test_legacy(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'line.txt').write_text('每次多等一秒。')
            for i,entry in enumerate([ROOT/'scripts',ROOT/'short-viral/scripts']):
                out=p/f'{i}.json'
                subprocess.run([sys.executable,entry/'vo_doubao.py',p/'line.txt','--out',p/f'{i}.mp3','--json',out,'--mock'],check=True)
                record=json.loads(out.read_text())
                self.assertEqual(record['speaker'],'multi_male_dayi_v3_uranus_bigtts')
                self.assertTrue(record['mock'])
