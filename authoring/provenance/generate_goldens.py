#!/usr/bin/env python3
from pathlib import Path
import json, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from independent_oracle import solve_values

ROOT=Path(__file__).resolve().parents[2]
for i in range(5):
    case=json.loads((ROOT/'tests'/'cases'/f'case_{i}.json').read_text())
    out=solve_values(case)
    (ROOT/'tests'/'goldens'/f'case_{i}.json').write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
