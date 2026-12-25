%% OPF SOCP de DistFlow en YALMIP + Gurobi.
%
% Resuelve el flujo de potencia optimo de la red de cinco nudos del
% libro Stacking en su relajacion conica. La formulacion coincide con
% la implementada en Python (parte2_optimizacion/04_pyomo_gurobi.py)
% para permitir contraste cruzado.
%
% Requisitos:
%   - YALMIP (cualquier release reciente de 2023 o posterior)
%   - Gurobi con licencia academica activa
%
% Uso:
%   >> run('parte2_optimizacion/01_yalmip_gurobi.m')

clearvars; clc;

%% -------------------- Datos numericos de la red -------------------------
% Bases del sistema
S_base = 0.25;        % MVA
V_base_lv = 0.4;      % kV (LV)
V_base_hv = 20.0;     % kV (HV)
V_min = 0.95; V_max = 1.05;
Z_base = V_base_lv^2 / S_base;          % ohm
I_base = S_base / (sqrt(3) * V_base_lv);% kA

% Nudos: 1=slack HV, 2..6=LV
n_bus = 6;
slack = 1;

% Ramas (transformador + 4 lineas)
% formato: [from to r_pu x_pu I_max_pu]
trafo_z = 0.04; trafo_r = 0.01; trafo_x = sqrt(trafo_z^2 - trafo_r^2);

r_la56 = 0.642;   % ohm/km
x_la56 = 0.083;   % ohm/km
i_max_kA = 0.20;

lines_km = [0.10 0.08 0.12 0.10];
branches = [...
    1 2 trafo_r        trafo_x        1.2; ...
    2 3 r_la56*0.10/Z_base x_la56*0.10/Z_base i_max_kA/I_base; ...
    3 4 r_la56*0.08/Z_base x_la56*0.08/Z_base i_max_kA/I_base; ...
    4 5 r_la56*0.12/Z_base x_la56*0.12/Z_base i_max_kA/I_base; ...
    5 6 r_la56*0.10/Z_base x_la56*0.10/Z_base i_max_kA/I_base; ...
];
n_br = size(branches, 1);

% Demanda por nudo (kW, kVAR) -> pu
p_load_kw = zeros(1, n_bus);  q_load_kvar = zeros(1, n_bus);
p_load_kw(3) = 30; q_load_kvar(3) = 10;   % Bus2
p_load_kw(5) = 25; q_load_kvar(5) = 8;    % Bus4
p_load_kw(6) = 20; q_load_kvar(6) = 6;    % Bus5
p_load = p_load_kw / 1000 / S_base;
q_load = q_load_kvar / 1000 / S_base;

% PV disponible (kW) -> pu
p_pv_avail = zeros(1, n_bus);
p_pv_avail(3) = 9.0  / 1000 / S_base;     % Bus2
p_pv_avail(4) = 108.0 / 1000 / S_base;     % Bus3
pv_buses = find(p_pv_avail > 0);

% BESS: en Bus4 (indice 5)
bess_bus = 5;
bess_pmax = 30 / 1000 / S_base;

% Pesos del objetivo
alpha = 1.0; beta = 5.0; gamma = 0.05;

%% -------------------- Variables YALMIP ----------------------------------
v = sdpvar(n_bus, 1);   % tension al cuadrado
l = sdpvar(n_br, 1);    % corriente al cuadrado
P = sdpvar(n_br, 1);    % flujo activo por rama
Q = sdpvar(n_br, 1);    % flujo reactivo por rama

curt = sdpvar(numel(pv_buses), 1);  % curtailment PV
pch  = sdpvar(1, 1);                % BESS carga
pdis = sdpvar(1, 1);                % BESS descarga

