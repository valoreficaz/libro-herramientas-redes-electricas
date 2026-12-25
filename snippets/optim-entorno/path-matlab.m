% Herramientas para redes eléctricas, código del libro: Comprobar el path de MATLAB
matlabroot                 % carpeta de la instalación: no se toca
userpath                   % carpeta personal de trabajo
which yalmip -all          % de dónde se carga una función, y si hay duplicados
which runpf -all
path                       % lista completa de carpetas en la ruta de búsqueda

% Añadir las carpetas del repositorio del libro solo para esta sesión
addpath(genpath(fullfile(pwd, 'data')));
addpath(genpath(fullfile(pwd, 'parte2_optimizacion')));

% Volver al path de fábrica si algo se ha estropeado
restoredefaultpath
