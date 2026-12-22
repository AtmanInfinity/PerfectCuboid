import csv,pathlib,json
from concurrent.futures import ProcessPoolExecutor
from coupled_export import run
h=pathlib.Path(__file__).resolve().parent
rows=list(csv.DictReader(open(h.parent/'repo/data/census/covering_m151_250.csv')))
def work(r):return run(int(r['m']),int(r['n']),True)
with (h/'coupled-gp-input.gp').open('w') as f,ProcessPoolExecutor(max_workers=3) as ex:
 for x in ex.map(work,rows,chunksize=2):f.write('iferr(checkrow('+json.dumps(x,separators=(',',':'))+'),e,print("ERROR|",e));\n')
