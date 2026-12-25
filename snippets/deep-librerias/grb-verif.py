# Herramientas para redes eléctricas, código del libro: Verificación rápida de Gurobi
import gurobipy as gp
m = gp.Model()
x = m.addVar(lb=0)
m.setObjective(x, gp.GRB.MINIMIZE)
m.addConstr(x >= 1.0)
m.optimize()
print("Optimo:", m.ObjVal)  # debe imprimir 1.0
