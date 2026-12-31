import json,hashlib,re,zipfile,sys,time,os,subprocess,traceback
from pathlib import Path
from naming import stem,available
from bridge import unpack, collect, publish
from html.parser import HTMLParser
def digest(b):return hashlib.sha256(b).hexdigest()
def key(x):return digest(str(x).encode())
class Activity(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows=[];self.depth=0
    def handle_starttag(self,t,a):
        if t=='div':
            if self.depth:self.depth+=1
            elif 'outer-cell' in dict(a).get('class','').split():self.depth=1;self.buf=[]
        if self.depth and t in ('div','br','p','li'):self.buf.append('\n')
    def handle_data(self,s):
        if self.depth:self.buf.append(s)
    def handle_endtag(self,t):
        if t=='div' and self.depth:
            self.depth-=1
            if not self.depth:self.rows.append({'text':''.join(self.buf).strip()})
def parse(name,b):
    if name.lower().endswith('.html'):
        p=Activity();p.feed(b.decode('utf-8-sig'));data=p.rows
    else:data=json.loads(b)
    if isinstance(data,dict) and data.get('schema')=='aimh/1':
        yield from unpack(data)
        return
    if not isinstance(data,list):raise ValueError('expected list')
    for c in data:
        if 'mapping' in c:
            cid=c.get('conversation_id') or c.get('id')
            if not cid:raise ValueError('missing conversation ID')
            for mid,node in c['mapping'].items():
                m=node.get('message')
                if not m:continue
                content=m.get('content') or {}
                parts=content.get('parts') or [content.get('text') or content]
                body='\n'.join(x if isinstance(x,str) else json.dumps(x,ensure_ascii=False) for x in parts)
                if body.strip():yield ['ChatGPT',cid,mid,c.get('title') or '',str(m.get('create_time') or ''),m['author']['role'],body]
        elif 'gemini' in name.lower() or 'bard' in name.lower():
            body=c.get('text') or json.dumps(c,ensure_ascii=False,sort_keys=True)
            cid=key(body);yield ['Gemini',cid,cid,c.get('title','Gemini Activity')[:120],c.get('time',''),'activity',body]
        else:raise ValueError('unrecognized conversation')
def files(f):
    if f.suffix.lower()=='.zip':
        with zipfile.ZipFile(f) as z:
            for n in z.namelist():
                if re.search(r'(^|/)conversations(?:[-_]\d+)?\.json$',n,re.I) or re.search(r'/(?:[^/]*(?:gemini|bard)[^/]*)/[^/]+\.(json|html)$',n,re.I):
                    yield n,z.read(n)
    else:yield f.name,f.read_bytes()
def sync(f,drive,vault=None):
    count=0
    for n,b in files(f):
        h=digest(b)
        rows=list(parse(n,b))
        if not rows:continue
        history={}
        if rows[0][0]=='ChatGPT' and b.lstrip().startswith(b'['):
            for row in rows:
                if row[5] in ('user','assistant','transcript'):
                    history.setdefault(row[1],[]).append(row)
            for cid,items in history.items():
                items.sort(key=lambda r:float(r[4] or 0))
                # Keep untrusted export IDs out of filesystem paths.
                note=[r[:] for r in items]
                note[0][1]='history-'+key(cid)[:32]
                stamp=int(f.stat().st_mtime*1000)
                if vault:publish(note,vault,stamp)
                publish(note,drive/'Markdown',stamp)
        folder=drive/rows[0][0];folder.mkdir(parents=True,exist_ok=True)
        snapshot_file=b.lstrip().startswith(b'{')
        at=int(float(rows[0][4])*1000) if snapshot_file else int(f.stat().st_mtime*1000)
        dest=available(folder,stem(rows,at,batch=not snapshot_file),Path(n).suffix.lower(),b)
        if not dest.exists():
            tmp=dest.with_suffix('.part');tmp.write_bytes(b);tmp.replace(dest)
        if digest(dest.read_bytes())!=h:raise IOError('Drive local copy mismatch')
        if b.lstrip().startswith(b'{') and rows[0][1].startswith(('ChatGPT-','Gemini-')):
            snapshot=json.loads(b)
            if isinstance(snapshot,dict):publish(rows,drive/'Markdown',int(snapshot['at']))
        result=subprocess.run(['ssh','-T','-o','BatchMode=yes','-o','ConnectTimeout=12',os.getenv('MEMORY_HOST','memory-server'),'cd ai-memory-hub && env/bin/python server.py ingest'],input=json.dumps(rows,ensure_ascii=False).encode(),check=True,creationflags=subprocess.CREATE_NO_WINDOW,capture_output=True,timeout=3600)
        print(time.ctime(),h,result.stdout.decode(),flush=True);count+=len(rows)
    if not count:raise ValueError('no supported messages')
if __name__=='__main__':
    config=Path(__file__).with_name('local.json')
    opts={}
    if config.exists():
        opts=json.loads(config.read_text(encoding='utf-8-sig'))
        for k,v in opts.items():
            if k in ('MEMORY_HOST','MEMORY_DRIVE'):os.environ[k]=v
    base=Path(__file__).resolve().parent
    sys.stderr=sys.stdout=open(base/'sync.log','a',encoding='utf-8',buffering=1)
    print(time.ctime(),'started')
    inbox=base/'Inbox';inbox.mkdir(exist_ok=True)
    done=base/'processed';done.mkdir(exist_ok=True)
    from quick import scan, DRIVE
    root=Path(opts.get('downloads',Path.home()/'Downloads'/'AI-Memory'))
    vault=Path(opts.get('vault',Path.home()/'Documents'/'AI Memory Vault'))
    roots=list(dict.fromkeys([root]+[Path(x) for x in opts.get('extra_downloads',[])]))
    print('Monitoring',len(roots),'download folders',flush=True)
    while True:
        for folder in roots:
            try:collect(folder,vault,inbox,done)
            except Exception:traceback.print_exc()
        if (base/'enable-drive-import.flag').exists():
            try:scan(DRIVE.parent/'AI Chats Auto Save',base)
            except Exception:traceback.print_exc()
        for f in inbox.iterdir():
            if f.suffix.lower() not in ('.zip','.html','.json') or not f.is_file():continue
            try:
                if time.time()-f.stat().st_mtime<2:continue
                cached=done/(key((f.name,f.stat().st_size,f.stat().st_mtime_ns))+'.ok')
                if cached.exists():continue
                with f.open('rb') as fp:h=hashlib.file_digest(fp,'sha256').hexdigest()
                marker=done/h
                if marker.exists():cached.touch();continue
                sync(f,DRIVE,vault)
                marker.touch();cached.touch()
            except Exception:traceback.print_exc()
        if '--once' in sys.argv:break
        time.sleep(5)

