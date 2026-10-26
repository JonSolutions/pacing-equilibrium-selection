#!/usr/bin/env python3
"""Independent objective-value oracle for second-price pacing equilibria.

This authoring oracle deliberately uses a different disjunctive model from the
reference engine.  It does not have the reference's top/excluded-top/second
binary blocks.  For each good it selects one ordered (winner, runner-up) pair,
links price/high bid directly to that pair, and separately permits payments only
to bidders whose paced bid ties the selected high bid.  The only values written
to sealed goldens are optimal scalar objective values.
"""
from __future__ import annotations
import json, sys, multiprocessing as mp, warnings
from pathlib import Path
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csr_matrix

class PairStateOracle:
    def __init__(self, values, budgets):
        self.V=np.asarray(values,dtype=float)
        self.B=np.asarray(budgets,dtype=float)
        self.n,self.m=self.V.shape
        n,m=self.n,self.m
        self.pairs=[(w,s) for w in range(n) for s in range(n) if s!=w]
        npair=len(self.pairs)
        off=0; self.sl={}
        def block(name,size):
            nonlocal off
            self.sl[name]=slice(off,off+size); off+=size
        block('alpha',n)
        block('price',m)
        block('high',m)
        block('pay',n*m)
        block('pair',m*npair)
        block('support',n*m)
        block('tight',n)
        self.N=off; self.npair=npair

        integrality=np.zeros(off,dtype=int)
        for name in ('pair','support','tight'):
            integrality[self.sl[name]]=1
        self.integrality=integrality

        lb=np.zeros(off,dtype=float); ub=np.full(off,np.inf,dtype=float)
        ub[self.sl['alpha']]=1.0
        vmax=np.max(self.V,axis=0)
        ub[self.sl['price']]=vmax
        ub[self.sl['high']]=vmax
        ub[self.sl['pair']]=1.0
        ub[self.sl['support']]=1.0
        ub[self.sl['tight']]=1.0
        for i in range(n):
            for j in range(m):
                ub[self.pay(i,j)]=self.B[i]
        self.bounds=Bounds(lb,ub)

        rows=[]; lo=[]; hi=[]
        def add(entries,lower=-np.inf,upper=np.inf):
            row=np.zeros(off,dtype=float)
            for idx,val in entries: row[idx]+=val
            rows.append(row); lo.append(lower); hi.append(upper)

        # Buyer budget and no-unnecessary-pacing complementarity.
        for i in range(n):
            entries=[(self.pay(i,j),1.0) for j in range(m)]
            add(entries,upper=self.B[i])
            add(entries+[(self.tight(i),-self.B[i])],lower=0.0)
            add([(self.alpha(i),1.0),(self.tight(i),1.0)],lower=1.0)

        for j in range(m):
            M=float(vmax[j])
            # Exactly one ordered winner/runner-up state.
            add([(self.pair(j,k),1.0) for k in range(npair)],1.0,1.0)
            # Payments clear the good at its second price.
            add([(self.pay(i,j),1.0) for i in range(n)]+[(self.price(j),-1.0)],0.0,0.0)

            # high is at least every paced bid. support=1 forces a tie to high.
            for i in range(n):
                v=float(self.V[i,j])
                add([(self.high(j),1.0),(self.alpha(i),-v)],lower=0.0)
                add([(self.high(j),1.0),(self.alpha(i),-v),(self.support(i,j),M)],upper=M)
                add([(self.pay(i,j),1.0),(self.support(i,j),-self.B[i])],upper=0.0)

            # Selected pair defines both order statistics directly.
            for k,(w,s) in enumerate(self.pairs):
                y=self.pair(j,k)
                vw=float(self.V[w,j]); vs=float(self.V[s,j])
                # high == alpha_w * v_w when y=1
                add([(self.high(j),1.0),(self.alpha(w),-vw),(y,M)],upper=M)
                add([(self.high(j),1.0),(self.alpha(w),-vw),(y,-M)],lower=-M)
                # price == alpha_s * v_s when y=1
                add([(self.price(j),1.0),(self.alpha(s),-vs),(y,M)],upper=M)
                add([(self.price(j),1.0),(self.alpha(s),-vs),(y,-M)],lower=-M)
                # w is highest.
                for r in range(n):
                    vr=float(self.V[r,j])
                    add([(self.alpha(r),vr),(self.alpha(w),-vw),(y,M)],upper=M)
                # s is highest among all bidders except w.
                for r in range(n):
                    if r in (w,s): continue
                    vr=float(self.V[r,j])
                    add([(self.alpha(r),vr),(self.alpha(s),-vs),(y,M)],upper=M)

        A=csr_matrix(np.vstack(rows))
        self.constraints=LinearConstraint(A,np.asarray(lo),np.asarray(hi))

    def alpha(self,i): return self.sl['alpha'].start+i
    def price(self,j): return self.sl['price'].start+j
    def high(self,j): return self.sl['high'].start+j
    def pay(self,i,j): return self.sl['pay'].start+i*self.m+j
    def pair(self,j,k): return self.sl['pair'].start+j*self.npair+k
    def support(self,i,j): return self.sl['support'].start+i*self.m+j
    def tight(self,i): return self.sl['tight'].start+i

    def optimum(self,wr,ww):
        c=np.zeros(self.N,dtype=float)
        c[self.sl['price']]=-float(wr)
        c[self.sl['high']]=-float(ww)
        res=milp(c,integrality=self.integrality,bounds=self.bounds,constraints=self.constraints,
                 options={'time_limit':90.0,'mip_rel_gap':1e-10,'presolve':True,'threads':1,'random_seed':0})
        if not res.success or res.x is None:
            raise RuntimeError(f'pair-state oracle failed: {res.message}')
        p=res.x[self.sl['price']]; h=res.x[self.sl['high']]
        return float(wr*np.sum(p)+ww*np.sum(h))

def _solve_one(args):
    values, budgets, wr, ww = args
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        return PairStateOracle(values, budgets).optimum(wr, ww)

def solve_values(data):
    weights=[tuple(map(int,w)) for w in data['objective_weights']]
    jobs=[]
    for sc in data['scenarios']:
        for wr,ww in weights:
            jobs.append((data['values'],sc['budgets'],wr,ww))
    ctx=mp.get_context('fork')
    with ctx.Pool(processes=2,maxtasksperchild=1) as pool:
        solved=pool.map(_solve_one,jobs)
    rows=[]; k=0
    for sc in data['scenarios']:
        vals=solved[k:k+len(weights)]; k+=len(weights)
        rows.append({'scenario_id':sc['id'],'optimal_values':vals})
    return {'results':rows}

def main():
    if len(sys.argv)!=3:
        raise SystemExit('usage: independent_oracle.py INPUT.json OUTPUT.json')
    data=json.loads(Path(sys.argv[1]).read_text())
    Path(sys.argv[2]).write_text(json.dumps(solve_values(data),sort_keys=True,separators=(',',':'))+'\n')
if __name__=='__main__': main()
