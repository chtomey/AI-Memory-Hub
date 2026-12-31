from pathlib import Path
import unittest,tempfile
import naming,bridge

class Names(unittest.TestCase):
    def test_titles(self):
        self.assertEqual(naming.topic('Google Gemini','首条问题：如何检索？\n第二行'),'首条问题：如何检索？')
        self.assertEqual(naming.topic('ChatGPT - 标题 / 选择:*?', ''),'标题 选择')
        self.assertEqual(len(naming.topic('文'*90,'')),48)

    def test_updates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for key in ['one','two']:
                rows=[['Gemini',key,'a','相同标题','1','user','正文']]
                bridge.publish(rows,root,1700000000000)
            naming._index.clear()
            rows[0][3]='更新标题'
            rows[0][-1]='新正文'
            bridge.publish(rows,root,1700001000000)
            paths=list(root.rglob('*.md'))
            self.assertEqual(len(paths),2)
            self.assertTrue(all('相同标题' in f.name for f in paths))
            self.assertTrue(any('(2)' in f.name and '新正文' in f.read_text(encoding='utf8') for f in paths))
