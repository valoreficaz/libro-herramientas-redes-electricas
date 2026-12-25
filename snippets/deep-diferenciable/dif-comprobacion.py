# Herramientas para redes eléctricas, código del libro: Proyección derivable y su matriz de derivadas
import cvxpy as cp
import torch
from cvxpylayers.torch import CvxpyLayer

a_prop = cp.Parameter(2)                  # acción propuesta por el agente
a = cp.Variable(2)                        # acción proyectada
problema = cp.Problem(cp.Minimize(cp.sum_squares(a - a_prop)),
                      [cp.sum(a) <= 1, a >= 0])
capa = CvxpyLayer(problema, parameters=[a_prop], variables=[a])

propuesta = torch.tensor([0.8, 0.6], requires_grad=True)
(proyectada,) = capa(propuesta)
print("proyectada:", proyectada.detach().numpy().round(3))
jac = torch.autograd.functional.jacobian(lambda p: capa(p)[0], propuesta)
print("derivada:\n", jac.numpy().round(3))
