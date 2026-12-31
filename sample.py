import json,zipfile,sys,os
from pathlib import Path
from sync import files,parse
f=Path("work/sample.zip")
with zipfile.ZipFile(f,"w") as z:
    z.writestr("conversations-000.json",json.dumps([dict(id="abc",mapping={"m":dict(message=dict(author=dict(role="user"),content=dict(parts=["高血压和心脏病的关联"])) )})]))
    z.writestr("Takeout/My Activity/Gemini Apps/MyActivity.html",'<div class="outer-cell"><div>烤蛋糕的方法</div></div>')
    z.writestr("Takeout/My Activity/Search/MyActivity.html","ignored")
rows=[r for n,b in files(f) for r in parse(n,b)]
assert len(rows)==2
assert len(list(parse("Gemini.json",b'[{"title":"hello"}]')))==1
Path("work/sample.json").write_text(json.dumps(rows*2),encoding="ascii")
