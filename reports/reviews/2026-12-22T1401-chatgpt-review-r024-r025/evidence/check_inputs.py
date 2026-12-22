import json,pathlib,hashlib,zipfile
root=pathlib.Path(__file__).resolve().parents[1];p=root/'inputs'
sha=lambda b:hashlib.sha256(b).hexdigest()
for l in (p/'SHA256SUMS.txt').read_text().splitlines():
 h,n=l.split(None,1);assert sha((p/n.strip()).read_bytes())==h,n
r=json.loads((p/'review-request.json').read_text())
with zipfile.ZipFile(p/'repository-1e66470.zip') as z:
 records=[]
 for f in r['files']:
  b=z.read(f['path']);t=b.decode('utf-8');h=sha(b)
  records.append(dict(path=f['path'],sha256=h,expected=f['sha256'],match=h==f['sha256'],bytes=len(b),lines=len(t.splitlines())))
 assert all(x['match'] for x in records)
 out=dict(zip_comment=z.comment.decode(),archive_sha256=sha((p/'repository-1e66470.zip').read_bytes()),files=records)
(root/'evidence/input-inventory.json').write_text(json.dumps(out,indent=2)+'\n')
print(len(records),'files opened, decoded and SHA-256 matched; package checksums match')