%% -------------------- Restricciones -------------------------------------
constraints = [];
constraints = [constraints, ...
    v >= V_min^2, v <= V_max^2, ...
    l >= 0, l <= branches(:,5).^2, ...
    curt >= 0, ...
    pch  >= 0, pch  <= bess_pmax, ...
    pdis >= 0, pdis <= bess_pmax, ...
    v(slack) == 1.03^2, ...
];
for k = 1:numel(pv_buses)
    constraints = [constraints, curt(k) <= p_pv_avail(pv_buses(k))];
end

% Inyeccion neta por nudo
p_inj = -p_load;
q_inj = -q_load;
% Reemplazar inyeccion en nudos con PV/BESS por expresiones simbolicas
% Hacemos un cell array de expresiones para flexibilidad
P_inj_expr = cell(n_bus, 1);
Q_inj_expr = cell(n_bus, 1);
for i = 1:n_bus
    P_inj_expr{i} = -p_load(i);
    Q_inj_expr{i} = -q_load(i);
end
for k = 1:numel(pv_buses)
    i = pv_buses(k);
    P_inj_expr{i} = P_inj_expr{i} + p_pv_avail(i) - curt(k);
end
P_inj_expr{bess_bus} = P_inj_expr{bess_bus} + pdis - pch;

% Mapas de incidencia
incident_out = cell(n_bus, 1);
incident_in  = cell(n_bus, 1);
for i = 1:n_bus
    incident_out{i} = []; incident_in{i} = [];
end
for k = 1:n_br
    incident_out{branches(k,1)}(end+1) = k;
    incident_in{branches(k,2)}(end+1) = k;
end

% Balance de potencia + caida de tension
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

% Cono SOC: 2P^2 + 2Q^2 + (l-v_i)^2 <= (l+v_i)^2  equivalente a
% YALMIP soporta cone() directamente o como QCP convexa:
for k = 1:n_br
    i = branches(k, 1);
    constraints = [constraints, ...
        cone([2*P(k); 2*Q(k); l(k) - v(i)], l(k) + v(i))];
end

%% -------------------- Objetivo ------------------------------------------
obj_loss = branches(:, 3)' * l;        % sum r_pu * l
obj_curt = sum(curt);
obj_bess = pch + pdis;
objective = alpha * obj_loss + beta * obj_curt + gamma * obj_bess;

%% -------------------- Resolver con Gurobi -------------------------------
options = sdpsettings('solver', 'gurobi', 'verbose', 0);
options.gurobi.NonConvex = 0;
options.gurobi.QCPDual = 1;
sol = optimize(constraints, objective, options);

if sol.problem ~= 0
    fprintf('Gurobi no encontro optimo: %s\n', yalmiperror(sol.problem));
    return;
end

%% -------------------- Reporte -------------------------------------------
fprintf('\nResultado OPF SOCP DistFlow con Gurobi (YALMIP)\n');
fprintf('------------------------------------------------\n');
bus_names = {'Bus0', 'Bus1', 'Bus2', 'Bus3', 'Bus4', 'Bus5'};
fprintf('Tensiones por nudo:\n');
for i = 1:n_bus
    fprintf('  %-6s V = %.4f pu\n', bus_names{i}, sqrt(value(v(i))));
end
fprintf('\nCurtailment PV:\n');
for k = 1:numel(pv_buses)
    i = pv_buses(k);
    fprintf('  PV en %-6s curtailment = %6.2f kW\n', bus_names{i}, ...
        value(curt(k)) * S_base * 1000);
end
fprintf('\nBESS:\n');
p_bess_kw = (value(pdis) - value(pch)) * S_base * 1000;
if p_bess_kw >= 0
    fprintf('  BESS en %-6s inyecta %6.2f kW\n', bus_names{bess_bus}, p_bess_kw);
else
    fprintf('  BESS en %-6s absorbe %6.2f kW\n', bus_names{bess_bus}, -p_bess_kw);
end
losses_kw = branches(:, 3)' * value(l) * S_base * 1000;
fprintf('\nPerdidas totales: %.2f kW\n', losses_kw);
fprintf('\nValor objetivo: %.6f (pu)\n', value(objective));
