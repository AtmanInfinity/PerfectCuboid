"""Generate the response and bibliography from the reviewed source list."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
date='2026-12-22'
def source(id,title,authors,year,used_for,url=None,version=None,venue=None,doi=None):
    s=dict(id=id,title=title,authors=authors,year=year,used_for=used_for)
    if url:s.update(url=url,urldate=date)
    if version:s['version']=version
    if venue:s['venue']=venue
    if doi:s['doi']=doi
    return s
S=[
source('atmaninfinity2026','PerfectCuboid','AtmanInfinity and project contributors',2026,'R-021, cycles 15–16, covering and face exclusion notes, source code and data','https://github.com/AtmanInfinity/PerfectCuboid/tree/e4de306f984a5ae08fe68d4c783acc481ca4112d','e4de306f984a5ae08fe68d4c783acc481ca4112d','Supplied git archive; public Git object not authenticated'),
source('cremona1997','Algorithms for Modular Elliptic Curves','John E. Cremona',1997,'§2.11, Proposition 2.11.1 and equation 2.11.2','https://johncremona.github.io/book/fulltext/chapter2.pdf',venue='2nd edition, Cambridge University Press'),
source('breuil2001','On the modularity of elliptic curves over Q: wild 3-adic exercises','Christophe Breuil; Brian Conrad; Fred Diamond; Richard Taylor',2001,'Theorem A, modularity over Q','https://math.stanford.edu/~conrad/papers/tswfinal.pdf',venue='Journal of the American Mathematical Society 14, 843–939',doi='10.1090/S0894-0347-01-00370-8'),
source('darmon2004','Rational Points on Modular Elliptic Curves','Henri Darmon',2004,'§§3.7–3.9, Theorem 3.22. Secondary account of Gross–Zagier and Kolyvagin.','https://math.mcgill.ca/darmon/pub/Articles/Research/36.NSF-CBMS/chapter.pdf',venue='CBMS Regional Conference Series in Mathematics 101, American Mathematical Society'),
source('sutherland2015','18.783 Elliptic Curves, Lecture 8','Andrew V. Sutherland',2015,'§8.1, Theorem 8.1. Lecture account of Hasse’s bound.','https://math.mit.edu/classes/18.783/2015/LectureNotes8.pdf'),
source('parigroup2026','PARI/GP and libPARI','The PARI Group',2026,'ellap, ellan, ellrank, ellisomat, ellglobalred, ellrootno, elltors, ellL1, E.omega; local executable and official manual','https://pari.math.u-bordeaux.fr/dochtml/html-stable/Elliptic_curves.html','2.19.1'),
source('parigroup2025','PARI bundled with cypari2 wheel','The PARI Group',2025,'Version reported by cypari2 during repository tests and bound comparisons','https://pari.math.u-bordeaux.fr/archives/pari-announce-25/msg00001.html','2.17.2'),
source('defeo2025','CyPari 2','Luca De Feo; Vincent Delecroix; Jeroen Demeyer; Vincent Klein',2025,'Installed wheel metadata, PARI interface and repository tests','https://pypi.org/project/cypari2/2.2.4/','2.2.4'),
source('python2026','Python','Python Software Foundation',2026,'Python 3.12 runtime and standard library','https://docs.python.org/3.12/','3.12.16'),
source('krekel2026','pytest','Holger Krekel and pytest contributors',2026,'Repository test runner','https://pypi.org/project/pytest/9.2.0/','9.2.0'),
source('sympy2025','SymPy','SymPy development team',2025,'Installed and version checked','https://pypi.org/project/sympy/1.14.0/','1.14.0'),
source('berman2026','jsonschema','Julian Berman and contributors',2026,'Response schema validation','https://pypi.org/project/jsonschema/4.26.0/','4.26.0'),
source('leanfro2026','Lean 4','Lean FRO and contributors',2026,'Toolchain installation and version check only','https://github.com/leanprover/lean4/releases/tag/v4.37.0','4.37.0, commit 8ace68f13a4e75a6379035dc8cb6366221ca8c1d'),
source('gccdevelopers2024','GNU Compiler Collection','GCC developers',2024,'Compile project and independent C kernels','https://gcc.gnu.org/gcc-14/','14.2.0 (Debian 14.2.0-19)'),
source('gmplib2023','GNU Multiple Precision Arithmetic Library','GMP contributors',2023,'Linked arithmetic library reported by GP','https://gmplib.org/list-archives/gmp-announce/2023-July/000050.html','6.3.0'),
]
response=dict(reviewer='ChatGPT (OpenAI)',model='6 Luna',model_version='6 Luna as displayed; separate build not shown',
 reasoning_setting='Extra High',interface='ChatGPT Work Mode agent',
 tools=['Web search and reading','Shell and file reading','Python 3.12.16','GCC 14.2.0',
 'PARI/GP and libPARI 2.19.1','cypari2 2.2.4 with PARI 2.17.2','pytest 9.2.0','SymPy 1.14.0','jsonschema 4.26.0','Lean 4.37.0 version check'],
 date=date,started='2026-12-22T00:55:51-05:00',commit='e4de306f984a5ae08fe68d4c783acc481ca4112d',
 custom_instructions_or_memory='Custom instructions, project instructions and conversation memory were active.',
 read_all_files=True,report='report.md',
 verdicts=[dict(id='R-021',verdict='confirmed',
 method='Recomputed all 896 invariant records with standalone GP, audited the selection and counts, independently summed both ledger L-series with explicit bounds, and replayed the covering sieve for (109,84).',
 evidence=['report.md','evidence/counts.json','evidence/invariants.jsonl','evidence/proven-metadata.json',
 'evidence/comparison.json','evidence/cert-bounds.json','evidence/covering-replay.json','evidence/pari-lvalues/'],
 prior_work=['atmaninfinity2026','cremona1997','breuil2001','darmon2004'],
 notes='Computational counts and sample nonvanishing reproduce. Fiber exclusions use the prior covering/face lemmas and sieve soundness. The generic certificate implementation has proof gaps in its floating transcendental enclosures and underflow assumptions. The report details these limitations. Direct ellL1 attempts are separately recorded.')],
 sources=S)
(root/'review-response.json').write_text(json.dumps(response,indent=2,ensure_ascii=False)+'\n')
def esc(s):return s.replace('\\','\\textbackslash{}').replace('{','\\{').replace('}','\\}').replace('&','\\&').replace('%','\\%')
entries=[]
for s in S:
    kind='book' if s['id'] in ('cremona1997','darmon2004') else 'article' if s['id']=='breuil2001' else 'misc'
    fields={'author':' and '.join(s['authors'].split('; ')),'title':s['title'],'year':str(s['year'])}
    for k in ('url','urldate','version','doi'):
        if k in s:fields[k]=s[k]
    if s['id']=='cremona1997':
        fields.update(edition='2',publisher='Cambridge University Press')
    elif s['id']=='darmon2004':
        fields.update(publisher='American Mathematical Society',series='CBMS Regional Conference Series in Mathematics',volume='101')
    elif s['id']=='breuil2001':
        fields.update(journal='Journal of the American Mathematical Society',volume='14',number='4',pages='843--939')
    elif 'venue' in s:fields['note']=s['venue']
    entries.append('@'+kind+'{'+s['id']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in fields.items())+'\n}')
(root/'references.bib').write_text('\n\n'.join(entries)+'\n')
