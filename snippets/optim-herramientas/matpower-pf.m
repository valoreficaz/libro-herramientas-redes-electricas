% Herramientas para redes eléctricas, código del libro: Flujo de potencia AC en el caso IEEE 30-bus con MATPOWER
mpc = loadcase('case30');
results = runpf(mpc);
fprintf('Perdidas totales activas = %.4f MW\n', sum(real(get_losses(results))));
