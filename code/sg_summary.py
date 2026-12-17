import json, statistics as st
from scigrid import load
MODELS = ['FSG', 'FNVFG', 'IVFSG(0)', 'IVFSG(0.5)', 'IVFSG(1)']
R = json.load(open('../results/out_scigrid.json')) + json.load(open('../results/out_scigrid100.json'))
F = [r for r in R if not r.get('timeout') and r['feasible']]
I = [r for r in R if not r.get('timeout') and (not r['feasible'])]
res = {}
for m in MODELS:
    E = [r[m]['claimed_S'] - r[m]['true_S'] for r in F if r[m].get('found')]
    res[m] = dict(timeouts=sum((1 for r in R if r.get(m, {}).get('timeout'))), missed=sum((1 for r in F if not r[m].get('found'))), same=sum((1 for r in F if r[m].get('same'))), eff=sum((1 for r in F if r[m].get('found') and r[m]['efficient'])), tinf=sum((1 for r in F if r[m].get('found') and (not r[m]['true_feasible']))), fa=sum((1 for r in I if r[m].get('found'))), mae=sum((abs(e) for e in E)) / len(E), emin=min(E), emax=max(E))
json.dump(dict(n=len(R), F=len(F), I=len(I), res=res), open('../results/out_scigrid_summary.json', 'w'))
G, tri = load()
Iv, Dv, crisp = ([], [], 0)
for row in tri.values():
    w = [(b - a) / 2 for a, m, b in row]
    c = [(a + 2 * m + b) / 4 for a, m, b in row]
    cm = sum(c) / len(c)
    Iv.append(sum(w) / len(w))
    Dv.append(sum((abs(x - cm) for x in c)) / len(c))
    crisp += all((x == 0 for x in w))
stats = dict(I_med=st.median(Iv), I_max=max(Iv), D_med=st.median(Dv), D_max=max(Dv), share=sum((d > i for d, i in zip(Dv, Iv))) / len(Iv), crisp=crisp)
json.dump(stats, open('../results/out_scigrid_stats.json', 'w'))
print(stats)
