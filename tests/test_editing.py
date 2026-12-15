"""Local-only checks. No TTS network call and no user footage."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import bef_revision as rev
from visual_rules import layout_risks

class Editing(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.p = Path(t.name)
        (self.p/"assets").mkdir()

    def rejected(self, script, *args):
        run=sp.run([sys.executable,ROOT/"_video-core/scripts"/script,*args],
                   capture_output=True,text=True)
        self.assertNotEqual(run.returncode,0)
        return run.stderr

    def test_limits(self):
        for regions in ([],["0:1"],["4:12"],["3:18"],["12:15","14:16"],["15:14"],["0:12","12:24"],["1:25"]):
            with self.assertRaises(ValueError):
                rev.intervals(regions,24)
        self.assertEqual(rev.intervals(["15:23","12:15"],24),[(12,15),(15,23)])

    def test_prevent_paid_voice_and_overwriting_real_timeline(self):
        args=[self.p/"missing.md","--profile","heixiang-bef","--out",self.p]
        self.assertIn("未启用付费", self.rejected("vo_batch.py",*args))
        source=self.p/"assets/audio/timeline.json"
        source.parent.mkdir()
        source.write_text('{"mock": false}')
        self.assertIn("正式音轨", self.rejected("vo_batch.py",*args,"--mock"))
        self.assertEqual(source.read_text(),'{"mock": false}')

    def test_scaffold_before_write(self):
        f=self.p/"assets/core.js"
        f.write_text("approved")
        args=["--profile","heixiang-bef","--proj",self.p,"--style","news-blackgold"]
        self.assertIn("保留已有工程",self.rejected("scaffold_video.py",*args))
        (self.p/"revision.json").write_text("{}")
        self.assertIn("已锁局部",self.rejected("scaffold_video.py",*args,"--refresh-bef"))
        self.assertEqual(f.read_text(),"approved")
        self.assertFalse((self.p/"index.html").exists())

    def test_fps_and_overwrite(self):
        args=[self.p,"--profile","heixiang-bef"]
        self.assertIn("24 fps",self.rejected("verify_ship.py",*args,"--fps","30"))
        out=self.p/"base.mp4"
        out.write_bytes(b'old')
        self.assertIn("禁止覆盖",self.rejected("verify_ship.py",*args,"--render",out))
        self.assertEqual(out.read_bytes(),b'old')

    def test_black_studio_plates(self):
        f=self.p/"assets/v3-part1.js"
        f.write_text("drawCgiPlate(g,'k01'); drawHeader(g,t); glow(t)")
        self.assertIn("layout-v3-part1.js",layout_risks(self.p))
        f.write_text("drawImage(video,t); drawHeader(g,t); // drawCgiPlate(g)")
        self.assertFalse(layout_risks(self.p))

    def test_locked_visual_check_uses_bef(self):
        (self.p/"revision.json").write_text("{}")
        self.assertIn("bef.py verify",self.rejected("visual_check.py",self.p/"movie.mp4","--record"))

    def test_real_edit(self):
        def make(name,when,freq=400):
            path=self.p/name
            sp.run(["ffmpeg","-v","error","-f","lavfi","-i",
                    "testsrc2=s=1920x1440:d=1:r=24","-f","lavfi","-i",
                    f"sine=f={freq}:r=48000:d=1","-f","lavfi","-i","color=red:s=160x120:d=0.04",
                    "-map","0:v","-map","1:a","-map","2:v","-c:v:0","libx264","-preset","ultrafast",
                    "-threads:v:0","3","-crf","15","-g","1","-c:a","aac","-c:v:1","mjpeg",
                    "-disposition:v:1","attached_pic","-filter:v:0",
                    f"drawbox=w=iw:h=ih:color=black:t=fill:enable='eq(n,{when})'",path],check=True)
            return path
        source=make("old.mp4",99)
        rev.lock(self.p,source,["12:14"],"改第 12、13 帧")
        with self.assertRaises(FileExistsError):
            rev.lock(self.p,source,["12:15"],"不得重锁")
        r=rev.compare_cut(self.p,make("legal.mp4",13))
        self.assertEqual(r["protected_frames"],22)
        without = self.p/"missing-cover.mp4"
        sp.run(["ffmpeg","-v","error","-i",source,"-map","0:V:0","-map","0:a:0",
                "-c","copy",without],check=True)
        with self.assertRaisesRegex(ValueError,"内嵌封面"):
            rev.compare_cut(self.p,without)
        with self.assertRaisesRegex(ValueError,"14, 15"):
            rev.compare_cut(self.p,make("spill.mp4",14))
        with self.assertRaisesRegex(ValueError,"原声"):
            rev.compare_cut(self.p,make("audio.mp4",13,800))
        source.write_bytes(b"overwritten")
        with self.assertRaisesRegex(ValueError,"认可版文件已变"):
            rev.checked_plan(self.p)
