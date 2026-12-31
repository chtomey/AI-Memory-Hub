import sys, os, json, time, uuid, hashlib
from pathlib import Path

BASE = Path(__file__).resolve().parent
DRIVE = Path(os.getenv('MEMORY_DRIVE', r'G:\我的云端硬盘\AI-Memory'))
SOURCES = ('ChatGPT', 'Gemini')

def enqueue(source, text, base=BASE):
    if source not in SOURCES or not text.strip():
        raise ValueError('请选择平台并提供非空文本')
    ident = 'clip-' + hashlib.sha256((source + '\n' + text).encode()).hexdigest()
    now = time.time()
    title = text.strip().splitlines()[0][:90]
    if source == 'ChatGPT':
        msg = dict(author=dict(role='transcript'), create_time=now, content=dict(parts=[text]))
        item = dict(id=ident, title=title, mapping={ident:dict(message=msg)})
    else:
        item = dict(title=title, text=text, time=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(now)))
    folder = base / 'Inbox'
    folder.mkdir(exist_ok=True)
    dest = folder / (source + '-' + ident + '.json')
    if dest.exists():
        return False
    tmp = folder / (uuid.uuid4().hex + '.part')
    tmp.write_text(json.dumps([item], ensure_ascii=False), encoding='utf-8')
    tmp.replace(dest)
    return True

def scan(root, base=BASE):
    for source in SOURCES:
        for path in (root / source).glob('*.md'):
            try:
                if time.time() - path.stat().st_mtime >= 2:
                    enqueue(source, path.read_text(encoding='utf-8-sig'), base)
            except (OSError, ValueError) as exc:
                print(time.ctime(),type(exc).__name__,flush=True)

def dialog():
    import tkinter as tk
    from tkinter import messagebox
    win=tk.Tk()
    win.title('AI Memory · 快速归档')
    win.attributes('-topmost',True)
    tk.Label(win,text='核对或编辑下方内容，再选择来源。仅提交框内文字到 Google Drive 和科研服务器。',pady=12).pack()
    box=tk.Text(win,width=76,height=17,wrap='word',undo=True)
    box.pack(padx=16)
    try:box.insert('1.0',win.clipboard_get())
    except tk.TclError:pass
    def save(source):
        try:
            added=enqueue(source,box.get('1.0','end-1c'))
        except Exception as e:
            messagebox.showerror('未保存',str(e),parent=win)
            return
        messagebox.showinfo('AI Memory','已加入本地同步队列' if added else '这段文字已在收件夹中',parent=win)
        win.destroy()
    for s in SOURCES:
        tk.Button(win,text='保存 '+s,width=19,command=lambda src=s:save(src)).pack(side='left',padx=16,pady=14)
    tk.Button(win,text='取消',command=win.destroy).pack(side='right',padx=16)
    win.bind('<Escape>',lambda e:win.destroy())
    win.mainloop()

if __name__=='__main__':
    dialog()
