# Herramientas para redes eléctricas, código del libro: Estructura de un proyecto de control de redes
mi_proyecto/
  src/
    red/        Datos de la red y constructores para cada herramienta
    envs/       Entornos Gymnasium con recorte y batería
    agents/     PPO, PPO con lagrangiano, PPO con capa de seguridad
    safety/     Linealización del flujo de cargas, capa de proyección
    baselines/  Control predictivo de referencia y controladores heurísticos
    eval/       Evaluación con el flujo de cargas completo
    utils/      Métricas, registro, semillas
  configs/      Archivos YAML de redes, entornos y agentes
  scripts/      Puntos de entrada: entrenar, evaluar, comparar
  tests/        Pruebas unitarias
  data/         raw/ para datos descargados, processed/ para los derivados
  results/      Salidas de cada ejecución, nunca editadas a mano
