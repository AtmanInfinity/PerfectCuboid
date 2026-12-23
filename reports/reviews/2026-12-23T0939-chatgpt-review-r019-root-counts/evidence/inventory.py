import csv,hashlib,io,json
from pathlib import Path
q=json.loads(Path('inputs/review-request.json').read_text())
rows=[]
for f in q['files']:
    b=(Path('snapshot')/f['path']).read_bytes()
    t=b.decode('utf8')
    assert hashlib.sha256(b).hexdigest()==f['sha256']
    r={'path':f['path'],'sha256':f['sha256'],'lines':len(t.splitlines()),'characters':len(t)}
    if f['path'].endswith('.csv'): r['csv_rows']=len(list(csv.DictReader(io.StringIO(t))))
    rows.append(r)
print(json.dumps(rows,indent=2))
