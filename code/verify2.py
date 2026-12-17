import json, time
import sfnvfg as S
from randgraph import random_graph
cases = mm = 0
maxp = 0
tot = 0
for n in (14, 16, 18):
    for m in (2, 3):
        for seed in range(8):
            G = random_graph(n, 3.5, m, seed=7000 + 100 * n + 10 * m + seed, crisp_prob=0.15)
            eff, st = S.label_search(G, 0, n - 1, 0.5)
            bf, npaths = S.brute_force(G, 0, n - 1, 0.5)
            cases += 1
            mm += S.vec_set(eff) != S.vec_set(bf)
            maxp = max(maxp, npaths)
            tot += npaths
print('larger:', cases, 'cases, mismatches', mm, 'max paths', maxp, 'mean', tot / cases)
orig = S.Label.leq

def bad_leq(self, o):
    if self.cwb > o.cwb + 1e-12 or self.pwe > o.pwe + 1e-12:
        return False
    if any((a > b + 1e-12 for a, b in zip(self.mw, o.mw))):
        return False
    return all((ss.centre() >= so.centre() - 1e-12 and ss.sat(0.5) >= so.sat(0.5) - 1e-12 for ss, so in zip(self.sig, o.sig)))
S.Label.leq = bad_leq
bad = 0
cases = 0
for n in (10, 12, 14):
    for m in (2, 3):
        for seed in range(15):
            G = random_graph(n, 3.5, m, seed=9000 + 100 * n + 10 * m + seed)
            eff, _ = S.label_search(G, 0, n - 1, 0.5)
            bf, _ = S.brute_force(G, 0, n - 1, 0.5)
            cases += 1
            bad += S.vec_set(eff) != S.vec_set(bf)
print('mutated (scalar centre labels):', cases, 'cases, mismatches', bad)
