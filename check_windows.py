from pathlib import Path
import sync
original=sync.subprocess.run
def run(args,**kwargs):
    args[-1]=args[-1].replace('env/bin/python','HF_HUB_OFFLINE=1 MEMORY_DB=sample.sqlite env/bin/python')
    return original(args,**kwargs)
sync.subprocess.run=run
sync.sync(Path('work/sample.zip'),Path('work/mock-drive'))
