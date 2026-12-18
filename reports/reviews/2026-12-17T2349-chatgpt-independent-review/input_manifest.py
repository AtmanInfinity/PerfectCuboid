#!/usr/bin/env python3
"""Hash all supplied files, including archive members, and check requested digests."""
import os,hashlib,json,zipfile
from pathlib import Path
R=Path(os.environ['REPO']); O=Path(os.environ['OUTPUT']); I=Path(os.environ['INPUT'])
def sha(b):return hashlib.sha256(b).hexdigest()
req=json.loads((I/'review-request.json').read_text())
with zipfile.ZipFile(I/'repository-snapshot.zip') as z:
 members={n:sha(z.read(n)) for n in z.namelist() if not n.endswith('/')}
 comment=z.comment.decode('ascii','replace')
checks=[dict(path=x['path'],expected=x['sha256'],actual=members.get(x['path']),
             match=members.get(x['path'])==x['sha256']) for x in req['files']]
assert all(x['match'] for x in checks)
res=dict(archive_comment=comment,requested_commit=req['commit'],comment_matches=comment==req['commit'],
         outer_package_sha256=sha((I.parent.parent/'upload/review-package-2026-12-18.zip').read_bytes()) if (I.parent.parent/'upload/review-package-2026-12-18.zip').exists() else None,
         input_sha256={p.name:sha(p.read_bytes()) for p in I.iterdir() if p.is_file()},
         requested=checks,snapshot_members=members)
(O/'input-sha256.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
print(len(checks),'requested hashes match;',len(members),'snapshot file hashes computed; archive comment',comment)
