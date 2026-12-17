import json, random, itertools, time, signal
from multiprocessing import Pool
import sfnvfg as S
from sens import perturb, G0, TAU

class TO(Exception):
    pass

def h(*a):
    raise TO()

def score(eff, P, dP):
    k = len(dP)
    lo = [min((d[r] for _, d in eff)) for r in range(k)]
    hi = [max((d[r] for _, d in eff)) for r in range(k)]
    keep = [r for r in range(k) if hi[r] - lo[r] > 1e-12]
    if not keep:
        return 0.0
    z = [(dP[r] - lo[r]) / (hi[r] - lo[r]) for r in keep]
    th = 1 / len(keep)
    return max((th * x for x in z)) + 0.001 * sum((th * x for x in z))

def robust_pair(args):
    (s, t), seed = args
    signal.signal(signal.SIGALRM, h)
    rng = random.Random(seed)
    eff, _ = S.label_search(G0, s, t, TAU)
    p0, _ = S.compromise(eff)
    E0 = {P for P, _ in eff}
    S0 = 1 - S.readout(G0, S.path_label(G0, p0), TAU)[4]
    out = {'s': s, 't': t, 'E': len(eff)}
    for delta in (0.01, 0.02, 0.05):
        n = same = stilleff = inE0 = nofeas = 0
        dS = []
        reg = []
        for r in range(20):
            H = perturb(G0, delta, rng)
            signal.alarm(30)
            try:
                effH, _ = S.label_search(H, s, t, TAU)
            except TO:
                continue
            finally:
                signal.alarm(0)
            if not effH:
                nofeas += 1
                continue
            pH, sc = S.compromise(effH)
            n += 1
            same += pH == p0
            inE0 += pH in E0
            d0 = S.readout(H, S.path_label(H, p0), TAU)
            ok = 1 - d0[4] > 1e-12 and (not any((S.dominates(d, d0) for _, d in effH)))
            stilleff += ok
            reg.append(score(effH, p0, d0) - dict(sc)[pH])
            dS.append(abs(1 - d0[4] - S0))
        out[str(delta)] = dict(nofeas=nofeas, n=n, same=same / max(n, 1), still_eff=stilleff / max(n, 1), in_E0=inE0 / max(n, 1), mean_regret=sum(reg) / max(n, 1), max_regret=max(reg, default=0), mean_dS=sum(dS) / max(n, 1), max_dS=max(dS, default=0))
    return out
if __name__ == '__main__':
    pairs = list(itertools.combinations(G0.nodes, 2))
    rng = random.Random(2026)
    sample = rng.sample(pairs, 39) + [(223, 312)]
    res = []
    with Pool(2) as pool:
        for i, r in enumerate(pool.imap_unordered(robust_pair, [(p, 17 + i) for i, p in enumerate(sample)])):
            res.append(r)
            print(i + 1, flush=True)
    json.dump(res, open('../results/out_robust3.json', 'w'))
    print('done')
