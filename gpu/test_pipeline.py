"""CPU integration check. Substitute synthetic frames only at the GPU boundary."""
import json, os, subprocess as sp, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import nullcontext
from gpu import pipeline as p

class PipelineTest(unittest.TestCase):
    def test_graphs(self):
        for vertical in (True,False):
            for image in (None,'key.png'):
                graph=p.graph('test',1,vertical,image,33)
                self.assertEqual(graph['8']['inputs']['height']>graph['8']['inputs']['width'], vertical)
                for node in graph.values():
                    for value in node['inputs'].values():
                        if isinstance(value,list): self.assertIn(value[0],graph)
                if image:
                    self.assertEqual(graph['8']['inputs']['start_image'],['4',0])
                    self.assertEqual(graph['11']['inputs']['latent_image'],['8',2])
    def test_mux(self):
        old=Path.cwd()
        self.addCleanup(os.chdir,old)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for d in ['scene','Export','input']: (root/d).mkdir()
            def ff(*a): sp.run(['ffmpeg','-loglevel','error','-f','lavfi','-i',*a],check=True)
            ff('sine=duration=1',str(root/'scene/voice.wav'))
            ff('color=blue:s=96x64','-frames:v','1','-threads','1',str(root/'test.png'))
            scene=dict(start=0,end=1,line='test',pair=False,place='city',light='day',rain=False,action='walk')
            (root/'Export/storyboard.json').write_text(json.dumps(dict(length=1,scenes=[scene])))
            def mock(home,proc,g):
                return [root/'test.png']*g['8']['inputs'].get('length',1)
            with patch.object(p,'ROOT',root),patch.object(p,'install'),patch.object(p,'server',return_value=nullcontext()),patch.object(p,'generate',side_effect=mock) as queue:
                p.run(root,True)
                self.assertFalse((root/'Export/reel.mp4').exists())
                p.run(root)
                p.run(root)
                self.assertEqual(queue.call_count,2)
                scene["end"]=0.99
                (root/"Export/storyboard.json").write_text(json.dumps(dict(length=1,scenes=[scene])))
                p.run(root)
                self.assertEqual(queue.call_count,4)
                data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json','Export/reel.mp4']))
                self.assertEqual([x['codec_type'] for x in data['streams']],['video','audio'])
                self.assertAlmostEqual(float(data['streams'][0]['duration']),1,places=1)
            os.chdir(old)

class DownloadTest(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.home=Path(t.name)
        self.file=self.home/'models/checkpoints/test.safetensors'
        self.file.parent.mkdir(parents=True)
        self.part=self.file.with_suffix('.part')
        patcher=patch.object(p,'MODELS',[['checkpoints/test.safetensors',6,p.hashlib.sha256(b'abcdef').hexdigest()]])
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_resume(self):
        self.part.write_bytes(b'abcd')
        with patch.object(p.shutil,'disk_usage') as disk,patch.object(p.sp,'run') as curl:
            disk.return_value.free=2_000_000_002
            curl.side_effect=lambda *a,**kw:self.part.write_bytes(b'abcdef')
            p.install(self.home,[0])
            self.assertIn('-C',curl.call_args.args[0])
            self.assertEqual(self.file.read_bytes(),b'abcdef')
            p.install(self.home,[0])
            curl.assert_called_once()

    def test_verify_finished_partial(self):
        self.part.write_bytes(b'abcdef')
        with patch.object(p.sp,'run') as curl:
            p.install(self.home,[0])
            curl.assert_not_called()
        self.assertTrue(self.file.exists())

    def test_corruption(self):
        self.part.write_bytes(b'abcdez')
        with self.assertRaisesRegex(RuntimeError,'Invalid download'): p.install(self.home,[0])
        self.assertFalse(self.file.exists())

    def test_low_disk(self):
        with patch.object(p.shutil,'disk_usage') as disk,patch.object(p.sp,'run') as curl:
            disk.return_value.free=100
            with self.assertRaisesRegex(RuntimeError,'GB free'): p.install(self.home,[0])
            curl.assert_not_called()

class NotebookTest(unittest.TestCase):
    def test_notebook_compiles(self):
        book=json.loads((p.ROOT/'gpu/Studio.ipynb').read_text())
        for cell in book['cells']:
            if cell['cell_type']=='code':
                compile(''.join(cell['source']),'studio','exec')
