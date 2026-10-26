from __future__ import annotations
import json, math, os, pathlib, signal, subprocess, tempfile
import pytest

ROOT=pathlib.Path('/tests')
ENGINE=pathlib.Path('/app/pacing/engine.py')
UID=10001; GID=10001
FEAS=2e-6; SCALAR=3e-6; OPT=1e-4


def _kill_uid(uid=UID):
    for p in pathlib.Path('/proc').iterdir():
        if not p.name.isdigit(): continue
        try:
            if p.stat().st_uid==uid: os.kill(int(p.name),signal.SIGKILL)
        except (FileNotFoundError,ProcessLookupError,PermissionError): pass


def run_candidate(case,timeout=90.0):
    assert ENGINE.exists(), 'missing collected artifact /app/pacing/engine.py'
    try:
        os.chown(ENGINE,0,0); os.chmod(ENGINE,0o555)
    except PermissionError: pass
    work=pathlib.Path(tempfile.mkdtemp(prefix='pacing-',dir='/tmp'))
    os.chown(work,UID,GID); os.chmod(work,0o700)
    inp=work/'input.json'; out=work/'output.json'
    inp.write_text(json.dumps(case,sort_keys=True),encoding='utf-8')
    os.chown(inp,0,0); os.chmod(inp,0o444)
    cmd=['setpriv','--no-new-privs',f'--reuid={UID}',f'--regid={GID}','--clear-groups',
         'python3',str(ENGINE),str(inp),str(out)]
    env={'PATH':'/usr/local/bin:/usr/bin:/bin','HOME':'/nonexistent','PYTHONNOUSERSITE':'1','PYTHONPATH':''}
    p=subprocess.Popen(cmd,cwd=str(work),env=env,stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    try:
        stdout,stderr=p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try: os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError: pass
        p.communicate(); _kill_uid(); raise AssertionError('candidate timed out')
    finally:
        try: os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError: pass
        _kill_uid()
    assert p.returncode==0, f'candidate exited {p.returncode}: {stderr[-2000:]}'
    assert out.exists(), 'candidate did not create output'
    try: result=json.loads(out.read_text(encoding='utf-8'))
    except Exception as exc: raise AssertionError(f'invalid JSON output: {exc}')
    return result


def finite_num(x): return type(x) in (int,float) and math.isfinite(float(x))

def close(a,b,tol): return abs(float(a)-float(b)) <= tol


def validate_witness(case,scenario,weight,row):
    buyers=case['buyers']; goods=case['goods']; V=case['values']; B=scenario['budgets']
    n=len(buyers); m=len(goods)
    assert isinstance(row,dict)
    assert set(row)=={'weight','objective_value','revenue','paced_welfare','alpha','prices','allocation'}
    assert row['weight']==weight
    assert finite_num(row['objective_value']) and finite_num(row['revenue']) and finite_num(row['paced_welfare'])
    a=row['alpha']; p=row['prices']; x=row['allocation']
    assert isinstance(a,list) and len(a)==n and all(finite_num(z) for z in a)
    assert isinstance(p,list) and len(p)==m and all(finite_num(z) for z in p)
    assert isinstance(x,list) and len(x)==n
    assert all(isinstance(r,list) and len(r)==m and all(finite_num(z) for z in r) for r in x)
    for z in a: assert -FEAS <= z <= 1+FEAS
    rev=0.0; pw=0.0; spend=[0.0]*n
    for j in range(m):
        bids=[float(a[i])*float(V[i][j]) for i in range(n)]
        high=max(bids); order=sorted(bids,reverse=True)
        top_count=sum(1 for b in bids if abs(b-high)<=FEAS)
        expected_price=high if top_count>=2 else order[1]
        assert close(p[j],expected_price,FEAS), f'price mismatch good {j}'
        col=sum(float(x[i][j]) for i in range(n))
        assert abs(col-1.0)<=FEAS, f'allocation does not clear good {j}'
        for i in range(n):
            q=float(x[i][j]); assert q>=-FEAS
            if q>FEAS:
                assert abs(bids[i]-high)<=FEAS, f'non-high bidder allocated good {j}'
            spend[i]+=max(0.0,q)*float(p[j])
        rev+=float(p[j]); pw+=high
    for i in range(n):
        assert spend[i] <= float(B[i])+3*FEAS, f'budget exceeded buyer {i}'
        if spend[i] < float(B[i])-3*FEAS:
            assert float(a[i]) >= 1-3*FEAS, f'unnecessary pacing buyer {i}'
    assert close(row['revenue'],rev,SCALAR)
    assert close(row['paced_welfare'],pw,SCALAR)
    wr,ww=map(int,weight); obj=wr*rev+ww*pw
    assert close(row['objective_value'],obj,SCALAR)
    return obj


def validate_case(case,golden,got):
    assert isinstance(got,dict) and set(got)=={'results'}
    assert isinstance(got['results'],list) and len(got['results'])==len(case['scenarios'])
    assert len(golden['results'])==len(case['scenarios'])
    for si,(scenario,grow,outrow) in enumerate(zip(case['scenarios'],golden['results'],got['results'])):
        assert isinstance(outrow,dict) and set(outrow)=={'scenario_id','objectives'}
        assert outrow['scenario_id']==scenario['id']==grow['scenario_id']
        assert isinstance(outrow['objectives'],list) and len(outrow['objectives'])==len(case['objective_weights'])
        for wi,(weight,row,opt) in enumerate(zip(case['objective_weights'],outrow['objectives'],grow['optimal_values'])):
            obj=validate_witness(case,scenario,weight,row)
            assert abs(obj-float(opt))<=OPT, f'nonoptimal objective scenario={si} weight={wi}: {obj} vs {opt}'

@pytest.mark.parametrize('i',range(5))
def test_hidden_case(i):
    case=json.loads((ROOT/'cases'/f'case_{i}.json').read_text())
    gold=json.loads((ROOT/'goldens'/f'case_{i}.json').read_text())
    got=run_candidate(case)
    validate_case(case,gold,got)
