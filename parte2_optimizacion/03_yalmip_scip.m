%% OPF DistFlow exacto (no convexo) en YALMIP + SCIP.
%
% Variante que escribe la igualdad |V_i|^2 * l_ij = P_ij^2 + Q_ij^2 sin
% relajar, lo que la convierte en un problema MISOCP/MINLP. Se resuelve
% con SCIP, que admite restricciones cuadraticas no convexas mediante
% reformulacion espacial.
%
% Esta version se incluye con proposito comparativo: la holgura entre la
% relajacion SOCP (script 02) y la formulacion exacta indica si la red
% admite garantia teorica de exactitud.
%
% Requisitos:
%   - YALMIP con interfaz SCIP (OPTI Toolbox o SCIP/SoPlex en path)
%   - SCIP 8.0 o posterior
%
% Uso:
%   >> run('parte2_optimizacion/03_yalmip_scip.m')

clearvars; clc;

S_base = 0.25; V_base_lv = 0.4;
V_min = 0.95; V_max = 1.05;
Z_base = V_base_lv^2 / S_base;
I_base = S_base / (sqrt(3) * V_base_lv);

n_bus = 6; slack = 1;
trafo_r = 0.01; trafo_x = sqrt(0.04^2 - 0.01^2);
r_la56 = 0.642; x_la56 = 0.083; i_max_kA = 0.20;

branches = [...
    1 2 trafo_r        trafo_x        1.2; ...
    2 3 r_la56*0.10/Z_base x_la56*0.10/Z_base i_max_kA/I_base; ...
    3 4 r_la56*0.08/Z_base x_la56*0.08/Z_base i_max_kA/I_base; ...
    4 5 r_la56*0.12/Z_base x_la56*0.12/Z_base i_max_kA/I_base; ...
    5 6 r_la56*0.10/Z_base x_la56*0.10/Z_base i_max_kA/I_base; ...
];
n_br = size(branches, 1);

p_load = [0 0 30 0 25 20] / 1000 / S_base;
q_load = [0 0 10 0  8  6] / 1000 / S_base;
p_pv_avail = [0 0 9.0 108.0 0 0] / 1000 / S_base;
pv_buses = find(p_pv_avail > 0);
bess_bus = 5; bess_pmax = 30 / 1000 / S_base;
alpha = 1.0; beta = 5.0; gamma = 0.05;

v = sdpvar(n_bus, 1); l = sdpvar(n_br, 1);
P = sdpvar(n_br, 1);  Q = sdpvar(n_br, 1);
curt = sdpvar(numel(pv_buses), 1);
pch = sdpvar(1, 1); pdis = sdpvar(1, 1);

constraints = [v >= V_min^2, v <= V_max^2, ...
               l >= 0, l <= branches(:,5).^2, ...
               curt >= 0, pch >= 0, pdis >= 0, ...
               pch <= bess_pmax, pdis <= bess_pmax, ...
               v(slack) == 1.03^2];
for k = 1:numel(pv_buses)
    constraints = [constraints, curt(k) <= p_pv_avail(pv_buses(k))];
end

P_inj_expr = cell(n_bus,1); Q_inj_expr = cell(n_bus,1);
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

% Igualdad exacta (no convexa): v_i * l_ij == P^2 + Q^2
for k = 1:n_br
    i = branches(k, 1);
    constraints = [constraints, v(i) * l(k) == P(k)^2 + Q(k)^2];
end

objective = alpha * (branches(:,3)' * l) + beta * sum(curt) + gamma * (pch + pdis);

options = sdpsettings('solver', 'scip', 'verbose', 0);
sol = optimize(constraints, objective, options);

if sol.problem ~= 0
    fprintf('SCIP no encontro optimo: %s\n', yalmiperror(sol.problem));
    return;
end

fprintf('\nResultado OPF NO CONVEXO con SCIP (YALMIP)\n');
fprintf('--------------------------------------------\n');
bus_names = {'Bus0','Bus1','Bus2','Bus3','Bus4','Bus5'};
for i = 1:n_bus
    fprintf('  %-6s V = %.4f pu\n', bus_names{i}, sqrt(value(v(i))));
end
for k = 1:numel(pv_buses)
    i = pv_buses(k);
    fprintf('  PV en %-6s curtailment = %6.2f kW\n', bus_names{i}, ...
        value(curt(k)) * S_base * 1000);
end
p_bess_kw = (value(pdis) - value(pch)) * S_base * 1000;
fprintf('BESS en %-6s neto = %+6.2f kW\n', bus_names{bess_bus}, p_bess_kw);
fprintf('Perdidas totales: %.2f kW\n', branches(:,3)' * value(l) * S_base * 1000);
fprintf('Valor objetivo: %.6f\n', value(objective));
