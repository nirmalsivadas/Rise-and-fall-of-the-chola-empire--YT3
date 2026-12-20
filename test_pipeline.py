import tempfile, unittest, copy
from unittest.mock import patch
from demo import *
import exchange

class Production(unittest.TestCase):
    def test_cli(self):
        import pipeline
        d=self.d
        def cli(*args):
            with patch.object(sys,'argv',['pipeline.py',str(d),*args]):
                pipeline.main()
        f=d/'shot.json'
        write(f,load(d)['shots']['scene1'])
        cli('shot','insert','--file',str(f),'--before','scene2')
        self.assertEqual(load(d)['order'][1],'insert')
        cli('shot','insert','--before','scene3')
        self.assertEqual(load(d)['order'][2],'insert')
        cli('shot','insert','--remove')
        cli('restore',str(d/'checkpoints'/'000011.json'))
        self.assertEqual(load(d)['order'][1],'insert')
        cli('rights')
        self.assertIn('voice',read(d/'reports'/'rights.json')['required'])
        fake=d/'placeholder.blend'
        fake.write_bytes(b'handoff test only')
        cli('add','sceneFile',str(fake),'--rights','test','--source','placeholder')
        cli('blender-brief','scene1','sceneFile','mock camera brief')
        self.assertTrue(list((d/'requests').glob('blender-*.json')))
        with self.assertRaises(SystemExit):
            cli('render')
        self.assertIn('blocked by A',(d/'errors.log').read_text())

    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d=Path(temp.name)/'test'
        setup(self.d)
    def test_schema_and_controls(self):
        d=self.d
        m=load(d)
        m['order'].append('scene1')
        with self.assertRaises(ValueError):
            revise(d,m)
        self.assertEqual(load(d)['revision'],m['revision']-1)
        stage(d,'A','reject','recheck')
        self.assertEqual(status(d,True),'A')
        with self.assertRaises(ValueError):
            stage(d,'B')
        stage(d,'A','waive','fixture only')
        simulate(d,'BC')
        m=load(d)
        m['editorial']['script']='different'
        revise(d,m)
        self.assertEqual(status(d),'B')
        self.assertTrue(list((d/'backups').glob('*.json')))
    def test_middle_recovery(self):
        d=self.d
        simulate(d,'ABCDE')
        m=load(d)
        parts,out,_=media.plan(d,m)
        real=media.composite
        def interrupt(paths,x,p,tmp):
            if x['asset']=='art2':
                tmp.write_bytes(b'incomplete')
                raise KeyboardInterrupt
            real(paths,x,p,tmp)
        with patch.dict(media.ENGINES,local=('local-v1',interrupt)):
            with self.assertRaises(KeyboardInterrupt):
                render(d)
        self.assertFalse(out.exists())
        self.assertTrue(media.cached(parts[0][1]))
        self.assertFalse(parts[1][1].exists())
        first=parts[0][1].stat().st_mtime_ns
        status(d,True)
        self.assertEqual(first,parts[0][1].stat().st_mtime_ns)
        self.assertTrue(load(d)['qa']['passed'])
        simulate(d,'FG')
        m=load(d)
        m['analytics']=dict(metrics=dict(testPlays=1),lessons='fixture')
        revise(d,m)
        simulate(d,'H')
        self.assertIsNone(status(d))
        args=(d,'art2',d/m['assets']['art1']['file'],'test','copy','fixture','private')
        with self.assertRaises(ValueError):
            register(*args)
        register(*args,authorize=True)
        self.assertEqual(status(d),'C')
        accept(d,'art2')
        simulate(d,'CDE')
        new=render(d)
        self.assertNotEqual(new,out)
        newparts=media.plan(d,load(d))[0]
        for i in [0,2]:
            self.assertEqual(parts[i][1],newparts[i][1])
            self.assertLessEqual(parts[i][1].stat().st_mtime_ns,out.stat().st_mtime_ns)
        self.assertNotEqual(parts[1][1],newparts[1][1])
        m=load(d)
        m['shots']['extra']=copy.deepcopy(m['shots']['scene2'])
        m['order'].insert(1,'extra')
        revise(d,m)
        m=load(d)
        self.assertEqual(m['durationFrames'],556)
        del m['shots']['extra']
        m['order']=['scene1','scene3','scene2']
        revise(d,m)
        self.assertEqual(media.plan(d,load(d))[0][1][1],parts[2][1])
    def test_providers_and_inkscape(self):
        d=self.d
        src=d/'map.svg'
        src.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="360" height="640"><circle cx="180" cy="300" r="60" fill="red"/></svg>')
        register(d,'map',src,'local','svg','fixture','private')
        accept(d,'map')
        m=load(d)
        png=media.prepare(d,m['assets']['map'],m['profile'])
        r=read(ROOT/'image-request.json')
        with self.assertRaises(ValueError):
            exchange.send(d,r,'offline')
        exchange.send(d,r,'offline','manual')
        self.assertEqual(exchange.receive(d,next((d/'requests').glob('*.json')),png),r['provider'])
        x=m['shots']['scene1']
        x.update(layers=['map'],frames=30,transition='fade')
        media.composite(media.inputs(d,m,x),x,m['profile'],d/'layered.mp4')
        video=read(ROOT/'video-request.json')
        exchange.send(d,video)
        ticket=next(p for p in (d/'requests').glob('*.json') if read(p)['request']['kind']=='video')
        exchange.receive(d,ticket,d/'layered.mp4')
        media.composite([d/'layered.mp4'],dict(x,trim=0.1,frames=20),m['profile'],d/'cut.mp4')
        with self.assertRaises(ValueError):
            exchange.receive(d,ticket,d/'cut.mp4')
        with patch.dict(media.ENGINES,custom=('custom-1',media.composite)):
            x['engine']='custom'
            self.assertIn('custom',media.ENGINES)
            media.plan(d,m)
        with self.assertRaises(ValueError):
            media.inspect_inputs(d,m)
    def test_bad_media(self):
        d=self.d
        m=load(d)
        bad=d/'black.mp4'
        media.ff('-f','lavfi','-i','color=black:s=360x640:r=30','-f','lavfi','-i','anullsrc','-t',1,'-c:v','libx264','-c:a','aac',bad)
        report=media.qa(bad,m)
        self.assertFalse(report['passed'])
        self.assertFalse(report['checks']['black'])
        bad.write_bytes(b'broken')
        with self.assertRaises(RuntimeError):
            media.qa(bad,m)
        (d/m['assets']['art1']['file']).write_bytes(b'broken')
        with self.assertRaises(ValueError):
            rights(d,m)
if __name__=='__main__':
    unittest.main()
