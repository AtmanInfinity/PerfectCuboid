"""Read-only baseline inventory for the supplied archive.
Usage: python baseline_audit.py repo-root archive output.json
"""
import hashlib,json,sys,zipfile,subprocess
from pathlib import Path
root,archive,out=map(Path,sys.argv[1:])
ledger=json.loads((root/'results/ledger.json').read_text())
data=json.loads((root/'data/datapackage.json').read_text())
cycles=sorted((root/'reports/cycles').glob('cycle-*.md'),key=lambda p:int(p.stem.split('-')[-1]))
git=subprocess.run(['git','-C',str(root),'rev-parse','HEAD'],capture_output=True,text=True)
status=subprocess.run(['git','-C',str(root),'status','--short'],capture_output=True,text=True)
with zipfile.ZipFile(archive) as z:comment=z.comment.decode()
r=dict(archive_sha256=hashlib.file_digest(archive.open('rb'),'sha256').hexdigest(),
       archive_comment=comment,git_head_exit=git.returncode,git_head=git.stdout.strip(),
       git_status_exit=status.returncode,git_status_error=status.stderr.strip(),
       latest_cycle=cycles[-1].name,ledger_ids=[x['id'] for x in ledger['results']],
       r021_status=next(x['status'] for x in ledger['results'] if x['id']=='R-021'),
       datapackage_resources=len(data.get('resources',[])),
       agents_files=[str(x.relative_to(root)) for x in root.rglob('AGENTS.md')],
       governance_inventory_scripts=[str(x.relative_to(root)) for x in root.rglob('governance_inventory.py')])
out.write_text(json.dumps(r,indent=2)+'\n')
print('Recorded archive baseline',comment)
