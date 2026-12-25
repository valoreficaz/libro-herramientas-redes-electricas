% Herramientas para redes eléctricas, código del libro: Uso del servidor COM de OpenDSS desde MATLAB
DSSObj = actxserver('OpenDSSEngine.DSS');
DSSObj.Start(0);
DSSText = DSSObj.Text;
DSSCircuit = DSSObj.ActiveCircuit;

DSSText.Command = 'Redirect "data/raw/cigre_lv/Master.dss"';
DSSText.Command = 'Solve';

V = DSSCircuit.AllBusVmagPu;
fprintf('Tension minima = %.3f p.u., maxima = %.3f p.u.\n', min(V), max(V));
