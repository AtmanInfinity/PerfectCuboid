import pathlib,hashlib,json,csv,io,zipfile
h=pathlib.Path(__file__).resolve().parent;r=h.parent/'repo'
p=next((h.parent).glob('review-package-*'));req=json.loads((p/'review-request.json').read_text())
out=[]
for x in req['files']:
 b=(r/x['path']).read_bytes();t=b.decode('utf-8')
 if x['path'].endswith('.csv'):list(csv.reader(io.StringIO(t)))
 if x['path'].endswith('.py'):compile(t,x['path'],'exec')
 sha=hashlib.sha256(b).hexdigest();out.append(dict(path=x['path'],sha256=sha,matches=sha==x['sha256'],lines=len(t.splitlines())))
assert all(x['matches'] for x in out)
sums=[]
for line in (p/'SHA256SUMS.txt').read_text().splitlines():
 sha,name=line.split(maxsplit=1);name=name.lstrip('*');sums.append(dict(name=name,matches=hashlib.sha256((p/name).read_bytes()).hexdigest()==sha))
assert all(x['matches'] for x in sums)
with zipfile.ZipFile(p/'repository-4078237.zip') as z:comment=z.comment.decode()
assert comment==req['commit']
(h/'input-audit.json').write_text(json.dumps(dict(files=out,package_sums=sums,archive_comment=comment),indent=2)+'\n')
print('PASS',len(out),'requested files;',len(sums),'package hashes; archive comment',comment)
