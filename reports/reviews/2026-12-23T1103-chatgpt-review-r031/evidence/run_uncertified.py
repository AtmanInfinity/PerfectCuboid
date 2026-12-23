from run_sums import run,jobs
from pathlib import Path
import concurrent.futures,json
root=Path(__file__).parent
u=sorted((j for j in jobs if not j['certified']),key=lambda j:j['B'])
chosen=[u[0],u[len(u)//2],u[-1]]
with open(root/'uncertified-sums.jsonl','w',buffering=1) as f,concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 for future in concurrent.futures.as_completed([pool.submit(run,j) for j in chosen]):
  try:r=future.result()
  except Exception as e:r={'error':repr(e)}
  print(json.dumps(r),file=f,flush=True)
  print(json.dumps(r),flush=True)
