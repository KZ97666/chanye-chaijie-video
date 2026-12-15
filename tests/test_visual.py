import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"_video-core/scripts"))
import visual_check as qc
from visual_rules import compare, inspect_act, repeated, structure
from verify_ship import run_static_guard


class TestVisual(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name)
        (self.p/"assets").mkdir()
        self.movie = self.p/"v.mp4"
        self.movie.write_bytes(b"test")
        self.act = self.p/"assets/act01.js"
        self.enter = contextlib.ExitStack()
        self.addCleanup(self.enter.close)
        self.enter.enter_context(patch.object(qc,"HISTORY",self.p/"history"))
        self.enter.enter_context(contextlib.redirect_stdout(io.StringIO()))

    def test_pan_in_one_act(self):
        bad = """V.registerAct({draw(ctx,t){ctx.drawImage(photo,t*24,0);
               ctx.beginPath();ctx.lineTo(20,t);ctx.stroke();drawParticleStream();
               /* drawVideo() */ label('drawVideo()')}})
               V.registerAct({draw(ctx,t){drawVideo()}})"""
        self.act.write_text(bad)
        for profile in ["heixiang-bef","feimao-full","feimao-3d","feimao-3d-h3","feimao-short","panghu"]:
            self.assertIn("NO_STATIC_PAN_PPT",str(run_static_guard(self.p,profile)[0]))
        for code in ("ctx.drawImage(photo,0,0)", "ctx.scale(1+t,1); drawPhoto(im)",
                     "zoompan(t)", "drawPhoto(pic, 10*t, y)", "V.drawCenteredCard(ctx)", "drawKpiCard(x)", "// 待填充本幕核心视觉"):
            self.assertTrue(inspect_act(code,"act")[0],code)
        for code in ("ctx.drawImage(video,0,0)", "ctx.drawImage(frames[i],0,0)",
                     "ctx.drawImage(bg,0,0); drawMechanism(t)", "// drawSlide(ctx)"):
            self.assertEqual(inspect_act(code,"act"),([],[]),code)

    def test_structure(self):
        a,b = [structure(s) for s in ("put('甲',1);show(2);", "put('乙',5);show(3);")]
        self.assertTrue(repeated([a,b,a]))
        self.assertTrue(compare(dict(acts=[a]),dict(acts=[b])))
        self.assertFalse(compare(dict(acts=[a]),dict(acts=[structure("draw()")])))
        seq = dict(entrances=[["E",12,80],["F",81,103]])
        self.assertTrue(compare(seq,seq))

    def test_reference_is_not_a_pass(self):
        data = dict(flags=[],pairs=60,unknown_pairs=0,layout=[[100]]*48)
        with patch.object(qc,"analyse",return_value=data):
            qc.reference(self.movie)
            self.assertFalse((self.p/"visual-qc.json").exists())
            self.assertEqual(qc.audit(self.movie,self.p,"heixiang-bef")["compared"],0)
            approved = qc.digest(self.movie)
            self.movie.write_bytes(b"different cut")
            self.assertEqual(qc.audit(self.movie,self.p,"heixiang-bef",revision_of=approved)["compared"],0)
            with self.assertRaises(ValueError):
                qc.audit(self.movie,self.p,"heixiang-bef",revision_of="other")
            with self.assertRaises(ValueError):
                qc.audit(self.movie,self.p,"heixiang-bef")
            self.assertIn("similar-references-", (self.p/"visual-qc.json").read_text())

    def test_episode_history(self):
        with patch.object(qc,"analyse",side_effect=lambda m:dict(flags=[],pairs=50,unknown_pairs=0)):
            self.act.write_text("put('甲',1);")
            qc.audit(self.movie,self.p,"heixiang-bef",record=True)
            self.assertEqual(qc.audit(self.movie,self.p,"feimao-full")["compared"],0)
            (self.p/"episode-id.txt").write_text("第二期")
            self.act.write_text("put('乙',4);")
            with self.assertRaises(ValueError):
                qc.audit(self.movie,self.p,"panghu")
            with self.assertRaises(ValueError):
                qc.audit(self.movie,self.p,"heixiang-bef",record=True)
            self.assertEqual(len(list(qc.HISTORY.rglob("*.json"))),1)
            self.assertIn("similar-", (self.p/"visual-qc.json").read_text())

    def test_review_bound_to_cut(self):
        flag = dict(start=3,end=6,reason="主体近乎静止")
        with patch.object(qc,"analyse",return_value=dict(flags=[flag],pairs=50,unknown_pairs=0)):
            for note in ("通过","源片中风机在缓慢转动，叶尖越过塔身"):
                qc.save(self.p/"visual-review.json",dict(sha256=qc.digest(self.movie),
                                                        evidence={"3.00-6.00":note}))
                if note=="通过":
                    with self.assertRaises(ValueError):
                        qc.audit(self.movie,self.p,"panghu")
                else:
                    self.assertEqual(qc.audit(self.movie,self.p,"panghu")["unresolved"],[])
            self.act.write_text("drawSlide()")
            with self.assertRaisesRegex(ValueError,"PPT_MASTER"):
                qc.audit(self.movie,self.p,"panghu")
            self.act.unlink()
            self.movie.write_bytes(b"new")
            with self.assertRaises(ValueError):
                qc.audit(self.movie,self.p,"panghu")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"ffmpeg unavailable")
    def test_decoded_pixels(self):
        def clip(source, *args):
            subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",source,*args,
                            "-t","5",self.movie],check=True)
            return qc.analyse(self.movie)
        moving = clip("testsrc2=size=640x426:rate=24:duration=5")
        self.assertFalse(moving["flags"])
        self.assertTrue(compare(moving,moving))
        pan = clip("testsrc2=size=720x480:rate=1:duration=1","-vf",
                   "zoompan=z='1+0.001*on':x='on*0.22':y=0:d=120:fps=24:s=640x426")
        self.assertIn("整幅平移或缩放",[x["reason"] for x in pan["flags"]])
        hold = clip("color=black:size=640x426:rate=24:duration=5")
        self.assertIn("主体近乎静止",[x["reason"] for x in hold["flags"]])
