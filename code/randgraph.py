import random
from sfnvfg import SFNVFG

def random_tfn(rng, crisp_prob=0.0):
    x = sorted((rng.random() for _ in range(3)))
    if rng.random() < crisp_prob:
        x = [x[1]] * 3
    a, m, b = x
    return ((a, m), (b, m))

def random_graph(n, avg_deg, m, seed, crisp_prob=0.0):
    rng = random.Random(seed)
    nodes = list(range(n))
    E = set()
    order = nodes[:]
    rng.shuffle(order)
    for i in range(1, n):
        u, v = (order[i], order[rng.randrange(i)])
        E.add(frozenset((u, v)))
    target = int(round(avg_deg * n / 2))
    while len(E) < target:
        u, v = rng.sample(nodes, 2)
        E.add(frozenset((u, v)))
    edges = {e: [random_tfn(rng, crisp_prob) for _ in range(m)] for e in E}
    lam = [1.0 / m] * m
    return SFNVFG(nodes, edges, lam)

def realistic_tfn(rng):
    m = rng.uniform(0.4, 1.0)
    a = max(0.0, m - rng.uniform(0.0, 0.3))
    b = min(1.0, m + rng.uniform(0.0, 0.3))
    return ((a, m), (b, m))

def random_graph2(n, avg_deg, m, seed):
    rng = random.Random(seed)
    nodes = list(range(n))
    E = set()
    order = nodes[:]
    rng.shuffle(order)
    for i in range(1, n):
        E.add(frozenset((order[i], order[rng.randrange(i)])))
    while len(E) < int(round(avg_deg * n / 2)):
        u, v = rng.sample(nodes, 2)
        E.add(frozenset((u, v)))
    edges = {e: [realistic_tfn(rng) for _ in range(m)] for e in E}
    return SFNVFG(nodes, edges, [1.0 / m] * m)
