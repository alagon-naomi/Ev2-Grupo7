"""
FUENTE 2: API oficial del Banco Central de Reserva del Perú (BCRPData).
Descarga series mensuales 2022-2026 del PBI Agrícola y Agroexportaciones.
"""

import os
import requests
import pandas as pd

os.makedirs("datos_apis", exist_ok=True)

MESES = {
    "Ene": 1, "Feb": 2, "Mar": 3, "Abr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Ago": 8, "Set": 9, "Sep": 9, "Oct": 10, "Nov": 11, "Dic": 12,
}


def descargar_serie_bcrp(codigo, nombre_col, inicio="2022-1", fin="2026-10"):
    """Consulta una serie en formato JSON desde la API oficial del BCRP."""
    url = f"https://estadisticas.bcrp.gob.pe/estadisticas/series/api/{codigo}/json/{inicio}/{fin}/esp"
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    datos = resp.json()

    filas = []
    for p in datos.get("periods", []):
        val = p["values"][0]
        numero = None if val in (None, "n.d.", "", "-") else float(val)
        filas.append({"periodo_bcrp": p["name"], nombre_col: numero})
    return pd.DataFrame(filas)