# Herramientas para redes eléctricas, código del libro: Energía entregada por una batería
def energia_entregada(capacidad, eta_d, soc0, soc1):
    bruta = (soc0 - soc1) * capacidad
    return bruta * eta_d
