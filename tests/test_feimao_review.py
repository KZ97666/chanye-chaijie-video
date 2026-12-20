"""Offline regression fixtures. No remote model or paid media calls."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'_video-core/scripts'))
import feimao_review as q
import blender_3d_guard as guard
import scaffold_video as scaffold
import visual_check


def label(role='headline',px=100,box=(740,100,440,110)):
    return dict(role=role,px=px,box=box,text='同一片晶圆')


class TestReview(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        for name in ('macro.jpg','one.py','two.py','three.py'):
            (self.root/name).write_text(name)
        self.shots=[dict(end=15+90*(i+1),first=20+90*i,subject='物镜',state=str(i),view='微距',
                      layout=str(i),background=str(i),benchmark='HW2',route='simulation',
                      assets=[name],text=[label()],action='流体推进',result='填满缝隙')
                    for i,name in enumerate(('one.py','two.py','three.py'))]
        self.data=dict(model='Gemini Neon',effort='High',frames=405,references={},shots=self.shots,
            cover=dict(concept='实物贯穿',difference='换到物镜侧剖',frames=15,
                       text=[label('cover')],image='macro.jpg'),
            pilots={k:k+'.mp4' for k in ('opening','mechanism','ending')})

    def save(self):
        (self.root/'visual-plan.json').write_text(json.dumps(self.data))

    def test_mobile(self):
        self.assertEqual(q.phone([label(),label('subtitle',64,(660,928,600,76))],'A'),[])
        for e in ([label(px=48)],[label(box=(80,60,220,100))],[label(),label()],
                  [label('cover',92,(570,90,700,110))],[label('subtitle',58,(600,939,720,70))]):
            self.assertTrue(q.phone(e,'B'))

    def test_plan_and_cadence(self):
        self.save()
        self.assertEqual(q.validate(self.root),[])
        self.data['effort']='Medium'
        for s in self.shots:
            s.update(state='未动',background='底图',layout='套版')
        self.shots[0]['first']=55
        self.save()
        result=str(q.validate(self.root))
        for word in ('High','0.8','重放','三段','6 秒'):
            self.assertIn(word,result)

    def test_renamed_plate(self):
        (self.root/'different.jpg').write_bytes((self.root/'macro.jpg').read_bytes())
        self.shots[0]['assets']=['macro.jpg']
        self.shots[2]['assets']=['different.jpg']
        self.assertIn('重播',str(q.plan(self.root,self.data)[0]))

    def test_old_industrial_names(self):
        scripts=self.root/'scripts'
        scripts.mkdir()
        (scripts/'build_ind_c.py').write_text('import bpy\n# feimao_cycles_3d, fake.glb\n'+
            "scene.render.engine='BLENDER_EEVEE_NEXT'\nuse_cycles=True\n"+'add_box()\n'*6)
        result,w,detail=guard.audit_project(self.root,True)
        self.assertEqual(detail['scripts'],1)
        for word in ('FORBIDDEN_EEVEE','NO_CYCLES','MISSING_ORTHO_TEX','LOWPOLY','NO_GATE'):
            self.assertIn(word,str(result))

    def test_stale_review(self):
        self.save()
        for name in self.data['pilots'].values():
            (self.root/name).write_text(name)
        marker=self.root/'gateA.approved'
        marker.touch()
        with patch.object(q,'probe',return_value=dict(width=1920,height=1080,avg_frame_rate='30/1',duration=4,has_audio=True)), \
             patch.object(visual_check,'analyse',return_value={'flags':[]}), patch('builtins.print') as log:
            self.assertTrue(q.validate(self.root,True))
            signature=log.call_args.args[1]
            note=dict(sha256=signature,reviewer='owner',authorization='fixture authorization',
                      audio='fixture audio',mobile='fixture phone',motion='fixture motion',material='fixture finish')
            marker.write_text(json.dumps(note))
            self.assertEqual(q.validate(self.root,True),[])
            (self.root/'one.py').write_text('changed')
            self.assertTrue(q.validate(self.root,True))

    def test_scaffold(self):
        p=self.root/'cover.html'
        scaffold.write_cover_html(p,1920,1080,{},'feimao-3d','DUV','晶圆|为何排队','',cover_layout='lower')
        html=p.read_text()
        self.assertIn('cover-hero.jpg',html)
        self.assertNotIn('nv_cover_macro',html)
        self.assertNotIn('底层逻辑拆解',html)
        self.assertIn('bottom:108px',html)
        self.assertNotIn('拆解 01',html)

    def test_existing_voice_lead_is_locked(self):
        self.save()
        td=self.root/'assets/audio'
        td.mkdir(parents=True)
        (td/'timeline.json').write_text('{"cover_dur":0.60}')
        self.assertIn('原声时间轴',str(q.validate(self.root)))
        self.assertIn('05-industrial',scaffold.STYLE_THEMES['black-studio-cinema']['bgm'])

    def test_fixture_plan(self):
        template=Path(q.__file__).resolve().parents[1]/'templates/visual-plan.example.json'
        data=json.loads(template.read_text())
        for name in [data['cover']['image']]+[s['assets'][0] for s in data['shots']]:
            p=self.root/name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(name)
        self.assertEqual(q.plan(self.root,data)[0],[])

    def test_no_blender_does_not_skip(self):
        issues,_,info=guard.audit_project(self.root,True)
        self.assertEqual(info['scripts'],0)
        self.assertIn('visual-plan.json',str(issues))
