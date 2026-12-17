import sfnvfg as S
from randgraph import random_graph

def run(name, leq):
    S.Label.leq = leq
    bad = cases = 0
    for n in (10, 12, 14):
        for m in (2, 3):
            for seed in range(15):
                G = random_graph(n, 3.5, m, seed=9000 + 100 * n + 10 * m + seed)
                eff, _ = S.label_search(G, 0, n - 1, 0.5)
                bf, _ = S.brute_force(G, 0, n - 1, 0.5)
                cases += 1
                bad += S.vec_set(eff) != S.vec_set(bf)
    print(name, cases, 'cases, mismatches', bad)
orig = S.Label.leq
run('correct label order:', orig)
run('strengths ignored:', lambda a, o: a.cwb <= o.cwb + 1e-12 and a.pwe <= o.pwe + 1e-12 and all((x <= y + 1e-12 for x, y in zip(a.mw, o.mw))))
run('MW aggregated:', lambda a, o: a.cwb <= o.cwb + 1e-12 and a.pwe <= o.pwe + 1e-12 and (sum(a.mw) <= sum(o.mw) + 1e-12) and all((so.leq(ss) for ss, so in zip(a.sig, o.sig))))
