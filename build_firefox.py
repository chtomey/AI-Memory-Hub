import json, pathlib, shutil
root=pathlib.Path('extension')
dest=pathlib.Path('firefox')
dest.mkdir(exist_ok=True)
for p in root.iterdir():
    if p.is_file():shutil.copy(p,dest/p.name)
m=json.loads((root/'manifest.json').read_text(encoding='utf8'))
m['background']={'scripts':['naming.js','worker.js']}
m['browser_specific_settings']={'gecko':{'id':'ai-memory-hub@chtomey.github.io','strict_min_version':'140.0'}}
(dest/'manifest.json').write_text(json.dumps(m,indent=2),encoding='utf8')
