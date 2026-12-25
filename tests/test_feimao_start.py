"""Fresh global install, invalid routes, offline voice defaults. No model or TTS calls."""
from pathlib import Path
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_video-core/scripts'))
import feimao_start as entry
import vo_batch
import verify_ship


class FreshChat(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.cfg=self.root/'config'
        self.movies=self.root/'movies'
        self.movies.mkdir()

    def install(self):
        for rel in entry.REQUIRED:
            path=self.cfg/'skills/_video-core'/rel
            path.parent.mkdir(parents=True,exist_ok=True)
            if (ROOT/'_video-core'/rel).exists():
                shutil.copyfile(ROOT/'_video-core'/rel,path)
            else:
                path.write_bytes(b'local-fixture')
        for src,target in [
            ('references/'+entry.ENTRY,'rules/'+entry.ENTRY),
            ('feimao-3d/SKILL.md','skills/'+entry.SKILL),
            ('scripts/qc.py','skills/产业拆解视频/scripts/qc.py')
        ]:
            dest=self.cfg/target
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/src,dest)
        for pattern,_ in entry.REFS.values():
            (self.movies/pattern.replace('*','test')).write_bytes(b'path-fixture')

    @patch('feimao_start.shutil.which',return_value='/bin/fixture')
    def test_installed_route(self,_):
        self.install()
        self.assertEqual(entry.check(self.cfg,self.movies),[])
        path=self.cfg/'rules'/entry.ENTRY
        body=path.read_text()
        self.assertLess(len(body.encode()),24000)
        for word in ('做半只肥猫的视频','feimao-3d','feimao-bef','D1','刘飞','Google Flow','--pilots','--release'):
            self.assertIn(word,body)
        self.assertNotIn('Codex 独立审片',body)
        path.write_text(body.replace('always_on','manual'))
        self.assertIn(entry.ENTRY,str(entry.check(self.cfg,self.movies)))

    def test_missing_and_duplicate_master(self):
        self.install()
        for code in ('NV1','HW3'):
            pattern=entry.REFS[code][0]
            if code=='NV1':
                next(self.movies.glob(pattern)).unlink()
            else:
                (self.movies/pattern.replace('*','extra')).touch()
        errors=str(entry.check(self.cfg,self.movies))
        for code in ('NV1','HW3'):
            self.assertIn(code,errors)

    def rejected(self,cli,argv,reason):
        log=io.StringIO()
        with patch.object(sys,'argv',['test',*map(str,argv)]),contextlib.redirect_stderr(log):
            with self.assertRaises(SystemExit) as ex:
                cli()
        self.assertNotEqual(ex.exception.code,0)
        self.assertIn(reason,log.getvalue())

    def test_paid_and_override_guards(self):
        base=['unused.md','--profile','feimao-3d','--out',self.root]
        with patch.object(vo_batch,'synth_segment') as call:
            self.rejected(vo_batch.main,base,'未启用付费语音')
            for flag,val in [('--speaker','other'),('--rate',1),('--model','old'),('--api-version','v2')]:
                self.rejected(vo_batch.main,base+['--mock',flag,val],'刘飞 3.0 原速')
            self.rejected(vo_batch.main,base+['--mock','--max-chars',19],'18 字')
            self.rejected(vo_batch.main,base+['--mock','--cover-dur',1],'18 帧')
            call.assert_not_called()
        self.assertFalse((self.root/'assets').exists())

    def test_cannot_ship_as_other_profile(self):
        plan=self.root/'visual-plan.json'
        shutil.copyfile(ROOT/'_video-core/templates/visual-plan.example.json',plan)
        for profile in ('feimao-short','feimao-full','feimao-bef'):
            self.rejected(verify_ship.main,[self.root,'--profile',profile],'六期横版制作单')
