"""Offline regression suite for the portrait black studio. No model or TTS calls."""

import hashlib
import unittest
from pathlib import Path
import tempfile
import sys
import copy
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "indicator-3d/templates/black-studio-3d/vertical"
sys.path[:0] = [str(PROFILE), str(PROFILE / "ep01")]
from common import read, check_cues, check_numbers, subtitles, slug, MODEL, SPEAKER
from production import init, signoff
from voice import aligned, cache, fields, synth
from timeline import position, regions, cues, N
from restore import prepare


class BlackStudio(unittest.TestCase):
    def setUp(self):
        self.seg = {"tone": "ask", "lines": [{"say": "四毛？", "sub": "4 毛？"}]}
        self.data = dict(
            model=MODEL,
            speaker=SPEAKER,
            rate=-3,
            duration=1,
            words=[dict(word="四", start=0, end=0.3), dict(word="毛", start=0.3, end=0.74)],
        )

    def test_locked_script(self):
        pin = read(PROFILE / "ep01/lock.json")["master"]
        script = read(PROFILE / "ep01/script.json")
        self.assertEqual(len(script), 15)
        self.assertEqual(len(cues), 145)
        check_cues(cues, N / 24)
        self.assertEqual(N, 6210)
        self.assertEqual(
            [x["sub"] for seg in script.values() for x in seg["lines"]], [c[2] for c in cues]
        )
        self.assertEqual(hashlib.sha256(subtitles(cues)).hexdigest(), pin["srt"])
        self.assertEqual(len(pin["first"]), 13)
        for s in script.values():
            fields(s)

    def test_anchors_and_scenes(self):
        for rows in regions.values():
            for (a, x), (b, y) in zip(rows, rows[1:]):
                self.assertTrue(a < b and x < y)
        scenes = {position(i)[0] for i in range(12, N)}
        self.assertEqual(scenes, set(regions) | {"replay"})
        self.assertEqual(position(4344)[0], "replay")
        self.assertEqual(position(5429)[0], "week")
        self.assertRaises(ValueError, position, 11)

    def test_math(self):
        cases = read(PROFILE / "ep01/cases.json")
        self.assertEqual(check_numbers(cases)[-1], ["20"])
        for item in cases:
            item["expect"] = ["wrong"]
            self.assertRaises(ValueError, check_numbers, [item])
        self.assertRaises(
            ValueError, check_numbers, [dict(type="ratio", input=[0, 5], expect=["0"])]
        )

    def test_media_rebuild_requires_sources(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "copy"
            self.assertRaises(ValueError, prepare, Path(d), out)
            self.assertFalse(out.exists())

    def test_voice_does_not_call_service(self):
        with (
            tempfile.TemporaryDirectory() as d,
            patch("socket.create_connection", side_effect=AssertionError),
        ):
            self.assertRaises(ValueError, synth, Path(d), "hook", self.seg)

    def test_changed_text_invalidates_segment(self):
        p = cache(PROFILE, "hook", self.seg)
        self.seg["lines"][0]["say"] = "六毛？"
        self.assertNotEqual(p, cache(PROFILE, "hook", self.seg))
        self.assertRaises(ValueError, aligned, self.seg, self.data)

    def test_voice_validation(self):
        self.assertEqual(aligned(self.seg, self.data), [(0, 0.74, "4 毛？")])
        for bad in [
            dict(speaker="other"),
            dict(words=self.data["words"][:1]),
            dict(duration=5),
            dict(model="wrong"),
        ]:
            self.assertRaises(ValueError, aligned, self.seg, dict(self.data, **bad))

    def test_forbidden_text(self):
        for say in ["20%", "稳赚", "速通指标", "1/3"]:
            self.seg["lines"][0]["say"] = say
            self.assertRaises(ValueError, fields, self.seg)
        self.assertRaises(ValueError, slug, "../voice")

    def test_srt(self):
        for bad in [
            [],
            [(0.3, 1, "抢封面")],
            [(0.5, 2, "甲"), (1, 3, "乙")],
            [(2, 5, "尾音")],
            [(1, 1, "零长")],
        ]:
            self.assertRaises(ValueError, check_cues, bad, 4)

    def test_no_overwrites(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "job"
            init(root, "2", "成交量")
            self.assertEqual(read(root / "project.json")["episode"], "02")
            self.assertRaises(FileExistsError, init, root, "2", "成交量")

    def test_signoff(self):
        rev = read(PROFILE / "starter/review.json")
        report = {k: "test" for k in ("mp4", "cover", "srt", "timeline")}
        rev.update(report)
        self.assertRaises(ValueError, signoff, rev, report)
        rev.update(status="通过", reviewer="test")
        self.assertRaises(ValueError, signoff, rev, report)
        for item in rev["checks"].values():
            item.update(ok=True, evidence="test")
        signoff(rev, report)
        for key in report:
            self.assertRaises(ValueError, signoff, rev, dict(report, **{key: "changed"}))

    def test_poster_binding(self):
        from picture import check_poster, poster_id
        from common import write

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name in ("cover.png", "head.mp4"):
                (root / name).write_bytes(b"first")
            meta = {"episode": "01"}
            write(root / "poster.json", poster_id(meta, root))
            check_poster(meta, root)
            self.assertRaises(ValueError, check_poster, {"episode": "02"}, root)
            for name in ("cover.png", "head.mp4"):
                (root / name).write_bytes(b"changed")
                self.assertRaises(ValueError, check_poster, meta, root)
                (root / name).write_bytes(b"first")


if __name__ == "__main__":
    unittest.main()
