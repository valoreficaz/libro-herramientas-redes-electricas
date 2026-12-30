% Herramientas para redes eléctricas, código del libro: Red de cinco nudos en MATPOWER
% Se ejecuta desde la raíz del repositorio.
addpath('data');
mpc     = network_5bus();
mpopt   = mpoption('verbose', 1, 'out.all', 0, 'pf.alg', 'NR');
results = runpf(mpc, mpopt);
disp(results.bus(:, 8)');        % tensiones en pu, la primera es la de 20 kV
