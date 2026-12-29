#!/bin/bash
#SBATCH --job-name=barrido
#SBATCH --array=0-9            # diez tareas, numeradas de 0 a 9
#SBATCH --cpus-per-task=8      # núcleos de cada tarea
#SBATCH --mem=16G              # memoria de cada tarea
#SBATCH --time=02:00:00        # tiempo máximo de cada tarea
#SBATCH --output=registros/%A_%a.txt   # la carpeta registros/ debe existir

# Cada tarea calcula 10 casos: la 0, del 0 al 9; la 1, del 10 al 19, etc.
# simular.py y las rutas son un ejemplo: hay que poner los del estudio propio.
CASOS=10
INICIO=$((SLURM_ARRAY_TASK_ID * CASOS))
FIN=$((INICIO + CASOS - 1))

source "$HOME/estudio/.venv/bin/activate"

# Un hilo por proceso: el reparto entre núcleos lo hace el programa.
export OMP_NUM_THREADS=1

python3 "$HOME/estudio/simular.py" \
    --desde "$INICIO" --hasta "$FIN" \
    --procesos "$SLURM_CPUS_PER_TASK" \
    --salida "$SCRATCH/resultados_${SLURM_ARRAY_TASK_ID}.csv"
