import json, time, sys
import sfnvfg as S
from rts import load
from models import fsg, fnvfg, ivfsg
s, t, TAU = (223, 312, 0.5)
G, info, _ = load()
t0 = time.time()
eff, st = S.label_search(G, s, t, TAU)
dt = time.time() - t0
pstar, scores = S.compromise(eff)
out = dict(s=s, t=t, tau=TAU, time=dt, stats=st, E=[dict(path=list(P), D=list(d)) for P, d in eff], star=list(pstar), scores=[[list(P), R] for P, R in scores])
Sb = S.support_bound(G, s, t, TAU)
out['Sb'] = Sb
out['thmB'] = S.max_support_fixed_m(G, s, t, TAU)
lab = S.path_label(G, pstar)
out['star_param'] = [dict(sat=lab.sig[j].sat(TAU), centre=lab.sig[j].centre()) for j in range(3)]
out['star_uids'] = [info[frozenset((a, b))]['uid'] for a, b in zip(pstar, pstar[1:])]
truevecs = [d for _, d in eff]
for name, H in {'FSG': fsg(G), 'FNVFG': fnvfg(G), 'IVFSG(0)': ivfsg(G, 0), 'IVFSG(0.5)': ivfsg(G, 0.5), 'IVFSG(1)': ivfsg(G, 1)}.items():
    effM, _ = S.label_search(H, s, t, TAU)
    if not effM:
        out[name] = dict(found=False)
        continue
    pM, _ = S.compromise(effM)
    dM = dict(effM)[pM]
    dT = S.readout(G, S.path_label(G, pM), TAU)
    dom = [list(P) for P, d in eff if S.dominates(d, dT)]
    out[name] = dict(found=True, E=len(effM), path=list(pM), claimed=list(dM), true=list(dT), dominated_by=dom[:3], n_dominating=len(dom))
t0 = time.time()
cnt = 0
stack = [(s, (s,))]
CAP = 3000000
while stack and cnt <= CAP:
    v, P = stack.pop()
    if v == t:
        cnt += 1
        continue
    for y in G.adj[v]:
        if y not in P:
            stack.append((y, P + (y,)))
out['paths_counted'] = cnt
out['count_capped'] = cnt > CAP
out['count_time'] = time.time() - t0
json.dump(out, open('../results/out_focal.json', 'w'), indent=1, default=float)
print(json.dumps({k: out[k] for k in ['time', 'stats', 'Sb', 'thmB', 'star', 'star_uids', 'star_param', 'paths_counted', 'count_capped', 'count_time']}, indent=1, default=float))
for e in out['E']:
    print([round(x, 4) for x in e['D']], e['path'])
for n in ['FSG', 'FNVFG', 'IVFSG(0)', 'IVFSG(0.5)', 'IVFSG(1)']:
    print(n, {k: v if not isinstance(v, list) or k in ('path', 'dominated_by') else [round(x, 4) for x in v] for k, v in out[n].items()})
