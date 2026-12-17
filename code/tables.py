import json, statistics as st
import sfnvfg as S
from rts import load
G, info, C = load()
out = []
f = lambda x, d=3: f'{x:.{d}f}'
F = json.load(open('../results/out_focal.json'))
sc = {tuple(p): R for p, R in F['scores']}
rows = sorted(F['E'], key=lambda e: sc[tuple(e['path'])])
out.append('% Table: efficient paths for 223 -> 312, tau = 0.5')
for i, e in enumerate(rows, 1):
    P, D = (e['path'], e['D'])
    star = '$^{*}$' if P == F['star'] else ''
    out.append(f'$\\pi_{{{i}}}${star} & {len(P) - 1} & {f(D[0])} & {f(D[1])} & {f(D[2])} & {f(1 - D[3])} & {f(1 - D[4])} & {f(sc[tuple(P)])} \\\\')
out.append('% path list')
for i, e in enumerate(rows, 1):
    out.append(f'% pi_{i}: ' + '--'.join(map(str, e['path'])))
out.append('% Table: models at the example pair')
star = F['star']
dstar = S.readout(G, S.path_label(G, tuple(star)), 0.5)
out.append(f'SFNVFG & {len(star) - 1} & {f(1 - dstar[4])} & {f(1 - dstar[4])} & {f(dstar[0])} & {f(1 - dstar[3])} & efficient \\\\')
for name in ['FSG', 'FNVFG', 'IVFSG(0)', 'IVFSG(0.5)', 'IVFSG(1)']:
    r = F[name]
    eff = 'efficient' if r['n_dominating'] == 0 else f"dominated by {r['n_dominating']}"
    same = ' (= $\\pi^*$)' if r['path'] == star else ''
    out.append(f"{name}{same} & {len(r['path']) - 1} & {f(1 - r['claimed'][4])} & {f(1 - r['true'][4])} & {f(r['true'][0])} & {f(1 - r['true'][3])} & {eff} \\\\")
out.append('% Table: all pairs, tau = 0.5')
R = [r for r in json.load(open('../results/out_allpairs_tau0.5.json')) if r['feasible']]
for name in ['FSG', 'FNVFG', 'IVFSG(0)', 'IVFSG(0.5)', 'IVFSG(1)']:
    found = [r[name] for r in R if r[name]['found']]
    miss = 100 * (len(R) - len(found)) / len(R)
    same = 100 * sum((x['same'] for x in found)) / len(R)
    eff = 100 * sum((x['efficient'] for x in found)) / len(R)
    err = [x['claimed_S'] - x['true_S'] for x in found]
    mae = st.mean((abs(e) for e in err))
    out.append(f'{name} & {f(miss, 1)} & {f(same, 1)} & {f(eff, 1)} & {f(mae)} & {f(min(err))} & {f(max(err))} \\\\')
out.append('% Table: weights')
W = json.load(open('../results/out_weights.json'))
for k, lab in [('equal', '$(1/3,1/3,1/3)$'), ('capacity', '$(1/2,1/4,1/4)$'), ('reliability', '$(1/4,1/2,1/4)$'), ('efficiency', '$(1/4,1/4,1/2)$')]:
    same = 100 * sum((r[k]['star'] == r['equal']['star'] for r in W)) / len(W)
    sub = sum((r[k]['subset_EP'] for r in W))
    out.append(f"{lab} & {f(st.mean((r[k]['E'] for r in W)), 2)} & {f(same, 1)} & {f(st.mean((r[k]['S'] for r in W)))} & {sub}/{len(W)} \\\\")
out.append(f"% mean |E_P| = {st.mean((r['EP'] for r in W)):.2f}, max = {max((r['EP'] for r in W))}")
out.append('% thresholds')
for t in ['0.3', '0.4', '0.5', '0.6', '0.7']:
    A = json.load(open(f'../results/out_allpairs_tau{t}.json'))
    Fe = [r for r in A if r['feasible']]
    out.append(f"{t} & {len(Fe)} & {f(st.mean((r['E'] for r in Fe)), 2)} & {max((r['E'] for r in Fe))} & {f(st.mean((r['EP'] for r in Fe)), 2)} & {max((r['EP'] for r in Fe))} & {f(st.mean((r['time'] for r in A)))} & {f(max((r['time'] for r in A)))} & {sum((r['gap'] > 1e-09 for r in Fe))} \\\\")
out.append('% membership ranges')
for j, name in enumerate(['capacity', 'reliability', 'efficiency']):
    tri = [info[e]['tri'][j] for e in G.edges]
    out.append(f'% {name}: mode min {min((t[1] for t in tri)):.3f} median {st.median((t[1] for t in tri)):.3f} max {max((t[1] for t in tri)):.3f}; width median {st.median(((t[2] - t[0]) / 2 for t in tri)):.3f}')
out.append(f'% constants {C}')
open('../results/tables.txt', 'w').write('\n'.join(out))
print('\n'.join(out))
