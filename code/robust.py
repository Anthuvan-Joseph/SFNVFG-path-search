import json, random, itertools, time, signal, sys
from multiprocessing import Pool
import sfnvfg as S
from sens import perturb, G0, TAU

class TO(Exception):
    pass

def h(*a):
    raise TO()

def robust_pair(args):
    (s, t), seed = args
    signal.signal(signal.SIGALRM, h)
    rng = random.Random(seed)
    eff, _ = S.label_search(G0, s, t, TAU)
    p0, _ = S.compromise(eff)
    S0 = 1 - S.readout(G0, S.path_label(G0, p0), TAU)[4]
    out = {'s': s, 't': t, 'E': len(eff)}
    t0 = time.time()
    for delta in (0.01, 0.02, 0.05):
        same = n = 0
        dS = []
        tl = []
        for r in range(20):
            H = perturb(G0, delta, rng)
            signal.alarm(30)
            try:
                a = time.perf_counter()
                effH, _ = S.label_search(H, s, t, TAU)
                tl.append(time.perf_counter() - a)
            except TO:
                continue
            finally:
                signal.alarm(0)
            pH, _ = S.compromise(effH)
            n += 1
            same += pH == p0
            dS.append(abs(1 - S.readout(H, S.path_label(H, p0), TAU)[4] - S0))
        out[str(delta)] = dict(n=n, same=same / max(n, 1), mean_dS=sum(dS) / max(len(dS), 1), max_dS=max(dS, default=0), mean_time=sum(tl) / max(len(tl), 1))
    out['pair_time'] = time.time() - t0
    return out
if __name__ == '__main__':
    pairs = list(itertools.combinations(G0.nodes, 2))
    rng = random.Random(2026)
    sample = rng.sample(pairs, 39) + [(223, 312)]
    res = []
    with Pool(2) as pool:
        for i, r in enumerate(pool.imap_unordered(robust_pair, [(p, 17 + i) for i, p in enumerate(sample)])):
            res.append(r)
            print(i + 1, r['s'], r['t'], round(r['pair_time'], 1), flush=True)
    json.dump(res, open('../results/out_robust.json', 'w'))
