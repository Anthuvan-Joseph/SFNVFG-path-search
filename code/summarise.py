import json, sys, statistics as st
tau = sys.argv[1] if len(sys.argv) > 1 else '0.5'
R = json.load(open(f'../results/out_allpairs_tau{tau}.json'))
F = [r for r in R if r['feasible']]
print('pairs', len(R), 'feasible', len(F))
E = [r['E'] for r in F]
EP = [r['EP'] for r in F]
print('|E| mean %.2f median %s max %d; |EP| mean %.2f max %d' % (st.mean(E), st.median(E), max(E), st.mean(EP), max(EP)))
print('pairs with |E|>1:', sum((e > 1 for e in E)))
T = [r['time'] for r in R]
print('time mean %.4f max %.4f s; labels mean %.0f max %d' % (st.mean(T), max(T), st.mean([r['labels'] for r in R]), max((r['labels'] for r in R))))
gap = [r['gap'] for r in F]
print('gap>0 pairs', sum((g > 1e-09 for g in gap)), 'max gap %.3f' % max(gap))
for m in ['FSG', 'FNVFG', 'IVFSG(0)', 'IVFSG(0.5)', 'IVFSG(1)']:
    found = [r[m] for r in F if r[m]['found']]
    nf = len(F) - len(found)
    same = sum((x['same'] for x in found))
    eff = sum((x['efficient'] for x in found))
    infeas = sum((x['true_S'] <= 1e-12 for x in found))
    over = [x['claimed_S'] - x['true_S'] for x in found]
    print(f'{m:11s} no path {nf:4d} | same as SFNVFG {same / len(F):.3f} | chosen path SFNVFG-efficient {eff / len(F):.3f} | truly infeasible {infeas} | support claimed-true: mean {st.mean(over):+.3f} max {max(over):+.3f} min {min(over):+.3f}')
nofeas = [r for r in R if not r['feasible']]
print('truly infeasible pairs', len(nofeas))
