import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import hx_story as d
import review_cut
import verify_ship
from hx_captions import captions, srt


def load(name):
    p = ROOT / "examples/heixiang" / name
    plan = json.loads((p/"director.json").read_text())
    sections = d.parse_script_sections(str(p/"script.md"))
    segments = []
    for i, sec in enumerate(sections):
        base = 10*i
        segments.append(dict(text=sec["text"], start=base, end=base+9,
                         words=[dict(word=c,start=base+j*.15,end=base+(j+1)*.15) for j,c in enumerate(sec["text"])]))
    tl = dict(d.PROFILES["heixiang-bef"], segments=segments, total_duration=50, profile="heixiang-bef", mock=True)
    return plan,sections,tl


class TestDirector(unittest.TestCase):
    def test_routes(self):
        for name in ["oven","chat"]:
            x,fx,review = d.compile_plan(*load(name))
            self.assertEqual(len(x), 5)
            self.assertGreater(len(fx),1)
            self.assertTrue(any("main" in r["answers"] for r in review))
            if name == "oven":
                self.assertEqual([b["reverse"] for b in x[1:4]], [False,True,False])

    def test_missing_payoff(self):
        plan,sec,tl = load("chat")
        del plan["beats"][3]["pay"]
        with self.assertRaisesRegex(ValueError,"问题"):
            d.compile_plan(plan,sec,tl)

    def test_false_payoff(self):
        plan,sec,tl = load("oven")
        plan["beats"][4]["pay"]["main"] = "供不应求"
        with self.assertRaisesRegex(ValueError,"实际口播"):
            d.compile_plan(plan,sec,tl)

    def test_direction(self):
        plan,sec,tl = load("oven")
        b = plan["beats"][1]
        b["left"],b["right"] = b["right"],b["left"]
        with self.assertRaisesRegex(ValueError,"箭头"):
            d.compile_plan(plan,sec,tl)

    def test_ambiguous(self):
        with self.assertRaisesRegex(ValueError,"不唯一"):
            d.cue([dict(word="再一次再一次",start=0)],"再一次")

    def test_units(self):
        for field in ["unit","value","basis"]:
            plan,sec,tl = load("chat")
            plan["claims"]["rent"][field] = "错"
            with self.assertRaisesRegex(ValueError,"冲突"):
                d.compile_plan(plan,sec,tl)

    def test_stale(self):
        plan,sec,tl = load("chat")
        tl["segments"][0]["text"] += "改"
        with self.assertRaisesRegex(ValueError,"改稿"):
            d.compile_plan(plan,sec,tl)

    def test_unsupported(self):
        plan,sec,tl = load("oven")
        plan["beats"][3]["note"] = "交易已完成"
        with self.assertRaisesRegex(ValueError,"假设"):
            d.compile_plan(plan,sec,tl)

    def test_no_editorial_scaffolding(self):
        plan,sec,tl = load("chat")
        plan["beats"][1]["title"] = "接着看三件事"
        with self.assertRaisesRegex(ValueError,"导读"):
            d.compile_plan(plan,sec,tl)

    def test_review(self):
        r=review_cut.report([(0,1,"昇"),(.9,2,"腾"),(3,4,"昇腾")],4,["昇腾"])
        self.assertEqual(len(r["terms"]["昇腾"]),2)
        self.assertTrue(r["warnings"] and r["errors"])

    def test_caps(self):
        s="假设这家平台用自己的预算付机房费，昇腾910C单价为3.04美元。"
        parts=captions([dict(words=[dict(word=c,start=i,end=i+1) for i,c in enumerate(s)])],10,["昇腾910C"])
        for k in ["3.04美元","自己","昇腾910C"]:
            self.assertTrue(any(k in row[2] for row in parts))

    def test_srt_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"cut.srt"
            path.write_text(srt([(59.9999, 61.125, "<span class='hl'>3.04%</span>")]))
            self.assertEqual(review_cut.captions(path), [(60.,61.125,"3.04%")])

    def test_missing_credit(self):
        plan,sec,tl = load("oven")
        plan["beats"][0]["plate"] = {"file":"assets/plates/oven.jpg"}
        with self.assertRaisesRegex(ValueError,"素材"):
            d.compile_plan(plan,sec,tl)

    def test_stale_image(self):
        plan,sec,tl = load("oven")
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/"assets/audio").mkdir(parents=True)
            (root/"assets/plates").mkdir()
            plate=root/"assets/plates/case.jpg"
            plate.write_bytes(b"v1")
            plan["beats"][0]["plate"]=dict(file="assets/plates/case.jpg",kind="通用示意",
                                                source="fixture",license="fixture",credit="test")
            (root/"director.json").write_text(json.dumps(plan))
            (root/"script.md").write_text((ROOT/"examples/heixiang/oven/script.md").read_text())
            (root/"assets/audio/timeline.json").write_text(json.dumps(tl))
            d.build(root)
            d.build(root,verify=True)
            plate.write_bytes(b"v2")
            with self.assertRaisesRegex(ValueError,"失效"):
                d.build(root,verify=True)

    def test_sampling_quarters(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            (p/"assets/audio").mkdir(parents=True)
            (p/"assets/audio/timeline.json").write_text(json.dumps(dict(profile="heixiang-bef",total_duration=500)))
            rows=[dict(frames=[t-.2,t,t+.6],cue=t,answers={}) for t in range(5,500,10)]
            rows[-1]["answers"]={"main":495}
            (p/"review.json").write_text(json.dumps(rows))
            (p/"director.json").write_text("{}")
            pts=verify_ship.compute_sample_times(folder)
            self.assertIn(495,pts)
            self.assertLess(max(b-a for a,b in zip(pts,pts[1:])),150)
            self.assertEqual(review_cut.seconds("00:01:39,010"),99.01)

    def test_long_tail(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"assets/audio"
            p.mkdir(parents=True)
            t={"profile":"heixiang-bef","total_duration":401,"suggested_acts":[{"start":i*10,"end":i*10+10} for i in range(40)]}
            (p/"timeline.json").write_text(json.dumps(t))
            (p.parent.parent/"director.json").write_text("{}")
            review = [dict(cue=i*10+3,answers={}) for i in range(40)]
            (p.parent.parent/"review.json").write_text(json.dumps(review))
            pts=verify_ship.compute_sample_times(folder)
            self.assertEqual((pts[0],pts[-1],len(pts)),(0,400.95,10))


    def test_spoken_object(self):
        plan,sec,tl = load("oven")
        plan.update(object="续费",objectTerms=["续个费","续费"])
        sec[0]["text"] += "你续个费。"
        sec[-1]["text"] += "等你下次续费。"
        d.validate(plan,sec)
        plan["objectTerms"]=["续个费"]
        with self.assertRaisesRegex(ValueError,"首尾"):
            d.validate(plan,sec)

    def test_cover_protection(self):
        shots,fx,review = d.compile_plan(*load("oven"))
        self.assertEqual(fx[0]["t"],.5)
        self.assertEqual(shots[0]["cue"],.5)
        self.assertEqual(review[0]["cueFrame"],12)
        self.assertLess(shots[0]["spokenCue"],.5)

    def test_locked_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"revision.json").write_text("{}")
            with self.assertRaisesRegex(ValueError,"已锁"):
                d.story(p,mock=True)
            self.assertFalse((p/"assets").exists())

    def test_bef_story_roundtrip(self):
        import subprocess
        from shutil import copy
        from bef_media import captions as composite
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            cli = [sys.executable,ROOT/"scripts/bef.py"]
            def run(*args, ok=True):
                result=subprocess.run(cli+list(args), capture_output=True,text=True)
                self.assertEqual(result.returncode==0,ok,result.stderr)
                return result.stderr
            run("init",p)
            self.assertTrue((p/"director.json").is_file())
            run("story",p,"--check",ok=False)
            for f in ("director.json","script.md"):
                copy(ROOT/"examples/heixiang/chat"/f,p/f)
            run("init",p)
            run("story",p,"--check")
            run("story",p,"--mock")
            run("story",p,"--verify")
            self.assertIn("assets/direction.js",(p/"index.html").read_text())
            self.assertIn("新目录",run("story",p,"--mock",ok=False))
            tl=json.loads((p/"assets/audio/timeline.json").read_text())
            self.assertTrue(tl["mock"])
            rows = review_cut.captions(p/"director.srt")
            self.assertEqual(rows[0][0],.5)
            work=p/"temp"
            work.mkdir()
            composite(p,work,round(tl["total_duration"]*24))
            self.assertEqual((work/"captions.srt").read_bytes(),(p/"director.srt").read_bytes())
            review=json.loads((p/"review.json").read_text())
            for r in review:
                for at in r["answers"].values():
                    self.assertIn(at,[row[0] for row in rows])
            (p/"captions.srt").write_text("1\n00:00:00,500 --> 00:00:01,500\n先排队的是网络\n")
            self.assertIn("提前揭晓",run("plan",p,ok=False))
            (p/"captions.srt").unlink()
            tl["speaker"]="wrong_voice"
            (p/"assets/audio/timeline.json").write_text(json.dumps(tl))
            self.assertIn("大壹",run("story",p,"--verify",ok=False))


if __name__ == "__main__":
    unittest.main()
