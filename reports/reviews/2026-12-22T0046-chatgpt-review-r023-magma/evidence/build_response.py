import json,datetime,zoneinfo
from pathlib import Path
out=Path(__file__).resolve().parent.parent
today='2026-12-22'
sources=[]
def src(id,authors,title,year,used_for,**kw):
    sources.append(dict(id=id,authors=authors,title=title,year=year,used_for=used_for,**kw))
def web(url):return dict(url=url,urldate=today)
commit='3e73b9ced0092949f380a5e98bfc676c0cc6cbaa'
src('perfectcuboid2026','AtmanInfinity','Does a Perfect Cuboid Exist? Results, data and machine-checked proofs',2026,
    'Supplied git archive, R-023 and R-012 ledger entries, face-exclusion.md, census scripts and data. The archive comment matches the requested commit.',
    **web('https://github.com/AtmanInfinity/PerfectCuboid/tree/'+commit),version=commit)
src('degrey2024','Aubrey de Grey, Philip Gibbs, Louie Helm','Novel required properties of, and efficient algorithms to seek, perfect cuboids',2024,
    'Sections 7.1.2 and 7.1.3, elliptic reductions and face ratios.',arxiv='2401.06784',venue='Geombinatorics 33(3)')
src('peschmann2026b','René Peschmann','A torsion-intersection proof of perfect-cuboid nonexistence on 1,072 explicit master-tuple fibers',2026,
    'Abstract only, related torsion-intersection approach for max(m,n) <= 100; no verification of the full proof.',arxiv='2604.28072',**web('https://arxiv.org/abs/2604.28072'))
src('mazur1977','Barry Mazur','Modular curves and the Eisenstein ideal',1977,
    'Theorem 8, classification of rational elliptic-curve torsion.',venue='Publications mathématiques de l’IHÉS 47, 33–186',
    **web('https://www.numdam.org/item/PMIHES_1977__47__33_0.pdf'))
src('bosma1997','Wieb Bosma, John Cannon, Catherine Playoust','The Magma algebra system I: the user language',1997,
    'Section 1, Magma system background.',doi='10.1006/jsco.1996.0125',venue='Journal of Symbolic Computation 24, 235–265',
    **web('https://www.math.ru.nl/~bosma/pubs/JSC1997Magma.pdf'))
src('fisher2015','Tom Fisher','Higher descents on an elliptic curve with a rational 2-torsion point',2015,
    'Section 1, descent bounds and higher descent background; the Magma manual identifies Fisher for the implementation.',arxiv='1509.03234')
src('magma2026','Computational Algebra Group, University of Sydney','Magma Handbook: Mordell-Weil Groups and Descent Methods',2026,
    'TwoPowerIsogenyDescentRankBound documentation, mirrored manual 2.26.5; calculator outputs identify V2.30-1.',
    **web('https://www.math.uzh.ch/sepp/magma-2.26.5-dm/html/text1513.htm'),version='Calculator V2.30-1; reference manual 2.26.5')
src('pari2026','The PARI Group','PARI/GP elliptic curve functions',2026,
    'ellrank, elltors and ellminimalmodel documentation and local GP computations.',**web('https://pari.math.u-bordeaux.fr/dochtml/html-stable/Elliptic_curves.html'),version='2.19.1')
src('lean2026','Lean FRO and contributors','Lean 4',2026,
    'Local lean --version and smoke test only.',**web('https://github.com/leanprover/lean4'),version='4.37.0, 8ace68f13a4e75a6379035dc8cb6366221ca8c1d')
for id,author,title,version,used in [
 ('python2026','Python Software Foundation','Python','3.12.16','Review scripts and CSV/JSON processing.'),
 ('sympy2026','SymPy Development Team','SymPy','1.14.0','Symbolic polynomial identity check.'),
 ('pytest2026','pytest contributors','pytest','9.2.0','Project unit tests.'),
 ('cypari2026','cypari2 contributors','cypari2','2.2.4; linked PARI 2.17.2','Project unit test environment only.'),
 ('jsonschema2026','python-jsonschema contributors','python-jsonschema','4.26.0','Response schema validation.')]:
 src(id,author,title,2026,used,venue='Local software distribution',version=version)
resp=dict(reviewer='ChatGPT (OpenAI)',model='6 Luna',model_version='6 Luna as displayed; separate build not shown',
 reasoning_setting='Extra High',interface='ChatGPT Work Mode, agent',
 tools=['Web search and page reading','Local shell and file reading','Browser control of Magma online calculator',
        'PARI/GP 2.19.1','Lean 4.37.0','Python, SymPy, pytest, cypari2 and jsonschema'],
 custom_instructions_or_memory='Custom instructions and supplied project context and memory were active.',
 started='2026-12-22T00:17:07-05:00',date=today,commit=commit,read_all_files=False,
 verdicts=[dict(id='R-023',verdict='unclear',
 method='Recomputed all 28,720 pair and E2b curves with standalone PARI/GP 2.19.1, checked all stored counts and exclusions, verified curve isomorphisms on 40 samples and ran Magma descent on each. Original run history is not available.',
 evidence=['report.md','evidence/pari-census-summary.json','evidence/pari-table-differences.json','evidence/sample-summary.json','evidence/magma-results.json','evidence/magma-initial.json','evidence/magma-descent-retries.json','evidence/magma-rank-retries.json','evidence/torsion-identity.txt','evidence/input-check.json','evidence/pytest.txt'],
 prior_work=['perfectcuboid2026','degrey2024','peschmann2026b'],
 notes='All numerical exclusions, counts and requested Magma sample verdicts agree. The historical assertion that no timeout occurred in the original run cannot be independently established from the supplied final CSVs. No original event log was present.')],
 sources=sources,report='report.md')
(out/'review-response.json').write_text(json.dumps(resp,indent=2,ensure_ascii=False)+'\n')
# One bibliography, keyed exactly as in the response.
lines=['% Sources for the R-023 review. Software years are access years.']
for s in sources:
    typ='article' if s.get('doi') or s.get('arxiv') or s['id']=='mazur1977' else 'misc'
    fields={'author':s['authors'].replace(', ',' and '),'title':s['title'],'year':str(s['year'])}
    for k,v in [('journal',s.get('venue')),('doi',s.get('doi')),('eprint',s.get('arxiv')),('url',s.get('url')),('urldate',s.get('urldate')),('version',s.get('version')),('note',s['used_for'])]:
        if v:fields[k]=v
    if s.get('arxiv'):fields['archivePrefix']='arXiv'
    lines.append('@'+typ+'{'+s['id']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in fields.items())+'\n}')
(out/'references.bib').write_text('\n\n'.join(lines)+'\n')
