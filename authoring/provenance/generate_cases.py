#!/usr/bin/env python3
from __future__ import annotations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

MATRICES=[
 [[8,10,4,13,16,5,3,3,1,13],[18,10,2,8,17,18,12,9,6,4],[9,7,1,9,9,7,6,10,10,12],[3,20,11,13,17,8,6,8,16,9]],
 [[5,11,4,13,16,7,3,2,1,13],[18,10,2,6,15,18,12,7,6,2],[9,6,1,10,9,7,6,9,10,14],[3,21,11,13,17,6,6,8,16,9]],
 [[6,9,5,13,16,5,3,6,3,14],[18,10,2,8,17,15,12,7,9,4],[7,6,1,9,9,8,5,11,9,12],[2,20,13,13,17,8,6,6,16,6]],
 [[7,10,3,15,16,5,2,3,1,11],[18,7,2,8,17,19,9,7,6,5],[9,6,1,9,9,9,6,11,8,12],[3,17,11,13,20,8,6,8,16,9]],
 [[8,10,4,13,16,7,1,5,1,13],[18,10,3,6,17,18,12,9,5,6],[9,9,1,11,10,7,6,10,10,12],[2,20,11,13,17,8,6,8,16,10]],
]

WEIGHTS=[[1,0],[-1,0],[0,1],[-2,1],[-3,2],[-1,2]]
SCENARIOS=[
 {'id':'base','budgets':[12,40,39,36]},
 {'id':'budget-shift-a','budgets':[12,41,39,36]},
 {'id':'budget-shift-b','budgets':[12,40,39,37]},
]

def make_hidden(k):
    return {
      'buyers':[f'b{i}' for i in range(4)],
      'goods':[f'g{j}' for j in range(10)],
      'values':MATRICES[k],
      'scenarios':SCENARIOS,
      'objective_weights':WEIGHTS,
    }

def make_public():
    base=MATRICES[0]
    return {
      'buyers':['a','b','c'],
      'goods':[f'g{j}' for j in range(6)],
      'values':[row[:6] for row in base[:3]],
      'scenarios':[
        {'id':'public-base','budgets':[10,25,20]},
        {'id':'public-shift','budgets':[12,23,21]},
      ],
      'objective_weights':[[1,0],[-1,0],[0,1],[-2,1]],
    }

def main():
    cases=ROOT/'tests'/'cases'; cases.mkdir(parents=True,exist_ok=True)
    for k in range(5):
        (cases/f'case_{k}.json').write_text(json.dumps(make_hidden(k),sort_keys=True,separators=(',',':'))+'\n')
    data=ROOT/'environment'/'app'/'data'; data.mkdir(parents=True,exist_ok=True)
    (data/'example.json').write_text(json.dumps(make_public(),sort_keys=True,separators=(',',':'))+'\n')

if __name__=='__main__': main()
