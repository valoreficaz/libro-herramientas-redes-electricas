# Herramientas para redes eléctricas, código del libro: Simulación transitoria del sistema de dos áreas con ANDES
import andes

andes.config_logger(stream_level=40)            # solo errores
ss = andes.run(andes.get_case("kundur/kundur_full.xlsx"),
               default_config=True, no_output=True)
print(ss.Toggle.as_df())                         # evento: Line_8 sale a los 2 s
ss.TDS.config.tf = 10                            # duracion de la simulacion, s
ss.TDS.run()

w = ss.dae.ts.x[:, ss.GENROU.omega.a]            # velocidad de los 4 generadores, pu
print(w.max(axis=0).round(4), w[-1].round(4))
