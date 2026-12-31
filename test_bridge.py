from pathlib import Path
import tempfile, unittest,json
from bridge import collect, unpack
import sync
from unittest.mock import patch,Mock

class Pipeline(unittest.TestCase):
    def test_bridge(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            inbox=root/'in';vault=root/'vault';drive=root/'drive'
            for src in ['ChatGPT','Gemini']:
                for t in [101,100]:
                    d=dict(schema='aimh/1',source=src,id='foo',title='测试',at=t*1000,
                           messages=[dict(role='user',text='query'),dict(role='assistant',text='reply '+str(t))])
                    (root/f'{src}-{t}.aimemory.json').write_text(json.dumps(d))
            collect(root,vault,inbox,root/'done')
            self.assertEqual(len(list(inbox.iterdir())),4)
            with patch('sync.subprocess.run',return_value=Mock(stdout=b'ok')) as run:
                for f in inbox.iterdir():sync.sync(f,drive)
                self.assertEqual(run.call_count,4)
            for dest in (vault,drive/'Markdown'):
                self.assertEqual(len(list(dest.rglob('*.md'))),2)
                for p in dest.rglob('*.md'):self.assertIn('reply 101',p.read_text(encoding='utf8'))
            with self.assertRaises(ValueError):unpack(dict(d,id='../outside'))
if __name__=='__main__':unittest.main()
