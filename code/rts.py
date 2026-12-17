import pandas as pd
from sfnvfg import SFNVFG
D_RES = 0.1

def load(path='../data/branch.csv', lam=(1 / 3, 1 / 3, 1 / 3), area=None):
    b = pd.read_csv(path)
    if area is not None:
        b = b[(b['From Bus'] // 100 == area) & (b['To Bus'] // 100 == area)]
    b = b.assign(key=b.apply(lambda r: frozenset((int(r['From Bus']), int(r['To Bus']))), axis=1))
    b = b.drop_duplicates('key')
    Smax = b['STE Rating'].max()
    F = (b['Perm OutRate'] + b['Tran OutRate']).max()
    Rstar = (1 + D_RES) * b['R'].max()
    edges, info = ({}, {})
    for _, r in b.iterrows():
        cap = (r['Cont Rating'] / Smax, r['LTE Rating'] / Smax, r['STE Rating'] / Smax)
        fp, ft = (r['Perm OutRate'], r['Tran OutRate'])
        rel = (1 - (fp + ft) / F, 1 - (fp + ft / 2) / F, 1 - fp / F)
        R = r['R']
        eff = (1 - (1 + D_RES) * R / Rstar, 1 - R / Rstar, 1 - (1 - D_RES) * R / Rstar)
        tri = [cap, rel, eff]
        edges[r['key']] = [((a, m), (bb, m)) for a, m, bb in tri]
        info[r['key']] = dict(uid=r['UID'], tri=tri, length=r['Length'], tr=r['Tr Ratio'] > 0)
    nodes = sorted({v for e in edges for v in e})
    return (SFNVFG(nodes, edges, list(lam)), info, dict(Smax=Smax, F=F, Rstar=Rstar))
