# Herramientas para redes eléctricas, código del libro: Red densa elemental
import torch
from torch import nn

class Politica(nn.Module):
    def __init__(self, dim_obs: int, dim_act: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(dim_obs, 256), nn.Tanh(),
            nn.Linear(256, 256), nn.Tanh(),
            nn.Linear(256, dim_act),
        )

    def forward(self, x):
        return self.net(x)
