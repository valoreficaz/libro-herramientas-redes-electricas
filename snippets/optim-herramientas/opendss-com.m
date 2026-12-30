% Herramientas para redes eléctricas, código del libro: Red de cinco nudos en OpenDSS desde MATLAB
% Solo en Windows, con OpenDSS instalado. Se ejecuta desde la raíz del repositorio.
DSSObj = actxserver('OpenDSSEngine.DSS');
if ~DSSObj.Start(0), error('No se ha podido iniciar OpenDSS.'); end
DSSText = DSSObj.Text;
DSSCircuit = DSSObj.ActiveCircuit;

archivo = fullfile(pwd, 'data', 'network_5bus.dss');
DSSText.Command = ['Redirect "' archivo '"'];    % crea la red y la resuelve
if ~DSSCircuit.Solution.Converged, error('El flujo de cargas no converge.'); end

V = DSSCircuit.AllBusVmagPu;
fprintf('Tensión mínima = %.4f pu, máxima = %.4f pu\n', min(V), max(V));
