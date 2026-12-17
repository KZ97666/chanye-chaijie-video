"""Offline tests for feimao-bef (cloned from heixiang-bef with Liufei 3.0 voice)."""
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
CORE = ROOT / "_video-core/scripts"
sys.path.insert(0, str(CORE))
import vo_batch as vo
import director as dr
import verify_ship as vs


class TestFeimaoBEF(unittest.TestCase):
    def test_voice_route_and_timing(self):
        cfg = vo.PROFILES["feimao-bef"]
        hx = vo.PROFILES["heixiang-bef"]
        self.assertEqual(cfg["speaker"], "multi_male_liufei2_v3_uranus_bigtts")
        self.assertEqual(cfg["model"], "doubao-seed-tts-3.0")
        self.assertEqual(cfg["api_version"], "v3")
        self.assertEqual(cfg["rate"], 0)
        # BEF timing/layout matches heixiang-bef identically
        for key in ("cover_dur", "tail_pad", "bgm", "bgm_vol", "lufs", "gap", "studio_eq"):
            self.assertEqual(cfg[key], hx[key], f"mismatch on {key}")
        response = io.BytesIO(b'{"event":"audio","audio":"AQ=="}\n{"event":"final"}\n')
        with patch.object(vo.urllib.request, "urlopen", return_value=response) as http:
            vo.call_doubao_chunk("测试", cfg["speaker"], cfg["rate"], cfg["context"],
                                 "fake", cfg["api_version"], cfg["model"])
            req = http.call_args.args[0]
            self.assertTrue(req.full_url.endswith("/multi_male_liufei2_v3_uranus_bigtts/streaming"))
            self.assertEqual(json.loads(req.data)["model_id"], "doubao-seed-tts-3.0")

    def test_no_downgrade_or_unpaid_tts(self):
        with tempfile.TemporaryDirectory() as d:
            for key, val in [
                ("--api-version", "v2"),
                ("--speaker", "multi_male_dayi_v3_uranus_bigtts"),
                ("--speaker", "zh_male_yuanboxiaoshu_uranus_bigtts"),
                ("--model", "seed-tts-2.0"),
            ]:
                r = subprocess.run(
                    [sys.executable, CORE / "vo_batch.py", "unused", "--out", d,
                     "--profile", "feimao-bef", "--mock", key, val],
                    capture_output=True, text=True,
                )
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("刘飞 3.0", r.stderr)
            r_paid = subprocess.run(
                [sys.executable, CORE / "vo_batch.py", "unused", "--out", d,
                 "--profile", "feimao-bef"],
                capture_output=True, text=True,
            )
            self.assertNotEqual(r_paid.returncode, 0)
            self.assertIn("未启用付费语音", r_paid.stderr)

    def test_bef_init_and_story_mock_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "ep"
            subprocess.run(
                [sys.executable, ROOT / "scripts/bef.py", "init", p, "--profile", "feimao-bef"],
                check=True, capture_output=True, text=True,
            )
            tpl = json.loads((p / "director.json").read_text(encoding="utf-8"))
            self.assertEqual(tpl["profile"], "feimao-bef")

            # Use example script + director plan tagged with feimao-bef
            example = ROOT / "examples/heixiang/oven"
            shutil.copyfile(example / "script.md", p / "script.md")
            plan = json.loads((example / "director.json").read_text(encoding="utf-8"))
            plan["profile"] = "feimao-bef"
            (p / "director.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

            subprocess.run([sys.executable, ROOT / "scripts/bef.py", "story", p, "--check"], check=True)
            subprocess.run([sys.executable, ROOT / "scripts/bef.py", "story", p, "--mock"], check=True)
            subprocess.run([sys.executable, ROOT / "scripts/bef.py", "story", p, "--verify"], check=True)

            tl = json.loads((p / "assets/audio/timeline.json").read_text(encoding="utf-8"))
            self.assertEqual(tl["profile"], "feimao-bef")
            self.assertEqual(tl["speaker"], "multi_male_liufei2_v3_uranus_bigtts")
            self.assertEqual(tl["rate"], 0)
            self.assertEqual(tl["cover_dur"], 0.10)

            idx = (p / "index.html").read_text(encoding="utf-8")
            self.assertIn('width="1920"', idx.replace('data-width=', 'width='))
            self.assertIn('data-width="1920" data-height="1440"', idx)
            self.assertIn('"brandTop": "半只肥猫"', idx)
            self.assertIn('assets/direction.js', idx)

            # Brand isolation in static guard (ignore expected scaffold placeholder errors)
            errs, _ = vs.run_static_guard(str(p), "feimao-bef")
            self.assertFalse(any("CROSS_BLEED" in e or "BAD_LABEL" in e for e in errs), errs)
            (p / "assets/act01.js").write_text(
                (p / "assets/act01.js").read_text(encoding="utf-8") + "\n// 逻辑黑箱\n",
                encoding="utf-8",
            )
            errs_bleed, _ = vs.run_static_guard(str(p), "feimao-bef")
            self.assertTrue(any("CROSS_BLEED" in e for e in errs_bleed))

            # Director check
            rep = dr.report(p, "feimao-bef")
            self.assertEqual(rep["账号"], "半只肥猫")
            self.assertEqual(rep["预设"], "feimao-bef")

    def test_repo_has_no_resurrected_dead_assets(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import sync_workspace as sw
        repo_dead = [p for p in sw.DEAD_PATHS if p.is_relative_to(ROOT) and p.exists()]
        self.assertEqual(repo_dead, [])


if __name__ == "__main__":
    unittest.main()
