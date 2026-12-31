import json, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch,Mock
from bridge import collect
import sync

class ImportTests(unittest.TestCase):
    def test_paste_and_history(self):
        with tempfile.TemporaryDirectory() as td, patch('sync.subprocess.run',return_value=Mock(stdout=b'ok')):
            root=Path(td)
            vault=root/'vault'
            drive=root/'drive'
            text='粘贴的历史记录'
            d=dict(schema='aimh/1',source='ChatGPT',id='paste-demo',title='Example',at=1750000000000,messages=[dict(role='transcript',text=text)])
            (root/'a.aimemory.json').write_text(json.dumps(d))
            collect(root,vault,root/'in',root/'done')
            sync.sync(next((root/'in').iterdir()),drive,vault)
            z=root/'sample.zip'
            with zipfile.ZipFile(z,'w') as f:
                f.writestr('conversations-000.json',json.dumps([dict(id='existing',mapping={'m':dict(message=dict(author=dict(role='user'),content=dict(parts=['original chat'])))})]))
            sync.sync(z,drive,vault)
            for base in (vault,drive/'Markdown'):
                self.assertEqual(len(list(base.rglob('*.md'))),2)
                self.assertIn(text,next(base.rglob('Example.md')).read_text(encoding='utf8'))
                self.assertIn('original chat',next(base.rglob('original chat.md')).read_text(encoding='utf8'))
