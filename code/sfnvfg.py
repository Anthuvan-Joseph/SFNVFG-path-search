from __future__ import annotations
import itertools
from collections import deque
EPS = 1e-12

class PL:
    __slots__ = ('lo', 'up', '_c')

    def __init__(self, lo, up):
        self.lo = _prune(lo)
        self.up = _prune(up)
        self._c = None

    @staticmethod
    def one():
        return PL([(1.0, 1.0)], [(1.0, 1.0)])

    @staticmethod
    def from_edge(mem):
        (a0, a1), (b0, b1) = mem
        return PL([(a0, a1)], [(b0, b1)])

    def meet(self, other):
        return PL(self.lo + other.lo, self.up + other.up)

    def lval(self, al):
        return min((p + al * (q - p) for p, q in self.lo))

    def rval(self, al):
        return min((p + al * (q - p) for p, q in self.up))

    def breaks(self):
        return _breaks(self.lo) | _breaks(self.up)

    def centre(self):
        if self._c is None:
            self._c = 0.5 * (_integral(self.lo) + _integral(self.up))
        return self._c

    def sat(self, tau):
        worst = 0.0
        for a0, a1 in self.lo:
            if a1 - a0 > EPS:
                worst = max(worst, (tau - a0) / (a1 - a0))
            elif a0 < tau - EPS:
                return 0.0
        return min(1.0, max(0.0, 1.0 - worst))

    def leq(self, other):
        pts = {0.0, 1.0} | self.breaks() | other.breaks()
        for al in pts:
            if self.lval(al) > other.lval(al) + 1e-10:
                return False
            if self.rval(al) > other.rval(al) + 1e-10:
                return False
        return True

def _prune(lines):
    lines = sorted(set(lines))
    keep = []
    for i, (p, q) in enumerate(lines):
        dominated = False
        for j, (p2, q2) in enumerate(lines):
            if j == i or not (p2 <= p + EPS and q2 <= q + EPS):
                continue
            strictly = p2 < p - EPS or q2 < q - EPS
            if strictly or j < i:
                dominated = True
                break
        if not dominated:
            keep.append((p, q))
    return keep

def _breaks(lines):
    out = set()
    for (p1, q1), (p2, q2) in itertools.combinations(lines, 2):
        den = q1 - p1 - (q2 - p2)
        if abs(den) > EPS:
            al = (p2 - p1) / den
            if EPS < al < 1 - EPS:
                out.add(al)
    return out

def _integral(lines):
    pts = sorted({0.0, 1.0} | _breaks(lines))
    f = lambda al: min((p + al * (q - p) for p, q in lines))
    return sum((0.5 * (f(x) + f(y)) * (y - x) for x, y in zip(pts, pts[1:])))

def width(mem):
    (a0, a1), (b0, b1) = mem
    return 0.5 * (b0 + b1 - (a0 + a1))

class SFNVFG:

    def __init__(self, nodes, edges, lam):
        self.nodes = list(nodes)
        self.edges = edges
        self.lam = list(lam)
        self.m = len(lam)
        self.adj = {v: [] for v in self.nodes}
        for e in edges:
            u, v = tuple(e)
            self.adj[u].append(v)
            self.adj[v].append(u)
        self.w = {e: [width(edges[e][j]) for j in range(self.m)] for e in edges}

    def mem(self, u, v):
        return self.edges[frozenset((u, v))]

    def wid(self, u, v):
        return self.w[frozenset((u, v))]

class Label:
    __slots__ = ('cwb', 'pwe', 'mw', 'sig')

    def __init__(self, cwb, pwe, mw, sig):
        self.cwb, self.pwe, self.mw, self.sig = (cwb, pwe, mw, sig)

    def leq(self, o):
        if self.cwb > o.cwb + 1e-12 or self.pwe > o.pwe + 1e-12:
            return False
        if any((a > b + 1e-12 for a, b in zip(self.mw, o.mw))):
            return False
        return all((so.leq(ss) for ss, so in zip(self.sig, o.sig)))

def initial_label(G):
    return Label(0.0, 0.0, tuple((0.0 for _ in range(G.m))), tuple((PL.one() for _ in range(G.m))))

def update(G, lab, arc, y):
    v = arc[1] if arc else None
    return _upd(G, lab, arc, y)

