# Herramientas para redes eléctricas, código del libro: Producción anual con cielo despejado con pvlib
import pandas as pd
from pvlib.location import Location
from pvlib.pvsystem import PVSystem
from pvlib.modelchain import ModelChain
from pvlib.temperature import TEMPERATURE_MODEL_PARAMETERS

sitio = Location(37.39, -5.98, tz="Europe/Madrid", altitude=10)
horas = pd.date_range("2025-01-01", "2025-12-31 23:00", freq="h", tz=sitio.tz)
clima = sitio.get_clearsky(horas, model="ineichen").assign(temp_air=20.0,
                                                           wind_speed=2.0)
sistema = PVSystem(
    surface_tilt=30, surface_azimuth=180,
    module_parameters={"pdc0": 100e3, "gamma_pdc": -0.004},    # 100 kWp, -0,4 %/K
    inverter_parameters={"pdc0": 100e3 / 0.96, "eta_inv_nom": 0.96},
    temperature_model_parameters=
        TEMPERATURE_MODEL_PARAMETERS["sapm"]["open_rack_glass_glass"])
mc = ModelChain(sistema, sitio, aoi_model="physical", spectral_model="no_loss")
mc.run_model(clima)
e_kwh = mc.results.ac.clip(lower=0).sum() / 1e3
print(f"{e_kwh:,.0f} kWh al ano, {e_kwh / 100:.0f} kWh/kWp")
