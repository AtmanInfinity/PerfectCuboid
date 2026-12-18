#!/usr/bin/env python3
import csv,json,sys
from pathlib import Path
from two_isogeny_screen import screen
root=Path(__file__).resolve().parent
for f in ('screen_full_m101_150.csv','screen_m151_200.csv','screen_m201_250.csv'):
 rows=list(csv.DictReader((root/f).open()))
 cert=[screen(int(r['m']),int(r['n']),True) for r in rows if r['exclude_fiber_candidate']=='True']
 out=root/(f.replace('.csv','_certificates.json'))
 out.write_text(json.dumps(cert,separators=(',',':'))+'\n')
 print(out.name,len(cert))
