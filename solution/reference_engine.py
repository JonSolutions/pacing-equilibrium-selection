#!/usr/bin/env python3
from __future__ import annotations
import json, math, sys, multiprocessing as mp, warnings
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix

TOL = 1e-9

class SPPEMILP:
    def __init__(self, values, budgets):
        self.V = np.asarray(values, dtype=float)
        self.B = np.asarray(budgets, dtype=float)
        self.n, self.m = self.V.shape
        n, m = self.n, self.m
        off = 0
        self.sl = {}
        def block(name, size):
            nonlocal off
            self.sl[name] = slice(off, off + size)
            off += size
        block('alpha', n)
        block('spend', n*m)
        block('price', m)
        block('high', m)
        block('budget_tight', n)
        block('top', n*m)
        block('exclude_top', n*m)
        block('second', n*m)
        self.N = off
        integ = np.zeros(off, dtype=int)
        for name in ('budget_tight','top','exclude_top','second'):
            integ[self.sl[name]] = 1
        self.integrality = integ
        lb = np.zeros(off, dtype=float)
        ub = np.full(off, np.inf, dtype=float)
        ub[self.sl['alpha']] = 1.0
        vbar = np.max(self.V, axis=0)
        ub[self.sl['price']] = vbar
        ub[self.sl['high']] = vbar
        for name in ('budget_tight','top','exclude_top','second'):
            ub[self.sl[name]] = 1.0
        for i in range(n):
            for j in range(m):
                ub[self.idx('spend', i, j)] = self.B[i]
        self.bounds = Bounds(lb, ub)
        rows, lo, hi = [], [], []
        def add(row, lower=-np.inf, upper=np.inf):
            rows.append(row); lo.append(lower); hi.append(upper)
        def zrow(): return np.zeros(off, dtype=float)
        for i in range(n):
            r = zrow()
            for j in range(m): r[self.idx('spend', i, j)] = 1.0
            add(r, upper=self.B[i])
            r = zrow()
            for j in range(m): r[self.idx('spend', i, j)] = 1.0
            r[self.idx1('budget_tight', i)] = -self.B[i]
            add(r, lower=0.0)
            r = zrow(); r[self.idx1('alpha', i)] = 1.0; r[self.idx1('budget_tight', i)] = 1.0
            add(r, lower=1.0)
        for j in range(m):
            M = float(vbar[j])
            r = zrow()
            for i in range(n): r[self.idx('spend', i, j)] = 1.0
            r[self.idx1('price', j)] = -1.0
            add(r, 0.0, 0.0)
            for i in range(n):
                vij = float(self.V[i,j])
                r = zrow(); r[self.idx('spend',i,j)] = 1.0; r[self.idx('top',i,j)] = -self.B[i]
                add(r, upper=0.0)
                r = zrow(); r[self.idx1('high',j)] = 1.0; r[self.idx1('alpha',i)] = -vij
                add(r, lower=0.0)
                r = zrow(); r[self.idx1('high',j)] = 1.0; r[self.idx1('alpha',i)] = -vij; r[self.idx('top',i,j)] = M
                add(r, upper=M)
                r = zrow(); r[self.idx('exclude_top',i,j)] = 1.0; r[self.idx('top',i,j)] = -1.0
                add(r, upper=0.0)
                r = zrow(); r[self.idx1('price',j)] = 1.0; r[self.idx1('alpha',i)] = -vij; r[self.idx('exclude_top',i,j)] = vij
                add(r, lower=0.0)
                r = zrow(); r[self.idx1('price',j)] = 1.0; r[self.idx1('alpha',i)] = -vij; r[self.idx('second',i,j)] = M
                add(r, upper=M)
                r = zrow(); r[self.idx('exclude_top',i,j)] = 1.0; r[self.idx('second',i,j)] = 1.0
                add(r, upper=1.0)
            r = zrow()
            for i in range(n): r[self.idx('exclude_top',i,j)] = 1.0
            add(r, 1.0, 1.0)
            r = zrow()
            for i in range(n): r[self.idx('second',i,j)] = 1.0
            add(r, 1.0, 1.0)
        A = csr_matrix(np.vstack(rows))
        self.constraints = LinearConstraint(A, np.asarray(lo), np.asarray(hi))

    def idx1(self, name, i): return self.sl[name].start + i
    def idx(self, name, i, j): return self.sl[name].start + i*self.m + j

    def solve(self, wr, ww):
        c = np.zeros(self.N, dtype=float)
        c[self.sl['price']] = -float(wr)
        c[self.sl['high']] = -float(ww)
        res = milp(c, integrality=self.integrality, bounds=self.bounds,
                   constraints=self.constraints,
                   options={'time_limit': 40.0, 'mip_rel_gap': 1e-8, 'presolve': True, 'threads': 1, 'random_seed': 0})
        if not res.success or res.x is None:
            raise RuntimeError(f'MILP failed: {res.message}')
        x = res.x
        n,m = self.n,self.m
        alpha = np.clip(x[self.sl['alpha']], 0.0, 1.0)
        spend = np.maximum(0.0, x[self.sl['spend']].reshape(n,m))
        price = np.maximum(0.0, x[self.sl['price']])
        high = np.maximum(0.0, x[self.sl['high']])
        alloc = np.zeros((n,m), dtype=float)
        for j in range(m):
            if price[j] <= 1e-10:
                top = np.flatnonzero(alpha*self.V[:,j] >= high[j]-1e-7)
                alloc[top[0],j] = 1.0
            else:
                alloc[:,j] = spend[:,j] / price[j]
                alloc[np.abs(alloc[:,j]) < 1e-11,j] = 0.0
                s = alloc[:,j].sum()
                if s <= 0: raise RuntimeError('empty allocation')
                alloc[:,j] /= s
        revenue = float(price.sum())
        paced = float(high.sum())
        return {
            'weight': [int(wr), int(ww)],
            'objective_value': float(wr*revenue + ww*paced),
            'revenue': revenue,
            'paced_welfare': paced,
            'alpha': [float(v) for v in alpha],
            'prices': [float(v) for v in price],
            'allocation': [[float(alloc[i,j]) for j in range(m)] for i in range(n)],
        }

def _solve_one(args):
    values, budgets, wr, ww = args
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        return SPPEMILP(values, budgets).solve(wr, ww)

def solve(data):
    values = data['values']
    weights = [tuple(map(int,w)) for w in data['objective_weights']]
    jobs = []
    for sc in data['scenarios']:
        for wr, ww in weights:
            jobs.append((values, sc['budgets'], wr, ww))
    # A fresh worker per objective avoids carrying solver state across degenerate
    # equilibrium-selection MILPs. Two workers match the declared CPU budget.
    ctx = mp.get_context('fork')
    with ctx.Pool(processes=2, maxtasksperchild=1) as pool:
        solved = pool.map(_solve_one, jobs)
    results = []
    k = 0
    for sc in data['scenarios']:
        out = solved[k:k+len(weights)]
        k += len(weights)
        results.append({'scenario_id': sc['id'], 'objectives': out})
    return {'results': results}

def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: engine.py INPUT.json OUTPUT.json')
    with open(sys.argv[1], 'r', encoding='utf-8') as f: data = json.load(f)
    out = solve(data)
    with open(sys.argv[2], 'w', encoding='utf-8') as f:
        json.dump(out, f, sort_keys=True, separators=(',',':'), allow_nan=False)
        f.write('\n')

if __name__ == '__main__': main()
