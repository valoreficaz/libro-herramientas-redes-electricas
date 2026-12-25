# Herramientas para redes eléctricas, código del libro: Cadena completa del caso de estudio
# Fases 1 y 2: red y flujo de cargas del caso base
python parte1_simulacion/01_pandapower_powerflow.py

# Fase 3: referencias con optimizacion (solvers libres)
python parte2_optimizacion/09_cvxpy_clarabel.py
python parte2_optimizacion/11_bateria_un_dia.py

# Fase 4: entrenamiento del agente PPO y del PPO con capa de seguridad
python parte3_safedrl/train.py --agent ppo --steps 200000
python parte3_safedrl/train.py --agent safe_ppo --steps 200000

# Fases 5 y 6: evaluacion comparativa con flujo de cargas completo
python parte3_safedrl/evaluate.py --episodes 100
