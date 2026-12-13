"""
FUENTE 3: Índice climático oficial del Fenómeno El Niño Costero (NOAA CPC, Niño 1+2).
Descarga la anomalía térmica mensual del mar frente a la costa del Perú (2022-2026)
y clasifica cada mes según umbrales referenciales del ENFEN.
"""

import io
import os
import requests
import pandas as pd

os.makedirs("datos_apis", exist_ok=True)


def clasificar_el_nino(valor):
    if pd.isna(valor):
        return "Sin dato"
    if valor >= 1.7:
        return "Niño Fuerte"
    if valor >= 1.0:
        return "Niño Moderado"
    if valor >= 0.4:
        return "Niño Débil"
    if valor <= -1.0:
        return "La Niña"
    return "Neutro"
