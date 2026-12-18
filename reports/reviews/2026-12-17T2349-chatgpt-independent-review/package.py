#!/usr/bin/env python3
"""Build one ZIP of the review, original input files and evidence."""
import argparse,hashlib,zipfile
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--input',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
root=Path(__file__).resolve().parent
files={str(x.relative_to(root)):x for x in root.rglob('*')
       if x.is_file() and '__pycache__' not in x.parts and x.name!='SHA256SUMS.txt'}
files.update({'input/'+str(x.relative_to(a.input)):x for x in a.input.rglob('*') if x.is_file()})
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
manifest=''.join(sha(path)+'  '+name+'\n' for name,path in sorted(files.items()))
(root/'SHA256SUMS.txt').write_text(manifest)
with zipfile.ZipFile(a.output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name,path in sorted(files.items()):z.write(path,name)
 z.write(root/'SHA256SUMS.txt','SHA256SUMS.txt')
with zipfile.ZipFile(a.output) as z:
 assert z.testzip() is None
 for row in z.read('SHA256SUMS.txt').decode().splitlines():
  expected,name=row.split('  ',1)
  assert hashlib.sha256(z.read(name)).hexdigest()==expected,name
print(a.output, 'SHA256',sha(a.output),'members',len(files)+1)
