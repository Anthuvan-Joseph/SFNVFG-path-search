import json, random, signal, time
from multiprocessing import Pool
import sfnvfg as S
from scigrid import load
from models import fsg, fnvfg, ivfsg
TAU, BETA, LIMIT = (0.5, 0.75, 150)
G, tri = load()
MODELS = {'FSG': fsg(G), 'FNVFG': fnvfg(G), 'IVFSG(0)': ivfsg(G, 0.0), 'IVFSG(0.5)': ivfsg(G, 0.5), 'IVFSG(1)': ivfsg(G, 1.0)}

class TO(Exception):
    pass

def h(*a):
    raise TO()

def timed(H, s, t):
    signal.alarm(LIMIT)
    try:
        t0 = time.perf_counter()
        eff, st = S.label_search(H, s, t, TAU, BETA)
        return (eff, st, time.perf_counter() - t0)
    except TO:
        return (None, None, None)
    finally:
        signal.alarm(0)

def run(pair):
    signal.signal(signal.SIGALRM, h)
    s, t = pair
    eff, st, dt = timed(G, s, t)
    rec = dict(s=s, t=t)
    if eff is None:
        rec['timeout'] = True
        return rec
    rec.update(timeout=False, E=len(eff), time=dt, stored=st['stored'], formed=st['formed'], rejected=st['rejected'])
    if not eff:
        rec['feasible'] = False
    else:
        rec['feasible'] = True
        p, sc = S.compromise(eff)
        rec['star'] = list(p)
        rec['star_D'] = list(dict(eff)[p])
        rec['E_list'] = [[list(P), list(d)] for P, d in eff]
    vecs = [d for _, d in eff]
    for name, M in MODELS.items():
        eM, _, dM = timed(M, s, t)
        if eM is None:
            rec[name] = dict(timeout=True)
            continue
        if not eM:
            rec[name] = dict(found=False, time=dM)
            continue
        pM, _ = S.compromise(eM)
        dC = dict(eM)[pM]
        dT = S.readout(G, S.path_label(G, pM), TAU)
        feasT = 1 - dT[4] >= BETA - 1e-12
        effT = feasT and (not any((S.dominates(v, dT) for v in vecs)))
        rec[name] = dict(found=True, time=dM, path=list(pM), same=eff and pM == tuple(rec.get('star', [])) or False, claimed_S=1 - dC[4], true_S=1 - dT[4], true_feasible=feasT, efficient=effT, true_D=list(dT))
    return rec
if __name__ == '__main__':
    rng = random.Random(2026)
    pairs = [('448', '467')] + [tuple(rng.sample(G.nodes, 2)) for _ in range(20)]
    out = []
    with Pool(2) as pool:
        for i, r in enumerate(pool.imap_unordered(run, pairs)):
            out.append(r)
            print(i + 1, r['s'], r['t'], 'timeout' if r['timeout'] else f"E={r['E']} t={r['time']:.1f}s", flush=True)
            json.dump(out, open('../results/out_scigrid.json', 'w'))
    print('done', flush=True)
