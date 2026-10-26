#!/usr/bin/env python3
import json, sys

# Starter preserves the CLI and output envelope. The equilibrium computation is intentionally absent.
def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: engine.py INPUT.json OUTPUT.json')
    data = json.load(open(sys.argv[1], 'r', encoding='utf-8'))
    results=[]
    n=len(data['buyers']); m=len(data['goods'])
    for sc in data['scenarios']:
        rows=[]
        for w in data['objective_weights']:
            rows.append({'weight':w,'objective_value':0.0,'revenue':0.0,'paced_welfare':0.0,
                         'alpha':[1.0]*n,'prices':[0.0]*m,
                         'allocation':[[1.0 if i==0 else 0.0 for _ in range(m)] for i in range(n)]})
        results.append({'scenario_id':sc['id'],'objectives':rows})
    json.dump({'results':results}, open(sys.argv[2], 'w', encoding='utf-8'), sort_keys=True)

if __name__=='__main__': main()
