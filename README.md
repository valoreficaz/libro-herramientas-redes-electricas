# Herramientas para redes eléctricas: código y datos del libro

<table>
  <tr>
    <td width="190" align="center">
      <a href="https://valoreficaz.com/stacking/"><img src=".github/cubierta.webp" width="160" alt="Cubierta del libro Herramientas para redes eléctricas"></a>
    </td>
    <td>
      <h3><a href="https://valoreficaz.com/stacking/">Herramientas para redes eléctricas</a></h3>
      <p><em>Simulación, optimización y aprendizaje por refuerzo seguro</em><br>Narciso Moreno Alfonso</p>
      <p>Este repositorio contiene el código del libro. En su ficha están las ediciones y el índice. Cada caja de código del libro da la ruta de su archivo dentro del repositorio.</p>
      <p><a href="https://valoreficaz.com/stacking/"><img src="https://img.shields.io/badge/Ficha%20del%20libro-valoreficaz.com%2Fstacking-7a0c0c?style=for-the-badge" alt="Ficha del libro en valoreficaz.com/stacking"></a></p>
    </td>
  </tr>
</table>

[![License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE-CODE)
[![License: CC BY 4.0](https://img.shields.io/badge/Docs%20License-CC%20BY%204.0-lightgrey.svg)](LICENSE-DOCS)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25642337.svg)](https://doi.org/10.5281/zenodo.25642337)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org)

Repositorio de código y datos que acompaña al libro [**Herramientas para
redes eléctricas: simulación, optimización y aprendizaje por refuerzo
seguro**](https://valoreficaz.com/stacking/).

Todos los programas trabajan sobre las dos redes de ejemplo del libro:
un alimentador radial de baja tensión de cinco nudos con alta
penetración fotovoltaica y una batería comunitaria, y un alimentador de
media tensión de cuatro nudos. Los datos de cada red están en un único
archivo de Python. La red de baja tensión tiene además versiones para
OpenDSS y MATPOWER, traducidas a mano, y `04_comparativa.py` comprueba
que las tres herramientas dan las mismas tensiones.

## Cómo usar este repositorio

El lector con prisa que quiera ver un resultado en quince minutos puede
seguir solo los tres primeros pasos de la
[lista de reproducibilidad](REPRODUCIBILITY.md). Para reproducir todo el
libro hay que seguirla entera, lo que lleva unas horas, casi todas de
entrenamiento de los agentes.

```bash
git clone https://github.com/valoreficaz/libro-herramientas-redes-electricas.git
cd libro-herramientas-redes-electricas
conda env create -f environment.yml
conda activate stack-libro
python3 verify_install.py
python3 parte1_simulacion/01_pandapower_powerflow.py
```

En Windows, con el entorno activado, se escribe `python` en lugar de
`python3`.

Los programas de Python funcionan con los solvers libres HiGHS, Clarabel
e Ipopt, que instala el entorno. Gurobi y Mosek son opcionales y solo los
necesitan los ejemplos que comparan solvers comerciales. SCIP lo usa un
único ejemplo de MATLAB. La guía de instalación está en
[`install_guide.md`](install_guide.md).

## Estructura y relación con el libro

```text
.
├── data/                        Redes de ejemplo y perfiles
│   ├── network_5bus.py          Alimentador de BT de cinco nudos (fuente de verdad)
│   ├── network_5bus.dss         Versión OpenDSS de la misma red
│   ├── network_5bus.m           Versión MATPOWER de la misma red
│   ├── feeder_mt4.py            Alimentador de MT de cuatro nudos
│   └── profiles_24h.csv         Perfiles horarios de FV y demanda
├── parte1_simulacion/           Flujo de cargas con tres herramientas
├── parte2_optimizacion/         OPF DistFlow cónico y problemas lineales
├── estudios/                    Muestreo, cobertura, varios objetivos y figuras
├── parte3_safedrl/              Aprendizaje por refuerzo seguro
│   ├── introduccion/            Ejemplos de iniciación
│   ├── env/                     Entorno Gymnasium del alimentador
│   ├── safety/                  Sensibilidades y capa de proyección
│   └── agents/                  PPO y PPO con capa de seguridad
├── snippets/                    Códigos numerados del libro, uno por archivo,
│                                agrupados en carpetas por tema
├── figs/                        Salidas gráficas de los programas
├── environment.yml              Entorno conda completo
├── requirements.txt             Equivalente pip
├── verify_install.py            Verificación de la instalación
├── install_guide.md             Guía de instalación detallada
├── REPRODUCIBILITY.md           Lista de reproducibilidad
├── CHANGELOG.md                 Historial de versiones
├── CITATION.cff                 Datos de citación
├── LICENSE.md                   Resumen de licencias
├── LICENSE-CODE                 MIT para todo el código
└── LICENSE-DOCS                 CC BY 4.0 para la documentación
```

Las carpetas se corresponden con las partes del libro así:

| Carpeta | Parte del libro | Herramientas |
|---|---|---|
| `parte1_simulacion` | II, Modelar y simular la red | pandapower, OpenDSS, MATPOWER |
| `parte2_optimizacion` | III, Optimizar la operación y la planificación | YALMIP, Pyomo, CVXPY con HiGHS, Clarabel, Ipopt, SCIP, Gurobi y Mosek |
| `estudios` | IV, Diseño de casos y análisis de resultados | NumPy, SciPy, Matplotlib |
| `parte3_safedrl` | VI, Aprendizaje por refuerzo seguro | Gymnasium, Stable-Baselines3, CVXPY, cvxpylayers |

El problema que recorre las tres carpetas es el del alimentador de baja
tensión: sin ninguna acción, la tensión supera 1,05 pu a mediodía por la
producción fotovoltaica y baja de 0,95 pu en la punta de la tarde. La
primera carpeta lo diagnostica, la segunda calcula la operación óptima
de la batería y del recorte con información perfecta, y la tercera
entrena un agente que decide hora a hora con una capa de seguridad.

## Licencias

El repositorio adopta una doble licencia para reflejar la naturaleza
distinta de sus contenidos. Todo el código fuente (`.py`, `.m`,
`.dss`, `.yml`) se distribuye bajo licencia [MIT](LICENSE-CODE), que
permite uso comercial, modificación y redistribución manteniendo la
atribución. Toda la documentación (`README.md`, `install_guide.md`,
guías de cada parte y demás archivos Markdown) se distribuye bajo
[Creative Commons Attribution 4.0](LICENSE-DOCS), que permite copia,
adaptación y traducción manteniendo la atribución. El resumen
completo está en [`LICENSE.md`](LICENSE.md).

## Cómo citar este material

Si este repositorio te resulta útil en investigación o en docencia, te
agradeceré que lo cites. La forma recomendada está en
[`CITATION.cff`](CITATION.cff), que GitHub muestra en el botón **Cite
this repository**. El DOI de Zenodo que aparece arriba corresponde a
todas las versiones.

Cita en formato BibTeX:

```bibtex
@misc{moreno2026herramientas_codigo,
  author       = {Moreno Alfonso, Narciso},
  title        = {Herramientas para redes eléctricas: código y datos
                  del libro},
  year         = {2026},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25642337},
  howpublished = {\url{https://github.com/valoreficaz/libro-herramientas-redes-electricas}},
  note         = {Versión 0.2.0}
}
```

Si lo que utilizas es el texto del libro, cita el libro, que tiene su
propio DOI: [10.5281/zenodo.25641196](https://doi.org/10.5281/zenodo.25641196).

## Licencias de los solvers

Ningún programa necesita licencias comerciales para ejecutarse. Los
ejemplos de `parte2_optimizacion` que llevan Gurobi o Mosek en el nombre
sirven para compararlos con los libres y se pueden saltar. La capa de
seguridad de `parte3_safedrl` resuelve su programa cuadrático con
Clarabel, que CVXPY instala consigo.

## Convenciones

Todo el código está escrito en español en lo referente a comentarios y
a nombres de variables propias, conservando los nombres en inglés que
vienen impuestos por las API de las librerías. Las salidas numéricas
usan el separador decimal anglosajón porque es lo que admiten los
formatos JSON, CSV y los logs de los solvers; los textos del libro
reformulan los resultados con coma decimal según convención
española.

## Contribuir

Las contribuciones externas son bienvenidas siempre que respeten la
naturaleza de material docente y científico del proyecto. La guía
para abrir issues y pull requests está en
[`CONTRIBUTING.md`](CONTRIBUTING.md).

## Contacto

Narciso Moreno Alfonso. Formulario de contacto en
[www.valoreficaz.com](https://www.valoreficaz.com).
Para preguntas técnicas sobre el material, abrir un issue en este
repositorio es la vía preferida.
