import json, sys
import sfnvfg as S
from rts import load
from models import fsg, fnvfg, ivfsg
G, info, _ = load()
M = {'FSG': fsg(G), 'FNVFG': fnvfg(G), 'IVFSG(0)': ivfsg(G, 0), 'IVFSG(0.5)': ivfsg(G, 0.5), 'IVFSG(1)': ivfsg(G, 1)}
out = {}
for tau in (0.6, 0.7):
    R = json.load(open(f'../results/out_allpairs_tau{tau}.json'))
    bad = [(r['s'], r['t']) for r in R if not r['feasible']]
    cnt = {k: 0 for k in M}
    for s, t in bad:
        for k, H in M.items():
            eff, _ = S.label_search(H, s, t, tau)
            cnt[k] += bool(eff)
    out[str(tau)] = dict(infeasible_pairs=len(bad), false_accept=cnt)
    print(tau, len(bad), cnt, flush=True)
json.dump(out, open('../results/out_infeas.json', 'w'))
