import pypsa, logging
logging.disable(logging.WARNING)
D = '../data/scigrid/'
n = pypsa.Network()
n.import_from_csv_folder(D)
n.lines.s_max_pu = 0.7
n.lines.loc[['316', '527', '602'], 's_nom'] = 1715
print(n.optimize(solver_name='highs'))
n.lines_t.p0.to_csv(D + 'lines_p0.csv')
n.transformers_t.p0.to_csv(D + 'trafos_p0.csv')
