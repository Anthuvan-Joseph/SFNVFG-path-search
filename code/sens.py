import json, random, sys, itertools, time
from multiprocessing import Pool
import sfnvfg as S
from rts import load
TAU = 0.5
WEIGHTS = {'equal': (1 / 3, 1 / 3, 1 / 3), 'capacity': (0.5, 0.25, 0.25), 'reliability': (0.25, 0.5, 0.25), 'efficiency': (0.25, 0.25, 0.5)}
GS = {k: load(lam=w)[0] for k, w in WEIGHTS.items()}
G0 = GS['equal']

def weights_pair(pair):
    s, t = pair
    effP, _ = S.label_search_P(G0, s, t, TAU)
    vecP = [d for _, d in effP]
    rec = {'s': s, 't': t, 'EP': len(effP)}
    for k, G in GS.items():
        eff, _ = S.label_search(G, s, t, TAU)
        p, _ = S.compromise(eff)
        inP = True
        for P, _d in eff:
            dP = S.readout_P(G0, P, TAU)
            if any((S.dominates(v, dP) for v in vecP)):
                inP = False
        rec[k] = dict(E=len(eff), star=list(p), S=1 - dict(eff)[p][4], subset_EP=inP)
    return rec

def perturb(G, delta, rng):
    edges = {}
    for e, mems in G.edges.items():
        row = []
        for (a, m), (b, _) in mems:
            x = sorted((min(1.0, max(0.0, v + rng.uniform(-delta, delta))) for v in (a, m, b)))
            row.append(((x[0], x[1]), (x[2], x[1])))
        edges[e] = row
    return S.SFNVFG(G.nodes, edges, G.lam)

def robust_pair(args):
    (s, t), seed = args
    rng = random.Random(seed)
    eff, _ = S.label_search(G0, s, t, TAU)
    p0, _ = S.compromise(eff)
    S0 = 1 - S.readout(G0, S.path_label(G0, p0), TAU)[4]
    out = {'s': s, 't': t}
    for delta in (0.01, 0.02, 0.05):
        same, dS = (0, [])
        for r in range(30):
            H = perturb(G0, delta, rng)
            effH, _ = S.label_search(H, s, t, TAU)
            pH, _ = S.compromise(effH)
            same += pH == p0
            dS.append(abs(1 - S.readout(H, S.path_label(H, p0), TAU)[4] - S0))
        out[str(delta)] = dict(same=same / 30, mean_dS=sum(dS) / len(dS), max_dS=max(dS))
    return out
if __name__ == '__main__':
    which = sys.argv[1]
    pairs = list(itertools.combinations(G0.nodes, 2))
    t0 = time.time()
    if which == 'weights':
        with Pool(2) as pool:
            res = pool.map(weights_pair, pairs, chunksize=20)
    else:
        rng = random.Random(2026)
        sample = rng.sample(pairs, 100)
        if (223, 312) not in sample:
            sample[0] = (223, 312)
        with Pool(2) as pool:
            res = pool.map(robust_pair, [(p, 17 + i) for i, p in enumerate(sample)])
    json.dump(res, open(f'../results/out_{which}.json', 'w'))
    print(which, len(res), round(time.time() - t0, 1), 's')
