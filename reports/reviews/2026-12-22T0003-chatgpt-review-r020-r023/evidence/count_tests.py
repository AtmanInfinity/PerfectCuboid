"""Run selected pure repository count tests and known-answer counts without pytest."""
import ast,csv,json,sys
from pathlib import Path
import audit as a
root=a.ROOT;sys.path.insert(0,str(root/"tests"))
import test_r020_counts as t20
import test_r023_counts as t23
out={}
for module in (t20,t23):
    for name in dir(module):
        if name.startswith("test_"):
            getattr(module,name)();out[name]="PASS"
tree=ast.parse((root/"tests/test_known_answers.py").read_text())
names={"test_fiber_count_m_le_100","test_peschmann_359_by_descent","test_peschmann_468_by_l_values"}
from fiber_curves import fibers
CENSUS=json.loads((root/"data/census/fiber_census_m2_100.json").read_text())
env=dict(csv=csv,ROOT=root,CENSUS=CENSUS,fibers=fibers)
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),"known_answers","exec"),env)
for name in sorted(names):env[name]();out[name]="PASS"
Path(sys.argv[2],"count-tests.json").write_text(json.dumps(out,indent=2)+"\n")
print(out)
