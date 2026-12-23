"""Read every requested file in full, verify its digest and parse its format."""
import ast,csv,hashlib,io,json,pathlib,sys
root=pathlib.Path(sys.argv[1]);req=json.loads(pathlib.Path(sys.argv[2]).read_text())
rows=[]
for item in req['files']:
 p=root/item['path'];data=p.read_bytes();text=data.decode('utf-8')
 digest=hashlib.sha256(data).hexdigest()
 if digest!=item['sha256']:raise ValueError(str(p))
 row={'path':item['path'],'sha256':digest,'bytes':len(data),'lines':len(text.splitlines())}
 if p.suffix=='.py':
  tree=ast.parse(text);row['top_level_definitions']=[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef))]
 elif p.suffix=='.csv':
  row['records']=sum(1 for _ in csv.DictReader(io.StringIO(text)))
 elif p.suffix=='.md':
  row['headings']=[l for l in text.splitlines() if l.startswith('#')]
 rows.append(row)
print(json.dumps({'files_read':len(rows),'files':rows},indent=2))
