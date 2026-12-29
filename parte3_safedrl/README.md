# Aprendizaje por refuerzo seguro

Corresponde a la parte VI del libro, Aprendizaje por refuerzo seguro.

Esta carpeta lleva el alimentador de baja tensión de cinco nudos a la
operación hora a hora. Los perfiles de producción fotovoltaica y de
demanda cambian a lo largo del día con incertidumbre, y un agente decide
en cada hora cuánta potencia carga o descarga la batería y qué fracción
recorta de cada planta fotovoltaica, con el objetivo de mantener las
tensiones entre 0,95 y 1,05 pu.

## Ejemplos de iniciación

La carpeta `introduccion/` contiene los programas cortos de los
primeros capítulos de la parte: iteración de valor sobre una batería de
juguete, un entorno de Gymnasium con una batería en un nudo, el agente
PPO que lo resuelve, el método lagrangiano con un solo parámetro y una
proyección derivable con cvxpylayers.

## El caso de estudio

El entorno `FiveBusCurtailmentEnv` cumple la API de Gymnasium. Cada paso
es una hora y cada episodio, un día. Las condiciones de cada hora,
demanda y producción disponible, se fijan al empezar la hora y forman
parte de la observación, junto con las tensiones del paso anterior y el
estado de carga de la batería. El entorno entrega la observación ya
normalizada, con las potencias en pu. La acción tiene tres componentes: la
potencia de la batería en [-1, 1] y la fracción recortada de cada planta
fotovoltaica en [0, 1].

La capa de seguridad sigue el capítulo de aprendizaje por refuerzo
seguro. Antes de cada paso resuelve la red de la hora con la acción de
referencia, batería parada y ningún recorte, calcula la matriz de
sensibilidades de la tensión en ese punto y proyecta la acción del
agente sobre el conjunto de acciones cuyas tensiones predichas quedan en
la banda. Después del paso compara la tensión predicha con la calculada
por el flujo de cargas completo.

## Estructura

```
parte3_safedrl/
├── introduccion/                   Ejemplos de iniciación
├── env/
│   └── env_5bus_curtailment.py     Entorno Gymnasium con pandapower
├── safety/
│   ├── sensibilidades.py           Matriz de sensibilidades: diferencias
│   │                               finitas, jacobiano y forma aproximada
│   └── proyeccion.py               Capa de proyección (CVXPY y Clarabel)
├── agents/
│   ├── ppo_baseline.py             PPO sin capa de seguridad
│   └── safe_ppo_projection.py      PPO con la capa en un envoltorio
├── train.py                        Punto de entrada para entrenar
├── evaluate.py                     Comparación de los agentes entrenados
└── runs/                           Modelos y registros (se crea al entrenar)
```

## Orden de ejecución

```bash
# Tabla de sensibilidades del libro y comprobación del jacobiano
python3 parte3_safedrl/safety/sensibilidades.py

# La capa aplicada a las 13 h y a las 20 h del caso de estudio
python3 parte3_safedrl/safety/proyeccion.py

# Entrenar los dos agentes
python3 parte3_safedrl/train.py --agent ppo --steps 200000
python3 parte3_safedrl/train.py --agent safe_ppo --steps 200000

# Variante con la matriz aproximada, para el ejercicio del capítulo
python3 parte3_safedrl/agents/safe_ppo_projection.py --matriz aproximada

# Evaluar y comparar los modelos que haya en runs/
python3 parte3_safedrl/evaluate.py --episodes 100

# Con varias semillas de entrenamiento, entrenadas antes con --seed 0, 1, ...
python3 parte3_safedrl/evaluate.py --episodes 100 --model-seeds 0 1 2 3 4
```

## Qué esperar

El PPO sin capa aprende una política razonable, pero conserva
violaciones de tensión a mediodía y en la punta de la tarde. El PPO con
capa las reduce a lo que permite el error del modelo lineal, que en este
alimentador es de milésimas de pu.

La evaluación escribe una fila por día y por modelo, con estas columnas:

| Columna | Significado |
|---|---|
| `reward` | recompensa del día |
| `curtailment_kWh` | energía fotovoltaica recortada |
| `violation_pu_sum` | suma de lo que las tensiones se salen de la banda, en pu |
| `losses_kWh` | pérdidas en las líneas y el transformador |
| `bess_cycle_kWh` | energía cargada y descargada por la batería |
| `horas_cotas` | horas en que la capa corrigió una acción que el equipo no puede hacer, como cargar una batería llena |
| `horas_tension` | horas en que la capa corrigió la acción para respetar la banda de tensión |
| `no_garantizadas` | horas en que ninguna acción llevaba todas las tensiones predichas a la banda |
| `error_modelo_max_pu` | mayor diferencia entre la tensión predicha por la capa y la calculada |

Con cinco semillas de entrenamiento y cien días, el PPO sin capa da una
recompensa media de -11,6 e incumple la banda todos los días. El PPO con
capa da -7,8 y solo se sale, por unas diezmilésimas, en el 7 % de los
días.

## Tiempos

Casi todo el tiempo de entrenamiento se va en los flujos de cargas del
entorno, uno por paso, y no en la red neuronal. Con 200 000 pasos, el
PPO sin capa tarda del orden de una a dos horas en un portátil sin
tarjeta gráfica, y el PPO con capa, unas dos o tres veces más, porque
cada paso resuelve además el flujo de referencia y el programa
cuadrático. Para una prueba de extremo a extremo basta con
`--steps 20000`.
