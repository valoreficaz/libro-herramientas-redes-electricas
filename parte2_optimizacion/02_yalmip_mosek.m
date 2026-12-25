%% OPF SOCP de DistFlow en YALMIP + Mosek.
%
% Variante del script 01 que cambia unicamente el solver llamado por
% YALMIP. La formulacion del modelo es identica, lo que permite
% contrastar tiempos y holguras numericas entre Gurobi y Mosek bajo
% un mismo problema.
%
% Requisitos:
%   - YALMIP
%   - Mosek 10 o posterior con licencia academica activa
%
% Uso:
%   >> run('parte2_optimizacion/02_yalmip_mosek.m')

clearvars; clc;

% Cargar el modelo: el script anterior se ejecuta solo para construir las
% variables y restricciones. Aqui replicamos las primeras secciones para
% mantener el archivo autosuficiente.

%% -------------------- Datos numericos de la red -------------------------
S_base = 0.25; V_base_lv = 0.4;
V_min = 0.95; V_max = 1.05;
Z_base = V_base_lv^2 / S_base;
I_base = S_base / (sqrt(3) * V_base_lv);

n_bus = 6; slack = 1;
trafo_z = 0.04; trafo_r = 0.01; trafo_x = sqrt(trafo_z^2 - trafo_r^2);
r_la56 = 0.642; x_la56 = 0.083; i_max_kA = 0.20;

branches = [...
    1 2 trafo_r        trafo_x        1.2; ...
    2 3 r_la56*0.10/Z_base x_la56*0.10/Z_base i_max_kA/I_base; ...
    3 4 r_la56*0.08/Z_base x_la56*0.08/Z_base i_max_kA/I_base; ...
    4 5 r_la56*0.12/Z_base x_la56*0.12/Z_base i_max_kA/I_base; ...
    5 6 r_la56*0.10/Z_base x_la56*0.10/Z_base i_max_kA/I_base; ...
];
n_br = size(branches, 1);

p_load_kw = zeros(1, n_bus);  q_load_kvar = zeros(1, n_bus);
p_load_kw(3) = 30; q_load_kvar(3) = 10;
p_load_kw(5) = 25; q_load_kvar(5) = 8;
p_load_kw(6) = 20; q_load_kvar(6) = 6;
p_load = p_load_kw / 1000 / S_base;
q_load = q_load_kvar / 1000 / S_base;

p_pv_avail = zeros(1, n_bus);
p_pv_avail(3) = 9.0  / 1000 / S_base;
p_pv_avail(4) = 108.0 / 1000 / S_base;
pv_buses = find(p_pv_avail > 0);
bess_bus = 5;
bess_pmax = 30 / 1000 / S_base;
alpha = 1.0; beta = 5.0; gamma = 0.05;

%% -------------------- Modelo YALMIP -------------------------------------
v = sdpvar(n_bus, 1); l = sdpvar(n_br, 1);
P = sdpvar(n_br, 1);  Q = sdpvar(n_br, 1);
curt = sdpvar(numel(pv_buses), 1);
pch  = sdpvar(1, 1);  pdis = sdpvar(1, 1);

constraints = [v >= V_min^2, v <= V_max^2, ...
               l >= 0, l <= branches(:,5).^2, ...
               curt >= 0, ...
               pch >= 0, pch <= bess_pmax, ...
               pdis >= 0, pdis <= bess_pmax, ...
               v(slack) == 1.03^2];
for k = 1:numel(pv_buses)
    constraints = [constraints, curt(k) <= p_pv_avail(pv_buses(k))];
end

P_inj_expr = cell(n_bus, 1); Q_inj_expr = cell(n_bus, 1);
for i = 1:n_bus
    P_inj_expr{i} = -p_load(i);
    Q_inj_expr{i} = -q_load(i);
end
for k = 1:numel(pv_buses)
    i = pv_buses(k);
    P_inj_expr{i} = P_inj_expr{i} + p_pv_avail(i) - curt(k);
end
P_inj_expr{bess_bus} = P_inj_expr{bess_bus} + pdis - pch;

incident_out = cell(n_bus, 1); incident_in = cell(n_bus, 1);
for i = 1:n_bus, incident_out{i} = []; incident_in{i} = []; end
for k = 1:n_br
    incident_out{branches(k,1)}(end+1) = k;
    incident_in{branches(k,2)}(end+1) = k;
end

for i = 1:n_bus
    if i == slack, continue; end
    P_out = sum(P(incident_out{i}));
    P_in  = sum(P(incident_in{i}) - branches(incident_in{i}, 3) .* l(incident_in{i}));
    Q_out = sum(Q(incident_out{i}));
    Q_in  = sum(Q(incident_in{i}) - branches(incident_in{i}, 4) .* l(incident_in{i}));
    constraints = [constraints, ...
        P_in - P_out == -P_inj_expr{i}, ...
        Q_in - Q_out == -Q_inj_expr{i}];
end
for k = 1:n_br
    i = branches(k, 1); j = branches(k, 2);
    r = branches(k, 3); x = branches(k, 4);
    constraints = [constraints, ...
        v(j) == v(i) - 2*(r*P(k) + x*Q(k)) + (r^2 + x^2) * l(k)];
end
for k = 1:n_br
    i = branches(k, 1);
    constraints = [constraints, ...
        cone([2*P(k); 2*Q(k); l(k) - v(i)], l(k) + v(i))];
end

objective = alpha * (branches(:,3)' * l) + beta * sum(curt) + gamma * (pch + pdis);

%% -------------------- Resolver con Mosek --------------------------------
options = sdpsettings('solver', 'mosek', 'verbose', 0);
sol = optimize(constraints, objective, options);

if sol.problem ~= 0
    fprintf('Mosek no encontro optimo: %s\n', yalmiperror(sol.problem));
    return;
end

fprintf('\nResultado OPF SOCP DistFlow con Mosek (YALMIP)\n');
fprintf('-----------------------------------------------\n');
bus_names = {'Bus0','Bus1','Bus2','Bus3','Bus4','Bus5'};
for i = 1:n_bus
    fprintf('  %-6s V = %.4f pu\n', bus_names{i}, sqrt(value(v(i))));
end
fprintf('\nCurtailment PV:\n');
for k = 1:numel(pv_buses)
    i = pv_buses(k);
    fprintf('  PV en %-6s curtailment = %6.2f kW\n', bus_names{i}, ...
        value(curt(k)) * S_base * 1000);
end
p_bess_kw = (value(pdis) - value(pch)) * S_base * 1000;
fprintf('\nBESS en %-6s neto = %+6.2f kW (positivo: inyecta)\n', ...
    bus_names{bess_bus}, p_bess_kw);
fprintf('\nPerdidas totales: %.2f kW\n', branches(:,3)' * value(l) * S_base * 1000);
fprintf('Valor objetivo: %.6f\n', value(objective));
