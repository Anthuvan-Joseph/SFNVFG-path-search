import pandas as pd, numpy as np
from sfnvfg import SFNVFG
D = '../data/scigrid/'
PERIODS = [range(0, 6), range(6, 12), range(12, 18), range(18, 24)]

def load(lam=None):
    lines = pd.read_csv(D + 'lines.csv', index_col=0)
    tr = pd.read_csv(D + 'transformers.csv', index_col=0)
    lines.index = lines.index.astype(str)
    tr.index = tr.index.astype(str)
    lines.loc[['316', '527', '602'], 's_nom'] = 1715
    lines['lim'] = 0.7 * lines['s_nom']
    tr['lim'] = tr['s_nom'] * (tr['s_max_pu'] if 's_max_pu' in tr else 1.0)
    pl = pd.read_csv(D + 'lines_p0.csv', index_col=0)
    pt = pd.read_csv(D + 'trafos_p0.csv', index_col=0)
    pl.columns = pl.columns.astype(str)
    pt.columns = pt.columns.astype(str)
    flows, lims = ({}, {})
    for df, p in ((lines, pl), (tr, pt)):
        for i, r in df.iterrows():
            a, b = (str(r['bus0']), str(r['bus1']))
            if a == b:
                continue
            k = frozenset((a, b))
            flows[k] = flows.get(k, 0) + p[i].abs().values
            lims[k] = lims.get(k, 0) + r['lim']
    edges, tri = ({}, {})
    for k in flows:
        h = np.clip(1 - flows[k] / lims[k], 0, 1)
        row = []
        for per in PERIODS:
            v = h[list(per)]
            a, m, b = (float(v.min()), float(np.median(v)), float(v.max()))
            row.append(((a, m), (b, m)))
        edges[k] = row
        tri[k] = [(x[0][0], x[0][1], x[1][0]) for x in row]
    nodes = sorted({v for k in edges for v in k})
    lam = lam or [0.25] * 4
    return (SFNVFG(nodes, edges, lam), tri)
