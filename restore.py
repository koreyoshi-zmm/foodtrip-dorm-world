#!/usr/bin/env python3
import pathlib,hashlib,json,sys,urllib.request,shutil
P=pathlib.Path
repo=P(__file__).resolve().parent
dest=P(sys.argv[1]).resolve()
if dest.exists() and any(dest.iterdir()):raise SystemExit('请选择空目录')
manifest=json.loads((repo/'snapshot.json').read_text())
assert 'world/level.dat' in manifest
for path,parts in manifest.items():
 f=(dest/path).resolve()
 if dest not in f.parents:raise ValueError(path)
 if parts is None:
  f.mkdir(parents=True,exist_ok=True);continue
 if f.exists():
  print('文件系统忽略大小写，另存冲突文件',path,'。正式迁移请在区分大小写的 Linux 文件系统还原。')
  f=dest/'_case_conflicts'/path
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('xb') as out:
  for h in parts:
   b=(repo/'data'/h).read_bytes()
   if hashlib.sha256(b).hexdigest()!=h:raise ValueError(path)
   out.write(b)
print('OK',sum(x is not None for x in manifest.values()),'files, playerdata',len(list((dest/'world/playerdata').glob('*.dat'))))
if '--mods' in sys.argv:
 for path,(digest,urls) in json.loads((dest/'mods.json').read_text()).items():
  p=(dest/path).resolve()
  if p.parent!=dest/'mods':raise ValueError(path)
  if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==digest:continue
  for url in urls:
   try:
    b=urllib.request.urlopen(url,timeout=90).read()
    if hashlib.sha256(b).hexdigest()==digest:p.write_bytes(b);break
   except Exception:pass
  else:print('请从原整合包补齐',path,digest)

