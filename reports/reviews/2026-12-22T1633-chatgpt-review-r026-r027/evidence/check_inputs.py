import pathlib,hashlib,json,zipfile,csv,io
h=pathlib.Path(__file__).resolve().parent;root=h.parent
inp=next((root/'inputs').iterdir());req=json.loads((inp/'review-request.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
checks=[]
for r in req['files']:
 p=root/'repo'/r['path'];b=p.read_bytes();txt=b.decode('utf-8');n=len(txt.splitlines())
 if p.suffix=='.csv': list(csv.reader(io.StringIO(txt)))
 if p.suffix=='.py':compile(txt,str(p),'exec')
 checks.append(dict(path=r['path'],sha256=sha(b),matches=sha(b)==r['sha256'],lines=n))
z=inp/'repository-ebe76c3.zip'
with zipfile.ZipFile(z) as f:comment=f.comment.decode();members=len(f.namelist())
outer=root/'inputs/01-review-package-2026-12-22T2055Z.zip'
if not outer.exists(): outer=root.parent/'upload/01-review-package-2026-12-22T2055Z.zip'
with zipfile.ZipFile(outer) as f:outer_comment=f.comment.decode()
sumfiles=[]
for l in (inp/'SHA256SUMS.txt').read_text().splitlines():
 digest,name=l.split(maxsplit=1);name=name.lstrip('*');p=inp/name
 sumfiles.append(dict(name=name,matches=p.exists() and sha(p.read_bytes())==digest))
out=dict(files=checks,archive_sha256=sha(z.read_bytes()),archive_comment=comment,archive_members=members,outer_comment=outer_comment,package_sums=sumfiles)
(h/'input-audit.json').write_text(json.dumps(out,indent=2)+'\n')
assert all(c['matches'] for c in checks+sumfiles)
print('PASS',len(checks),len(sumfiles),comment,members)
