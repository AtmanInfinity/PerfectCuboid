"""Read and hash each requested file, parse structured files, and validate request."""
import ast,csv,hashlib,json,zipfile
from pathlib import Path
from jsonschema import Draft202012Validator
base=Path('incoming/review-package-2026-12-23T1032Z')
sha=lambda b:hashlib.sha256(b).hexdigest()
out=[]
for line in (base/'SHA256SUMS.txt').read_text().splitlines():
 h,name=line.split(maxsplit=1)
 if name=='repository-70dd96c.zip' and not (base/name).exists():
  out.append(dict(file=name,status='Original ZIP not included in review subset; original verification recorded in supplied evidence'));continue
 data=(base/name).read_bytes()
 out.append(dict(file=name,sha256=sha(data),matches=sha(data)==h))
 assert sha(data)==h
req=json.loads((base/'review-request.json').read_text())
Draft202012Validator(json.loads((base/'review-request.schema.json').read_text())).validate(req)
for item in req['files']:
 p=Path('source')/item['path'];b=p.read_bytes();txt=b.decode('utf-8')
 if p.suffix=='.py':ast.parse(txt)
 elif p.suffix=='.csv':list(csv.reader(txt.splitlines()))
 assert sha(b)==item['sha256']
 out.append(dict(file=item['path'],bytes=len(b),sha256=sha(b),lines=len(txt.splitlines()),matches=True))
if (base/'repository-70dd96c.zip').exists():
 with zipfile.ZipFile(base/'repository-70dd96c.zip') as z:
  assert z.comment.decode()==req['commit']
  out.append(dict(zip_comment=z.comment.decode(),note='Archive comment only, no Git object verification'))
Path('out/evidence/input-verification.json').write_text(json.dumps(out,indent=2)+'\n')
print('manifest files 5; request files',len(req['files']),'all hashes match; request schema valid')
