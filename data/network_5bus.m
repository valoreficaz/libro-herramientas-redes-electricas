function mpc = network_5bus
%NETWORK_5BUS Red de prueba de cinco nudos del libro en formato MATPOWER.
%
%   Traduccion fiel del modelo Python en network_5bus.py.
%   La red se trata como equivalente monofasico balanceado para que MATPOWER
%   pueda resolverla. La red es equilibrada, de modo que las tensiones
%   coinciden con las de pandapower y OpenDSS. El transformador no lleva
%   rama de vacio: faltan sus perdidas en el hierro, unos 0,6 kW.

%% MATPOWER Case Format : Version 2
mpc.version = '2';

%% Frecuencia y base de potencia
mpc.baseMVA = 0.25;

%% Datos de nudos
% bus_i  type  Pd     Qd    Gs Bs area Vm    Va  baseKV  zone Vmax Vmin
mpc.bus = [
    1   3   0.000  0.000   0  0   1  1.03   0    20.0    1   1.10  0.90;
    2   1   0.000  0.000   0  0   1  1.00   0     0.4    1   1.05  0.95;
    3   1   0.030  0.010   0  0   1  1.00   0     0.4    1   1.05  0.95;
    4   1   0.000  0.000   0  0   1  1.00   0     0.4    1   1.05  0.95;
    5   1   0.025  0.008   0  0   1  1.00   0     0.4    1   1.05  0.95;
    6   1   0.020  0.006   0  0   1  1.00   0     0.4    1   1.05  0.95;
];

%% Datos de generadores
% Modelamos el slack en bus 1 y los PV como generadores P-Q con limites
% bus  Pg     Qg     Qmax   Qmin   Vg    mBase  status Pmax    Pmin
mpc.gen = [
    1   0.00   0.00   100   -100  1.03   100      1    100    -100;
    3   0.009  0.000  0.005 -0.005 1.00   0.25     1    0.010  0.000;
    4   0.108  0.000  0.060 -0.060 1.00   0.25     1    0.120  0.000;
];

%% Datos de ramas
% fbus tbus r       x       b       rateA rateB rateC ratio angle status
% Transformador 1-2: impedancia equivalente desde porcentaje en base 250 kVA
% La columna ratio es la toma en por unidad. Con 0 el transformador esta en su
% toma nominal; no se escribe la relacion de tensiones en kV.
% Lineas: impedancia en p.u. con baseV de 0.4 kV y baseMVA de 0.25
% Z_base = (0.4^2) / 0.25 = 0.64 Ohm
% Cada tramo: r = R/Z_base, x = X/Z_base
% L12 (0.10 km): R = 0.0642  X = 0.0083  --> r = 0.1003  x = 0.01297
% L23 (0.08 km): R = 0.05136 X = 0.00664 --> r = 0.0803  x = 0.01038
% L34 (0.12 km): R = 0.07704 X = 0.00996 --> r = 0.1204  x = 0.01556
% L45 (0.10 km): R = 0.0642  X = 0.0083  --> r = 0.1003  x = 0.01297
mpc.branch = [
    1  2  0.0100  0.0400  0  0.250  0.250  0.250    0    0  1  -360  360;
    2  3  0.1003  0.0130  0  0.140  0.140  0.140    0    0  1  -360  360;
    3  4  0.0803  0.0104  0  0.140  0.140  0.140    0    0  1  -360  360;
    4  5  0.1204  0.0156  0  0.140  0.140  0.140    0    0  1  -360  360;
    5  6  0.1003  0.0130  0  0.140  0.140  0.140    0    0  1  -360  360;
];

%% Coste de generacion para OPF
%   1     startup shutdown n   c2     c1     c0
mpc.gencost = [
    2   0   0   3   0.00   1.00   0;
    2   0   0   3   0.00   0.05   0;
    2   0   0   3   0.00   0.05   0;
];
end
