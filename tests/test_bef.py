import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import bef
from bef_media import captions, validate, render


class TestBEF(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name)
        self.items = bef.catalog(self.p)

    def test_bundled_library(self):
        from unittest.mock import patch
        with patch.object(bef, "DEFAULT", self.p / "missing"):
            self.assertEqual(bef.library(None, "check"), bef.BUNDLED)
            self.assertEqual(bef.library(None, "install"), bef.DEFAULT.resolve())
            self.assertEqual(bef.library(self.p, "list"), self.p.resolve())
            bef.DEFAULT.mkdir()
            self.assertEqual(bef.library(None, "render"), bef.DEFAULT.resolve())
        items = bef.check(bef.BUNDLED)
        self.assertEqual(len(items), 18)
        self.assertEqual(len(list(bef.BUNDLED.glob("动效素材包/工程/motion/*.png"))), 74)

    def test_handoff(self):
        self.assertEqual(len(self.items),18)
        plan = bef.load(bef.EXAMPLE/"ai.json")["shots"]
        validate(self.items,plan,11350)
        self.assertEqual(sum(s["end"]-s["start"] for s in plan)+12,409)

    def test_reject_invalid_time_and_role(self):
        good = dict(id="F07",start=12,end=141,cue="芯片")
        validate(self.items,[good],141)
        for bad in [dict(id="B05"),dict(id="E03"),dict(start=11),dict(end=142),
                    dict(end=12),dict(id="B01",side="上"),dict(start=12.5),dict(cue="")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate(self.items,[dict(good,**bad)],180)
        with self.assertRaises(ValueError):
            validate(self.items,[good,good],300)
        with self.assertRaises(ValueError):
            validate(self.items,[good],140)

    def test_capture_paths_and_install(self):
        f = self.p/"draft"
        f.write_text("keep")
        with self.assertRaises(ValueError):
            bef.safely(self.p/"private","../draft")
        with self.assertRaises(ValueError):
            bef.install(self.p,f,f)
        with self.assertRaises(OSError):
            bef.install(self.p/"new",self.p/"missing",f)
        self.assertFalse((self.p/"new").exists())

    def test_constraints_before_work(self):
        import contextlib
        import io
        from unittest.mock import patch
        for cmd in ("init", "plan", "render"):
            messages = io.StringIO()
            with self.subTest(cmd=cmd), contextlib.redirect_stderr(messages), \
                    patch.object(sys, "argv", ["bef.py", cmd, str(self.p)]), \
                    patch.object(bef, "library", side_effect=StopIteration):
                with self.assertRaises(StopIteration):
                    bef.main()
                self.assertIn("禁止静图假运镜", messages.getvalue())
                self.assertIn("同片修订", messages.getvalue())
        bef.init(self.p)
        brief = self.p / "分镜与来源.md"
        text = brief.read_text()
        self.assertLess(text.index("禁做项"), text.index("执行范围"))
        brief.write_text("已认可的版式和时码")
        bef.init(self.p)
        self.assertEqual(brief.read_text(), "已认可的版式和时码")

    def test_no_overwrites(self):
        (self.p/"script.md").write_text("原稿")
        bef.init(self.p)
        self.assertEqual((self.p/"script.md").read_text(),"原稿")
        self.assertEqual(bef.load(self.p/"bef.json"),{"shots":[]})

    def test_caption_lead(self):
        assets = self.p/"assets"
        assets.mkdir()
        (assets/"captions.js").write_text('window.__CAPTIONS = [[0.1,1.1,"<span>算力</span>"]];')
        captions(self.p,self.p,36)
        self.assertIn("00:00:00,500 --> 00:00:01,100\n算力",(self.p/"captions.srt").read_text())

    def test_no_delivery_of_silent_mock(self):
        audio = self.p/"assets/audio"
        audio.mkdir(parents=True)
        (audio/"timeline.json").write_text('{"mock":true}')
        with self.assertRaisesRegex(ValueError,"静音"):
            render(self.p,{},[],None,False)

    def test_scaffold_and_voice(self):
        core = ROOT/"_video-core/scripts"
        (self.p/"script.md").write_text("【1 开头】\n你发了一条消息。")
        for name,args in [
            ("vo_batch.py",[self.p/"script.md","--mock","--out",self.p]),
            ("scaffold_video.py",["--style","news-blackgold","--proj",self.p])]:
            subprocess.run([sys.executable,core/name,"--profile","heixiang-bef",*args],check=True)
        tl = bef.load(self.p/"assets/audio/timeline.json")
        self.assertTrue(tl["mock"])
        self.assertEqual(tl["speaker"],"multi_male_dayi_v3_uranus_bigtts")
        self.assertEqual(tl["model"],"doubao-seed-tts-3.0")
        self.assertEqual(tl["segments"][0]["start"],.1)
        page = (self.p/"index.html").read_text()
        self.assertIn('data-width="1920" data-height="1440"', page)
        self.assertIn('id="vo-seg1"',page)
        for k in ("cover","captions","bgm-main"):
            self.assertNotIn(f'id="{k}"',page)


if __name__ == "__main__":
    unittest.main()
