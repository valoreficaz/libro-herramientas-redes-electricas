%% Flujo de potencia de la red de cinco nudos con MATPOWER.
%
% Este script carga la red de prueba desde data/network_5bus.m, resuelve
% un flujo de potencia AC y vuelca los resultados en consola y en
% ../figs/p1_matpower.csv.
%
% Requisitos:
%   - MATPOWER 7.1 o superior instalado y en el path.
%
% Uso desde el prompt MATLAB:
%   >> run('parte1_simulacion/03_matpower_powerflow.m')

clearvars; clc;

% Anadir data/ al path
this_dir = fileparts(mfilename('fullpath'));
addpath(fullfile(this_dir, '..', 'data'));

% Cargar caso
mpc = network_5bus();

% Opciones de MATPOWER: Newton, sin verbose extenso
mpopt = mpoption('verbose', 1, 'out.all', 0, 'pf.alg', 'NR');

% Resolver flujo de potencia
results = runpf(mpc, mpopt);

if ~results.success
    error('MATPOWER no convergio.');
end

% --- Resultados de nudos ---
bus_table = table( ...
    (1:size(results.bus,1))', ...
    results.bus(:, 8), ...                          % Vm en pu
    results.bus(:, 9), ...                          % Va en grados
    results.bus(:, 3), ...                          % Pd en MW
    results.bus(:, 4), ...                          % Qd en MVAR
    'VariableNames', {'bus', 'V_pu', 'ang_deg', 'Pd_MW', 'Qd_MVAR'} ...
);

fprintf('\nResultado MATPOWER\n');
fprintf('------------------\n');
fprintf('Tensiones por nudo (escenario nominal mediodia):\n');
disp(bus_table);

% --- Resultados de ramas ---
branch_table = table( ...
    results.branch(:, 1), results.branch(:, 2), ...
    results.branch(:, 14), results.branch(:, 15), ...
    'VariableNames', {'from', 'to', 'P_from_MW', 'Q_from_MVAR'} ...
);

fprintf('Flujos por rama:\n');
disp(branch_table);

% --- Perdidas totales ---
P_loss_total_kW = sum(real(get_losses(results))) * 1000;
fprintf('Perdidas totales: %.2f kW\n', P_loss_total_kW);

% --- Volcar a CSV ---
outdir = fullfile(this_dir, '..', 'figs');
if ~exist(outdir, 'dir'); mkdir(outdir); end
writetable(bus_table, fullfile(outdir, 'p1_matpower_bus.csv'));
writetable(branch_table, fullfile(outdir, 'p1_matpower_line.csv'));
fprintf('Resultados volcados en %s\n', outdir);
