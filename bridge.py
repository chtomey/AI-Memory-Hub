"""Convert extension snapshots to a local vault, Drive archive and MCP queue."""
import json, re, os, hashlib, time
from pathlib import Path
from naming import stem,available,note_path,date_label

def unpack(data):
    src=data['source']
    if data.get('schema')!='aimh/1' or src not in ('Gemini','ChatGPT'):
        raise ValueError('Unexpected format')
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,160}',data['id']):
        raise ValueError('Invalid id')
    cid=src+'-'+data['id']
    title=' '.join(data['title'].split())[:200]
    rows=[]
    for i,m in enumerate(data['messages']):
        role=m['role']
        if role not in ('assistant','user','transcript') or not isinstance(m['text'],str):raise ValueError('Invalid message')
        body=m['text'].strip()
        if not body:continue
        mid=m.get('id') or hashlib.sha256((str(i)+role+body).encode()).hexdigest()
        rows.append([src,cid,mid,title,str(int(data['at'])/1000),role,body])
    if not rows:raise ValueError('Empty snapshot')
    return rows

def atomic(path,body):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.part')
    tmp.write_bytes(body)
    tmp.replace(path)

def markdown(rows,at):
    # Indent untrusted chat as literal text in Obsidian, including embeds.
    def literal(text):return '\n'.join('    '+line for line in text.splitlines())
    return ('# '+stem(rows,at)+'\n\n'+date_label(rows,at)+'\n\n'+'\n\n'.join(
        '## '+r[5]+'\n\n'+literal(r[-1]) for r in rows)+'\n').encode()

def publish(rows,vault,at):
    src,cid=rows[0][:2]
    dest,marker=note_path(vault/src,rows,at)
    if not dest.exists() or dest.stat().st_mtime_ns<=at*1000000:
        atomic(dest,marker+markdown(rows,at))
        os.utime(dest,ns=(at*1000000,at*1000000))

def collect(root,vault,inbox,done):
    for path in root.glob('*.json'):
        try:
            if path.is_symlink() or path.stat().st_size>64000000:continue
            st=path.stat()
            cache=done/('browser-'+hashlib.sha256(str((path.name,st.st_size,st.st_mtime_ns)).encode()).hexdigest())
            if cache.exists():continue
            blob=path.read_bytes()
            h=hashlib.sha256(blob).hexdigest()
            if (done/h).exists():
                cache.touch()
                continue

            data=json.loads(blob)
            if not isinstance(data,dict) or data.get('schema')!='aimh/1':continue
            rows=unpack(data)
            at=int(data['at'])
            target=available(inbox,stem(rows,at),'.json',blob)
            if target.exists():continue
            publish(rows,vault,at)
            atomic(target,blob)
        except Exception as err:
            print(time.ctime(),'browser import',type(err).__name__,flush=True)