def _upd(G, lab, arc, y):
    x = arc[1]
    wn = G.wid(x, y)
    mem = G.mem(x, y)
    lam = G.lam
    cwb = lab.cwb + sum((l * w for l, w in zip(lam, wn)))
    if arc[0] is None:
        pwe = lab.pwe
    else:
        wo = G.wid(arc[0], x)
        pwe = lab.pwe + sum((l * max(0.0, a - b) for l, a, b in zip(lam, wn, wo)))
    mw = tuple((max(a, b) for a, b in zip(lab.mw, wn)))
    sig = tuple((s.meet(PL.from_edge(mem[j])) for j, s in enumerate(lab.sig)))
    return Label(cwb, pwe, mw, sig)

def readout(G, lab, tau):
    lam = G.lam
    return (lab.cwb, lab.pwe, sum((l * z for l, z in zip(lam, lab.mw))), 1.0 - sum((l * s.centre() for l, s in zip(lam, lab.sig))), 1.0 - sum((l * s.sat(tau) for l, s in zip(lam, lab.sig))))

def support(G, lab, tau):
    return sum((l * s.sat(tau) for l, s in zip(G.lam, lab.sig)))

def feasible(G, lab, tau, beta):
    S = support(G, lab, tau)
    return S > 1e-12 if beta == 0 else S >= beta - 1e-12

def path_label(G, path):
    lab = initial_label(G)
    arc = (None, path[0])
    for y in path[1:]:
        lab = _upd(G, lab, arc, y)
        arc = (arc[1], y)
    return lab

def dominates(d1, d2, tol=1e-09):
    return all((a <= b + tol for a, b in zip(d1, d2))) and any((a < b - tol for a, b in zip(d1, d2)))

def pareto(items):
    out = []
    for i, (k, d) in enumerate(items):
        if not any((dominates(d2, d) for j, (k2, d2) in enumerate(items) if j != i)):
            out.append((k, d))
    return out

def label_search(G, s, t, tau, beta=0.0):
    stats = {'formed': 0, 'rejected': 0, 'discarded': 0, 'stored': 0, 'removed': 0}
    store = {}
    queue = deque()
    root = initial_label(G)
    for y in G.adj[s]:
        lab = _upd(G, root, (None, s), y)
        stats['formed'] += 1
        if feasible(G, lab, tau, beta):
            rec = [(s, y), lab, True]
            store.setdefault((s, y), []).append(rec)
            queue.append(rec)
            stats['stored'] += 1
        else:
            stats['rejected'] += 1
    while queue:
        rec = queue.popleft()
        P, lab, alive = rec
        if not alive or P[-1] == t:
            continue
        u, v = (P[-2], P[-1])
        visited = set(P)
        for y in G.adj[v]:
            if y in visited:
                continue
            nl = _upd(G, lab, (u, v), y)
            stats['formed'] += 1
            if not feasible(G, nl, tau, beta):
                stats['rejected'] += 1
                continue
            bucket = store.setdefault((v, y), [])
            if any((r[2] and r[1].leq(nl) for r in bucket)):
                stats['discarded'] += 1
                continue
            for r in bucket:
                if r[2] and nl.leq(r[1]):
                    r[2] = False
                    stats['removed'] += 1
            bucket[:] = [r for r in bucket if r[2]]
            nrec = [P + (y,), nl, True]
            bucket.append(nrec)
            queue.append(nrec)
            stats['stored'] += 1
    T = [(r[0], readout(G, r[1], tau)) for (u, v), b in store.items() if v == t for r in b if r[2]]
    stats['labels_final'] = sum((len(b) for b in store.values()))
    return (pareto(T), stats)

def all_simple_paths(G, s, t, limit=None):
    out = []
    stack = [(s, (s,))]
    while stack:
        v, P = stack.pop()
        if v == t:
            out.append(P)
            if limit and len(out) > limit:
                return None
            continue
        for y in G.adj[v]:
            if y not in P:
                stack.append((y, P + (y,)))
    return out

def brute_force(G, s, t, tau, beta=0.0, limit=None):
    paths = all_simple_paths(G, s, t, limit)
    if paths is None:
        return (None, None)
    feas = []
    for P in paths:
        lab = path_label(G, P)
        if feasible(G, lab, tau, beta):
            feas.append((P, readout(G, lab, tau)))
    return (pareto(feas), len(paths))

def vec_set(eff, nd=9):
    return sorted({tuple((round(x, nd) for x in d)) for _, d in eff})

