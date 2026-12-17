import json, time, signal
from multiprocessing import Pool
import sfnvfg as S
from randgraph import random_graph2

class TO(Exception):
    pass

def h(*a):
    raise TO()

def one(args):
    n, m, seed = args
    signal.signal(signal.SIGALRM, h)
    G = random_graph2(n, 3.0, m, seed=70000 + 1000 * n + 100 * m + seed)
    rec = dict(n=n, m=m, seed=seed, edges=len(G.edges))
    signal.alarm(60)
    try:
        t0 = time.perf_counter()
        eff, st = S.label_search(G, 0, n - 1, 0.5)
        rec.update(time=time.perf_counter() - t0, E=len(eff), stored=st['stored'], formed=st['formed'], timeout=False)
    except TO:
        rec.update(timeout=True)
    finally:
        signal.alarm(0)
    return rec
if __name__ == '__main__':
    jobs = [(n, m, s) for n in (10, 20, 30, 40, 50, 60) for m in (2, 3, 4) for s in range(10)]
    res = []
    with Pool(2) as p:
        for i, r in enumerate(p.imap_unordered(one, jobs)):
            res.append(r)
            if (i + 1) % 30 == 0:
                print(i + 1, flush=True)
    json.dump(res, open('../results/out_scale.json', 'w'))
    print('done')
