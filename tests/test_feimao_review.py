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
from PIL import Image
import verify_ship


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
            cover=dict(layout='lower',alternative='上方微距',concept='实物贯穿',difference='换到物镜侧剖',frames=15,
                       text=[label('cover')],image='macro.jpg'),
            pilots={k:k+'.mp4' for k in ('opening','mechanism','ending')})

    def save(self):
        (self.root/'visual-plan.json').write_text(json.dumps(self.data))

    def test_design_must_have_motion(self):
        self.shots[0].update(action='背景闪烁',assets=['source.png'])
        errors=str(q.plan(self.root,self.data,design=True)[0])
        self.assertIn('有效动作',errors)
        self.assertIn('逐帧演算代码',errors)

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
            unused=self.root/'three.py'
            unused.unlink()
            self.assertTrue(q.validate(self.root,pilots_only=True))
            signature=log.call_args.args[1]
            note=dict(sha256=signature,reviewer='owner',authorization='fixture authorization',
                      audio='fixture audio',cover='fixture cover',variety='fixture variety',mobile='fixture phone',motion='fixture motion',material='fixture finish')
            review=self.root/'review'
            review.mkdir()
            (review/'pilots.approved').write_text(json.dumps(note))
            self.assertEqual(q.validate(self.root,pilots_only=True),[])
            self.assertTrue(q.validate(self.root,True))
            unused.write_text('final scene')
            self.assertEqual(q.validate(self.root,pilots_only=True),[])
            self.assertTrue(q.validate(self.root,True))
            note['sha256']=log.call_args.args[1]
            marker.write_text(json.dumps(note))
            self.assertEqual(q.validate(self.root,True),[])
            (self.root/self.data['pilots']['ending']).write_text('new clip')
            self.assertTrue(q.validate(self.root,pilots_only=True))
            self.assertTrue(q.validate(self.root,True))
            (self.root/self.data['pilots']['ending']).write_text(self.data['pilots']['ending'])
            (self.root/'one.py').write_text('changed')
            self.assertTrue(q.validate(self.root,True))

    def test_repeated_background_and_cover(self):
        self.shots[2]['background']=self.shots[0]['background']
        self.data['cover'].pop('alternative')
        errors=str(q.plan(self.root,self.data)[0])
        self.assertIn('30 秒内重复',errors)
        self.assertIn('两种不同',errors)
        self.data['cover'].update(layout='series',series='同一系列')
        self.assertEqual(q.cover_design(self.data['cover']),[])

    def test_similar_plates(self):
        im=Image.new('L',(1344,756))
        for x in range(0,1344,120):
            im.paste(160,(x,100,x+55,620))
        a,b=self.root/'a.jpg',self.root/'b.jpg'
        im.save(a,quality=95)
        im.point(lambda x:int(x*.9)).save(b,quality=70)
        self.assertLessEqual(bin(q.plate_signature(a)^q.plate_signature(b)).count('1'),10)

    def test_model_budget(self):
        for i in range(3,20):
            self.shots.append(dict(self.shots[-1],end=105+90*i,first=20+90*i,
                                   state=str(i),view=str(i),background=str(i),layout=str(i)))
        self.data['frames']=1935
        self.data['references']['hardware']=dict(model='fixture',source='one',secondView='two',
            features=list('abcde'),rights='fixture',date='fixture',unknown='fixture')
        for s in self.shots:
            s.update(modelId='same',route='footage',ref='hardware',assets=[s['state']+'.mp4'])
        errors=str(q.plan(self.root,self.data,design=True)[0])
        self.assertIn('20%',errors)
        self.assertIn('三种实物',errors)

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
        self.assertIn('不同角度',str(q.plan(self.root,data,design=True)[0]))
        data['references']['tray']['secondView']='fixture second angle'
        self.assertEqual(q.plan(self.root,data,design=True)[0],[])
        for name in [data['cover']['image']]+[v for s in data['shots'] for v in s['assets']]:
            p=self.root/name
            p.parent.mkdir(parents=True,exist_ok=True)
            if p.suffix=='.jpg':
                Image.new('RGB',(1344,756),(sum(map(ord,name))%255,5,8)).save(p)
            else:
                p.write_text('drawSimulationFlow(g,t)')
        self.assertEqual(q.plan(self.root,data)[0],[])
        data['shots'][0]['assets'].pop()
        self.assertIn('独立运动源',str(q.plan(self.root,data)[0]))

    def test_material_review_bound_to_original(self):
        path=self.root/'tray.jpg'
        Image.new('RGB',(1344,756)).save(path)
        shots=[dict(route='studio',plate='tray.jpg',benchmark='NV2')]
        self.assertTrue(q.material_review(self.root,shots))
        (self.root/'review').mkdir()
        (self.root/'review/first-plate.json').write_text(json.dumps(dict(
            plate='tray.jpg',benchmark='NV2',at=13,reviewer='Codex',
            material='fixture only',sha256=q.file_hash(path).hex())))
        self.assertEqual(q.material_review(self.root,shots),[])
        Image.new('RGB',(1344,756),'white').save(path)
        self.assertTrue(q.material_review(self.root,shots))

    def test_retired_inputs(self):
        for route in ['D1','cycles','Blender']:
            self.shots[0]['route']=route
            self.assertIn('合法工艺',str(q.plan(self.root,self.data)[0]))
        (self.root/'one.py').write_text('import bpy')
        (self.root/'d1.js').write_text('start()')
        self.assertEqual(len(q.production_errors(self.root)),2)
        self.assertTrue(verify_ship.run_static_guard(str(self.root),'feimao-3d')[0])
        self.assertFalse(verify_ship.run_static_guard(str(self.root),'panghu')[0])

    def test_fixed_layer_needs_action(self):
        a=self.root/'assets'
        a.mkdir()
        for code in ('S.drawPlate(g,k); S.drawSweep(g,t)', 'S.drawPhoto(g,k,{zoom:t})'):
            (a/'act01.js').write_text(code)
            self.assertTrue(verify_ship.run_static_guard(str(self.root),'feimao-3d')[0])

    def test_lookdev_has_no_approval(self):
        im=Image.new('RGB',(1344,756))
        plate=self.root/'source.png'
        im.save(plate)
        (self.root/'07-英伟达NVL72.mp4').touch()
        with patch.object(q,'frame',return_value=im):
            q.lookdev(self.root,'NV1',6.6,plate,self.root)
        with Image.open(self.root/'source-NV1-6.6-360.png') as proof:
            self.assertEqual(proof.size,(728,203))
        self.assertFalse((self.root/'gateA.approved').exists())

    def test_no_blender_does_not_skip(self):
        issues,_,info=guard.audit_project(self.root,True)
        self.assertEqual(info['scripts'],0)
        self.assertIn('visual-plan.json',str(issues))
