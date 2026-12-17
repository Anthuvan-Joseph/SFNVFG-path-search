import json
import sfnvfg as S
from randgraph import random_graph
cases = bad = 0
for n in (6, 8, 10, 12):
    for m in (2, 3):
        for tau in (0.3, 0.5, 0.7):
            for seed in range(3):
                G = random_graph(n, 3.0, m, seed=5000 + 1000 * n + 100 * m + seed, crisp_prob=0.15)
                eff, _ = S.label_search_P(G, 0, n - 1, tau)
                cand = []
                for P in S.all_simple_paths(G, 0, n - 1):
                    d = S.readout_P(G, P, tau)
                    if sum((l * (1 - d[5 * j + 4]) for j, l in enumerate(G.lam))) > 1e-12:
                        cand.append((P, d))
                bf = S.pareto(cand)
                cases += 1
                bad += S.vec_set(eff) != S.vec_set(bf)
print(json.dumps(dict(cases=cases, mismatches=bad)))
