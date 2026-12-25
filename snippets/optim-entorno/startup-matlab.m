% Herramientas para redes eléctricas, código del libro: Fichero startup.m en la carpeta userpath
% MATLAB lo ejecuta al arrancar. Añade las toolboxes de terceros sin
% tocar el path de la instalación.
terceros = fullfile(userpath, 'toolboxes');
addpath(genpath(fullfile(terceros, 'YALMIP')));
addpath(fullfile(terceros, 'matpower'));
install_matpower(1, 0, 0);     % añade sus carpetas solo para esta sesión
% Mosek, si está instalado, con la versión que corresponda:
% addpath(fullfile(getenv('HOME'), 'mosek', '11.0', 'toolbox', 'r2017aom'));

% Python del entorno conda del libro, para llamarlo desde MATLAB
% pyenv(Version="C:\Users\<usuario>\miniconda3\envs\stack-libro\python.exe", ...
%       ExecutionMode="OutOfProcess");
