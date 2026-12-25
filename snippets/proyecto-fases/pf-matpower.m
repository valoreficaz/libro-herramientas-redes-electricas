% Herramientas para redes eléctricas, código del libro: Flujo de cargas con MATPOWER
function [v, per] = resolver_mp(fd, p2, p3, q3)
% Demanda en pu; potencias en kW y kvar. q3 < 0 absorbe reactiva.
mpc = network_5bus;
mpc.bus(:, 3:4) = fd*mpc.bus(:, 3:4);      % Pd y Qd
mpc.gen(2, 2:3) = [p2, 0]/1e3;             % planta del nudo 2
mpc.gen(3, 2:3) = [p3, q3]/1e3;            % planta del nudo 3
r = runpf(mpc, mpoption('verbose', 0, 'out.all', 0));
if ~r.success, error('El flujo de cargas no converge.'); end
v = r.bus(:, 8);
per = 1e3*sum(r.branch(:, 14) + r.branch(:, 16));
end
