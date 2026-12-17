import json, statistics as st
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size': 9, 'font.family': 'serif', 'axes.spines.top': False, 'axes.spines.right': False})
TAUS = ['0.3', '0.4', '0.5', '0.6', '0.7']
MODELS = [('FSG', 'FSG / IVFSG(1)', '#4a6fa5', 'o'), ('FNVFG', 'FNVFG', '#c0504d', 's'), ('IVFSG(0)', 'IVFSG(0)', '#8064a2', '^'), ('IVFSG(0.5)', 'IVFSG(0.5)', '#4f9a6b', 'D')]
fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.85))
for key, lab, col, mk in MODELS:
    eff, miss = ([], [])
    for t in TAUS:
        R = [r for r in json.load(open(f'../results/out_allpairs_tau{t}.json')) if r['feasible']]
        eff.append(100 * sum((r[key].get('efficient', False) for r in R)) / len(R))
        miss.append(100 * sum((not r[key]['found'] for r in R)) / len(R))
    x = [float(t) for t in TAUS]
    ax[0].plot(x, eff, marker=mk, color=col, label=lab, lw=1.2, ms=4)
    ax[1].plot(x, miss, marker=mk, color=col, label=lab, lw=1.2, ms=4)
ax[0].set_xlabel('threshold $\\tau$')
ax[0].set_ylabel('chosen path efficient (%)')
ax[1].set_xlabel('threshold $\\tau$')
ax[1].set_ylabel('acceptable paths missed (%)')
ax[0].set_ylim(0, 102)
ax[1].set_ylim(0, 102)
h, l = ax[0].get_legend_handles_labels()
fig.legend(h, l, loc='upper center', ncol=4, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(rect=(0, 0, 1, 0.9))
fig.savefig('../results/fig_models.pdf')
fig.savefig('../results/fig_models.png', dpi=200)
try:
    S = json.load(open('../results/out_scale.json'))
    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.85))
    cols = {2: '#4a6fa5', 3: '#4f9a6b', 4: '#c0504d'}
    for m in (2, 3, 4):
        ns, tm, lb = ([], [], [])
        for n in (10, 20, 30, 40, 50, 60):
            ok = [r for r in S if r['n'] == n and r['m'] == m and (not r['timeout'])]
            if len(ok) == 10:
                ns.append(n)
                tm.append(st.median((r['time'] for r in ok)))
                lb.append(st.median((r['stored'] for r in ok)))
        ax[0].plot(ns, tm, marker='o', ms=3.5, color=cols[m], label=f'$m={m}$', lw=1.2)
        ax[1].plot(ns, lb, marker='o', ms=3.5, color=cols[m], label=f'$m={m}$', lw=1.2)
    for a in ax:
        a.set_yscale('log')
        a.set_xlabel('number of vertices $n$')
    ax[0].set_ylabel('median run time (s)')
    ax[1].set_ylabel('median labels stored')
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, loc='upper center', ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig('../results/fig_scale.pdf')
    fig.savefig('../results/fig_scale.png', dpi=200)
except FileNotFoundError:
    pass
print('figures written')
