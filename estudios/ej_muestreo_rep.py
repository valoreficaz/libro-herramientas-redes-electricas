"""Error de las semanas alternas en 300 años sintéticos, complemento de ej_muestreo.py.

Repite con 300 semillas la construcción de ej_muestreo.py y mide el error real de estimar el
recorte y su incremento con las semanas pares. Capítulo «Diseño de casos de simulación».

Uso, desde la raíz del repositorio:
    python3 estudios/ej_muestreo_rep.py

Solo imprime; no guarda figuras.
"""
import numpy as np
from scipy.signal import lfilter

DIAS = 366
H = DIAS * 24
F0, F1 = 260.0, 340.0               # generación síncrona mínima, sin y con el criterio


def anio(semilla):
    """Error de las semanas pares en un año: (nivel, incremento), en puntos."""
    rng = np.random.default_rng(semilla)
    t = np.arange(H)
    dia, hora = t // 24, t % 24
    doy = dia + 1
    # demanda
    est = 1 + 0.10 * np.cos(2 * np.pi * (doy - 15) / 366) + 0.06 * np.cos(4 * np.pi * (doy - 15) / 366)
    diaria = (0.80 + 0.20 * np.sin(np.pi * np.clip(hora - 6, 0, 16) / 16)
              + 0.08 * np.exp(-((hora - 20) / 2.0) ** 2))
    semana = np.where((dia % 7) >= 5, 0.88, 1.0)
    D = 1000 * est * diaria * semana * (1 + 0.02 * rng.standard_normal(H))
    # solar, con nubosidad diaria AR(1)
    dur = 12 + 2.5 * np.sin(2 * np.pi * (doy - 80) / 366)
    x = (hora + 0.5 - 12) / (dur / 2)
    forma = (np.clip(np.cos(np.pi * x / 2), 0, None)
             * (0.75 + 0.25 * np.sin(2 * np.pi * (doy - 80) / 366)))
    nub = lfilter([1], [1, -0.6], 0.8 * rng.standard_normal(DIAS))
    nub[0] = 0
    solar = 900 * forma * (1 / (1 + np.exp(-(1.2 + nub))))[dia]
    # eólica AR(1) horaria
    z = lfilter([1], [1, -0.97], 0.243 * rng.standard_normal(H))
    media = 0.32 + 0.08 * np.cos(2 * np.pi * (doy - 15) / 366)
    A = solar + 800 * np.clip(media + 0.22 * z, 0, 1)

    c0 = np.maximum(0, A - (D - F0))
    c1 = np.maximum(0, A - (D - F1))
    pares = (dia // 7) % 2 == 0

    def tasas(m):
        nivel = 100 * c0[m].sum() / A[m].sum()
        return nivel, 100 * c1[m].sum() / A[m].sum() - nivel

    L, I = tasas(np.ones(H, bool))
    Lp, Ip = tasas(pares)
    return Lp - L, Ip - I


if __name__ == "__main__":
    e = np.array([anio(s) for s in range(300)])
    print("Error de las semanas pares en 300 años, desviación típica: "
          "nivel %.2f puntos, incremento %.2f puntos" % tuple(e.std(axis=0)))
