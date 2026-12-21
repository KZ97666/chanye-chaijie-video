"""Duration budgets apply to new Feimao edits, not the reference films."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_video-core/scripts'))
from director import check_feimao_length, estimate_feimao, report
from feimao_review import plan
from vo_batch import PROFILES
import visual_check


class DurationTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)

    def test_no_minimum_and_exact_edge(self):
        for profile,fps in [('feimao-3d',30),('feimao-bef',24)]:
            for seconds in (62,185,253,300):
                check_feimao_length(profile,seconds)
            with self.assertRaisesRegex(ValueError,'5 分钟'):
                check_feimao_length(profile,300+1/fps)
        for profile in ('heixiang-bef','feimao-full','feimao-short','panghu'):
            check_feimao_length(profile,610)

    def test_outro_once(self):
        check_feimao_length('feimao-3d',296,timeline=True)
        with self.assertRaisesRegex(ValueError,'5 分钟'):
            check_feimao_length('feimao-3d',296.1,timeline=True)
        check_feimao_length('feimao-bef',300,timeline=True)
        folder=self.root/'assets/audio'
        folder.mkdir(parents=True)
        (folder/'timeline.json').write_text(json.dumps(dict(profile='feimao-3d',total_duration=296)))
        (self.root/'script.md').write_text('【1 说明】只有一句。')
        self.assertEqual(report(self.root,'feimao-3d')['新片时长']['含首尾秒'],300)

    def test_design_limit_includes_outro(self):
        data=json.loads((ROOT/'_video-core/templates/visual-plan.example.json').read_text())
        data['references']['tray']['secondView']='fixture from another angle'
        shots=[]
        for i in range(99):
            shots.append(dict(data['shots'][0],end=15+90*(i+1),first=20+90*i,subject=str(i),
                layout=str(i),background=str(i),assets=['act.js'],route='simulation'))
        data.update(shots=shots,frames=9000)
        shots[-1]['end']=8880
        self.assertEqual(plan(self.root,data,design=True)[0],[])
        data['frames']+=1
        shots[-1]['end']+=1
        self.assertIn('5 分钟',str(plan(self.root,data,design=True)[0]))

    def test_estimate_counts_gaps_and_keeps_short_scripts(self):
        sections=[dict(text='一'),dict(text='二')]
        self.assertAlmostEqual(estimate_feimao('feimao-3d',sections,PROFILES['feimao-3d']),
                               .5+1.8+.3+1.8+.6+4)
        (self.root/'script.md').write_text('【1 主体】'+'硬件。'*900)
        self.assertIn('5 分钟',str(report(self.root,'feimao-3d')['提醒']))

    def test_delivery_checks_actual_file_before_approval(self):
        with patch.object(visual_check.subprocess,'check_output',return_value='300.06'), \
             patch.object(visual_check,'analyse') as scan:
            with self.assertRaisesRegex(ValueError,'5 分钟'):
                visual_check.audit(self.root/'new.mp4',self.root,'feimao-3d')
            scan.assert_not_called()
