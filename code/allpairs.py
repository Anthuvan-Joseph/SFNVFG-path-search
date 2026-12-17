import json, sys, time, itertools
from multiprocessing import Pool
import sfnvfg as S
from rts import load
from models import fsg, fnvfg, ivfsg
TAU = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
G, info, _ = load()
MODELS = {'FSG': fsg(G), 'FNVFG': fnvfg(G), 'IVFSG(0)': ivfsg(G, 0.0), 'IVFSG(0.5)': ivfsg(G, 0.5), 'IVFSG(1)': ivfsg(G, 1.0)}

def true_eval(P):
    lab = S.path_label(G, P)
    return S.readout(G, lab, TAU)

def run(pair):
    s, t = pair
    t0 = time.perf_counter()
    eff, st = S.label_search(G, s, t, TAU)
    dt = time.perf_counter() - t0
    effP, _ = S.label_search_P(G, s, t, TAU)
    rec = dict(s=s, t=t, E=len(eff), EP=len(effP), time=dt, formed=st['formed'], stored=st['stored'], labels=st['labels_final'])
    if not eff:
        rec['feasible'] = False
        return rec
    rec['feasible'] = True
    Sb = S.support_bound(G, s, t, TAU)
    Smax = max((1 - d[4] for _, d in eff))
    rec.update(Sb=Sb, Smax=Smax, gap=Sb - Smax)
    pstar, _ = S.compromise(eff)
    rec['star'] = list(pstar)
    rec['star_D'] = dict(eff)[pstar]
    truevecs = [d for _, d in eff]
    for name, H in MODELS.items():
        effM, _ = S.label_search(H, s, t, TAU)
        if not effM:
            rec[name] = dict(found=False)
            continue
        pM, _ = S.compromise(effM)
        dM = dict(effM)[pM]
        dT = true_eval(pM)
        feasT = 1 - dT[4] > 1e-12
        efficient = feasT and (not any((S.dominates(d, dT) for d in truevecs)))
        rec[name] = dict(found=True, path=list(pM), same=pM == pstar, claimed_S=1 - dM[4], true_S=1 - dT[4], efficient=efficient, true_D=dT)
    return rec
if __name__ == '__main__':
    pairs = list(itertools.combinations(G.nodes, 2))
    t0 = time.time()
    with Pool(2) as pool:
        out = pool.map(run, pairs, chunksize=20)
    json.dump(out, open(f'../results/out_allpairs_tau{TAU}.json', 'w'))
    print('pairs', len(out), 'seconds', round(time.time() - t0, 1))
