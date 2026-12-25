% Herramientas para redes eléctricas, código del libro: Resolución del caso 5-bus en MATPOWER (extracto)
addpath(fullfile(this_dir, '..', 'data'));
mpc     = network_5bus();
mpopt   = mpoption('verbose', 1, 'out.all', 0, 'pf.alg', 'NR');
results = runpf(mpc, mpopt);