def max_support_fixed_m(G, s, t, tau):
    deg = {e: [PL.from_edge(G.edges[e][j]).sat(tau) for j in range(G.m)] for e in G.edges}
    thetas = [sorted({deg[e][j] for e in G.edges}) for j in range(G.m)]
    best = 0.0
    for th in itertools.product(*thetas):
        val = sum((l * x for l, x in zip(G.lam, th)))
        if val <= best + 1e-15:
            continue
        ok = {e for e in G.edges if all((deg[e][j] >= th[j] - 1e-12 for j in range(G.m)))}
        seen, st = ({s}, [s])
        while st:
            v = st.pop()
            for y in G.adj[v]:
                if y not in seen and frozenset((v, y)) in ok:
                    seen.add(y)
                    st.append(y)
        if t in seen:
            best = val
    return best

def support_bound(G, s, t, tau):
    tot = 0.0
    for j in range(G.m):
        cap = {e: PL.from_edge(G.edges[e][j]).sat(tau) for e in G.edges}
        parent = {v: v for v in G.nodes}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        best = 0.0
        for e in sorted(cap, key=lambda e: -cap[e]):
            u, v = tuple(e)
            parent[find(u)] = find(v)
            if find(s) == find(t):
                best = cap[e]
                break
        tot += G.lam[j] * best
    return tot

def compromise(eff, kappa=0.001, theta=None):
    if not eff:
        return (None, [])
    k = len(eff[0][1])
    lo = [min((d[r] for _, d in eff)) for r in range(k)]
    hi = [max((d[r] for _, d in eff)) for r in range(k)]
    keep = [r for r in range(k) if hi[r] - lo[r] > 1e-12]
    if not keep:
        return (eff[0][0], [(eff[0][0], 0.0)])
    th = theta or [1.0 / len(keep)] * len(keep)
    scores = []
    for P, d in eff:
        z = [(d[r] - lo[r]) / (hi[r] - lo[r]) for r in keep]
        R = max((a * b for a, b in zip(th, z))) + kappa * sum((a * b for a, b in zip(th, z)))
        scores.append((P, R))
    scores.sort(key=lambda x: (x[1], x[0]))
    return (scores[0][0], scores)

class LabelP(Label):

    def leq(self, o):
        if any((a > b + 1e-12 for a, b in zip(self.cwb, o.cwb))):
            return False
        if any((a > b + 1e-12 for a, b in zip(self.pwe, o.pwe))):
            return False
        if any((a > b + 1e-12 for a, b in zip(self.mw, o.mw))):
            return False
        return all((so.leq(ss) for ss, so in zip(self.sig, o.sig)))

def label_search_P(G, s, t, tau, beta=0.0):
    global _upd, readout, initial_label
    old = (_upd, readout, initial_label)

    def init(G):
        return LabelP(tuple((0.0 for _ in range(G.m))), tuple((0.0 for _ in range(G.m))), tuple((0.0 for _ in range(G.m))), tuple((PL.one() for _ in range(G.m))))

    def upd(G, lab, arc, y):
        x = arc[1]
        wn = G.wid(x, y)
        mem = G.mem(x, y)
        cwb = tuple((a + w for a, w in zip(lab.cwb, wn)))
        if arc[0] is None:
            pwe = lab.pwe
        else:
            wo = G.wid(arc[0], x)
            pwe = tuple((p + max(0.0, a - b) for p, a, b in zip(lab.pwe, wn, wo)))
        mw = tuple((max(a, b) for a, b in zip(lab.mw, wn)))
        sig = tuple((s_.meet(PL.from_edge(mem[j])) for j, s_ in enumerate(lab.sig)))
        return LabelP(cwb, pwe, mw, sig)

    def rd(G, lab, tau):
        out = []
        for j in range(G.m):
            out += [lab.cwb[j], lab.pwe[j], lab.mw[j], 1 - lab.sig[j].centre(), 1 - lab.sig[j].sat(tau)]
        return tuple(out)
    g = globals()
    g['_upd'], g['readout'], g['initial_label'] = (upd, rd, init)
    try:
        return label_search(G, s, t, tau, beta)
    finally:
        g['_upd'], g['readout'], g['initial_label'] = old

def readout_P(G, path, tau):
    out = []
    for j in range(G.m):
        cwb = pwe = mw = 0.0
        sig = PL.one()
        prev = None
        for x, y in zip(path, path[1:]):
            w = G.wid(x, y)[j]
            cwb += w
            if prev is not None:
                pwe += max(0.0, w - prev)
            mw = max(mw, w)
            prev = w
            sig = sig.meet(PL.from_edge(G.mem(x, y)[j]))
        out += [cwb, pwe, mw, 1 - sig.centre(), 1 - sig.sat(tau)]
    return tuple(out)
