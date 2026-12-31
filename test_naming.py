from pathlib import Path
import unittest,tempfile
import naming,bridge

class Names(unittest.TestCase):
    def test_titles(self):
        self.assertEqual(naming.topic('Google Gemini','首条问题：如何检索？\n第二行'),'首条问题：如何检索')
        self.assertEqual(naming.topic('ChatGPT - 标题 / 选择:*?', ''),'标题 选择')
        self.assertEqual(naming.topic('文献检索 - Google Gemini','正文'),'文献检索')
        self.assertEqual(naming.topic('Gemini','请帮我设计研究方案。具体要求'),'设计研究方案')
        self.assertEqual(naming.topic('CON','正文'),'_CON')
        self.assertEqual(len(naming.topic('文'*90,'')),24)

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
            self.assertEqual({p.name for p in paths},{'相同标题.md','相同标题 (2).md'})
            for p in paths:self.assertIn('归档日期 2023-',p.read_text(encoding='utf8'))
            self.assertTrue(any('(2)' in f.name and '新正文' in f.read_text(encoding='utf8') for f in paths))

