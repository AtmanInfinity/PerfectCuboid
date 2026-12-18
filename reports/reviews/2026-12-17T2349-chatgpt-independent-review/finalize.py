#!/usr/bin/env python3
"""Validate review evidence and generate the schema-conforming response."""
import json, os, collections
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
O=Path(__file__).resolve().parent
I=Path(os.environ.get('INPUT',O.parent/'input'))
def read(n): return json.loads((O/n).read_text())
def lines(n): return [json.loads(s) for s in (O/n).read_text().splitlines()]
checks=read('checksums.json')
assert len(checks)==27 and all(x['match'] for x in checks)
assert len(lines('independent-e3all.jsonl'))==1150
assert all(x['nonzero'] and x['recorded_certified'] for x in lines('independent-e3all.jsonl'))
assert len(lines('independent-r016.jsonl'))==53
assert all(x['nonzero'] and x['recorded_certified'] for x in lines('independent-r016.jsonl'))
assert len(lines('independent-extra-uw.jsonl'))==23
assert not any(x['nonzero'] for x in lines('independent-extra-uw.jsonl'))
assert len(lines('zero-check.jsonl'))==205
assert all(x['numerical_zero'] and x['N']==x['record_N'] and x['sign']==1 for x in lines('zero-check.jsonl'))
assert all(x['ok'] for x in lines('full-exclusions.jsonl'))
assert all(x['rank0_matches'] for x in lines('e3-census-check.jsonl'))
assert all(x['within_reported_round_bound'] for x in lines('interval-check.jsonl'))
assert all(x['consistent'] for x in read('r012-pari.json'))
assert all(x['consistent'] for x in read('r015-sample.json'))
assert all(x['consistent'] for x in read('r016-sample.json'))
core={(r['m'],r['n'],r['curve']):r for r in lines('independent-core.jsonl')}
for r in read('r013-sample.json'):
 if not r['consistent']:
  assert core[r['m'],r['n'],r['curve']]['nonzero']
def item(i,v,method,evidence,prior,notes):
 return dict(id=i,verdict=v,method=method,evidence=evidence,prior_work=prior,notes=notes)
verdicts=[
item('R-010','confirmed','Fresh PARI rank and torsion checks on the recorded ambiguous selection, independent nonzero sums and numerical L1 checks.',
 ['e3-census-check.jsonl','independent-e3all.jsonl','zero-check.jsonl','algebra-check.json'],
 ['Peschmann, https://arxiv.org/pdf/2604.28072 , Theorem 4.5 and §4.4'],
 'The 56 zeros are numerical observations only. Nonzero certification uses the arithmetic assumptions in REPORT.md.'),
item('R-011','confirmed','Recomputed all 682 recorded nonzero central values and checked all 149 numerical zeros and the E3 census.',
 ['independent-e3all.jsonl','zero-check.jsonl','e3-census-check.jsonl','aggregate.json'],
 ['Peschmann, https://arxiv.org/pdf/2604.28072 , covers the earlier range'],
 'The exact larger-range count was not found in the selective search.'),
item('R-012','confirmed','Ran the supplied certificate verifier, independently recomputed rank and torsion on all 127 fibers with PARI, and enumerated the admissible parameters.',
 ['shipped-verifier.log','r012-pari.json','screen-check.json','screen_check.py'],
 ['Peschmann, https://arxiv.org/pdf/2604.28072 , gives the earlier E3 criterion'],
 'The 7,998 are undecided by this screen. No matching public per-fiber list was located.'),
item('R-013','confirmed','Enumerated the parameter set, recomputed all positive pair and E2b descents and all E3 nonzero sums, and checked a stratified random sample of 50 fibers.',
 ['aggregate.json','full-exclusions.jsonl','r013-sample.json','independent-core.jsonl','independent-e3all.jsonl'],
 ['de Grey, Gibbs and Helm, https://arxiv.org/pdf/2401.06784 , underlying quotients'],
 'The exact aggregate was not located in the sources searched.'),
item('R-014','confirmed','Verified the polynomial identities with SymPy and the supplied symbolic script, then applied the split-cubic descent criterion and Mazur torsion classification.',
 ['algebra_check.py','algebra-check.json','e2b-symbolic.log','REPORT.md'],
 ['Halbeisen and Hungerbühler, https://arxiv.org/pdf/2101.08163','de Grey, Gibbs and Helm, https://arxiv.org/pdf/2401.06784'],
 'Classical ingredients. Lean source was read without running Lean.'),
item('R-015','confirmed','Recomputed PARI isogeny classes and rank bounds for all 95 positive rows and checked all candidate classes in 50 randomly sampled incremental fibers.',
 ['full-exclusions.jsonl','r015-sample.json','algebra-check.json','full_exclusion_check.py'],
 ['Standard invariance of rank under rational isogeny, explained in REPORT.md'],
 'Not all negative rows were independently reconstructed. The exact 92-fiber extension was not located in the selective search.'),
item('R-016','disputed','Reconstructed the eligibility pool, independently summed all 53 candidate curves in 50 sampled additional fibers, and tested the 23 omitted eligible E_UW curves.',
 ['triage-check.json','triage-pool.jsonl','independent-r016.jsonl','independent-extra-uw.jsonl','aggregate.json'],
 ['No matching per-fiber result found in the selective search. See sources.md for related work.'],
 'The 125 positive exclusions and recorded totals agree. An exhaustive reading of the testing claim omits 23 eligible E_UW curves; their supplemental sums did not certify nonvanishing.')]
r=dict(reviewer='ChatGPT (OpenAI), Codex',model='6 Luna',model_version='6',
 reasoning_setting='Extra high',interface='ChatGPT Work Mode, Codex agent',
 tools=['file reading','shell and Python execution','GCC','SymPy','PARI/GP 2.19.1 via cypari2','pytest','jsonschema','web search','GitHub source inspection'],
 date='2026-12-17',started='2026-12-17T23:49:16-05:00',
 commit='e7b671874f1371de0e5a7af0ac01a5e43c5dfc9c',read_all_files=True,
 custom_instructions_or_memory='System and developer instructions, project instructions and a supplied memory/conversation summary were active.',
 verdicts=verdicts,report='REPORT.md')
schema=json.loads((I/'review-response.schema.json').read_text())
Draft202012Validator.check_schema(schema)
Draft202012Validator(schema,format_checker=FormatChecker()).validate(r)
assert [x['id'] for x in verdicts]==[x['id'] for x in json.loads((I/'review-request.json').read_text())['claims']]
(O/'review-response.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
(O/'validation.json').write_text(json.dumps(dict(schema_valid=True,claims=len(verdicts),requested_hashes_match=True,
 e3_nonzero_recomputed=1150,numerical_zeros=205,sampled_r016_curves=53,omitted_uw_tested=23),indent=2)+'\n')
print('Evidence assertions and response schema validation passed.')
