import json
from app.engine import CASES, evaluate_suite
for variant in ("baseline","guarded"):
    r=evaluate_suite(CASES,variant)
    print(json.dumps({k:v for k,v in r.items() if k!="results"},indent=2))
