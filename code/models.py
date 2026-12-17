from sfnvfg import SFNVFG, PL

def _centre(mem):
    (a0, a1), (b0, b1) = mem
    return 0.25 * (a0 + a1 + b0 + b1)

def fsg(G):
    edges = {e: [((c, c), (c, c)) for c in map(_centre, G.edges[e])] for e in G.edges}
    return SFNVFG(G.nodes, edges, G.lam)

def fnvfg(G):
    edges = {}
    for e, mems in G.edges.items():
        a0 = sum((l * m[0][0] for l, m in zip(G.lam, mems)))
        a1 = sum((l * m[0][1] for l, m in zip(G.lam, mems)))
        b0 = sum((l * m[1][0] for l, m in zip(G.lam, mems)))
        b1 = sum((l * m[1][1] for l, m in zip(G.lam, mems)))
        edges[e] = [((a0, a1), (b0, b1))]
    return SFNVFG(G.nodes, edges, [1.0])

def ivfsg(G, alpha):
    edges = {}
    for e, mems in G.edges.items():
        row = []
        for m in mems:
            P = PL.from_edge(m)
            l, r = (P.lval(alpha), P.rval(alpha))
            row.append(((l, l), (r, r)))
        edges[e] = row
    return SFNVFG(G.nodes, edges, G.lam)
