import json, time, sys
from sfnvfg import label_search, brute_force, vec_set, max_support_fixed_m, path_label, support, all_simple_paths
from randgraph import random_graph
res = []
cases = 0
mismatch = 0
thmB_mismatch = 0
for n in (6, 8, 10, 12):
    for m in (2, 3, 4):
        for tau in (0.3, 0.5, 0.7):
            for seed in range(10):
                G = random_graph(n, 3.0, m, seed=1000 * n + 100 * m + seed, crisp_prob=0.15)
                s, t = (0, n - 1)
                eff, st = label_search(G, s, t, tau)
                bf, npaths = brute_force(G, s, t, tau)
                ok = vec_set(eff) == vec_set(bf)
                paths = all_simple_paths(G, s, t)
                best = max((support(G, path_label(G, P), tau) for P in paths), default=0.0)
                tb = max_support_fixed_m(G, s, t, tau)
                okB = abs(best - tb) < 1e-09
                cases += 1
                mismatch += not ok
                thmB_mismatch += not okB
                res.append(dict(n=n, m=m, tau=tau, seed=seed, paths=npaths, eff=len(eff), bf_eff=len(bf), ok=ok, okB=okB))
print(json.dumps(dict(cases=cases, alg_mismatch=mismatch, thmB_mismatch=thmB_mismatch, max_paths=max((r['paths'] for r in res)), mean_paths=sum((r['paths'] for r in res)) / len(res)), indent=1))
json.dump(res, open('../results/out_verify.json', 'w'))
