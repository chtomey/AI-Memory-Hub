import unittest, tempfile, os
from pathlib import Path
from quick import enqueue, scan
from sync import parse

class TestQuick(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for source in ['ChatGPT','Gemini']:
                self.assertTrue(enqueue(source,'中文 test',root))
                self.assertFalse(enqueue(source,'中文 test',root))
                p=next((root/'Inbox').glob(source+'*.json'))
                row=list(parse(p.name,p.read_bytes()))[0]
                self.assertEqual((row[0],row[-1]),(source,'中文 test'))
            with self.assertRaises(ValueError):enqueue('Gemini',' ',root)
            folder=root/'ChatGPT'
            folder.mkdir()
            f=folder/'window.md'
            for n in ['one','two','two']:
                f.write_text(n)
                os.utime(f,(1,1))
                scan(root,root)
            self.assertEqual(len(list((root/'Inbox').glob('*.json'))),4)
if __name__=='__main__':unittest.main()
