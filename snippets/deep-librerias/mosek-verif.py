# Herramientas para redes eléctricas, código del libro: Verificación rápida de Mosek
import mosek
env = mosek.Env()
task = env.Task(0, 1)
task.appendvars(1)
task.putvarbound(0, mosek.boundkey.lo, 0.0, +0.0)
task.putobjsense(mosek.objsense.minimize)
task.putcj(0, 1.0)
task.optimize()
print("Mosek operativo")
