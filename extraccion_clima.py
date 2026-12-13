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

if __name__ == "__main__":
    url = "https://www.cpc.ncep.noaa.gov/data/indices/sstoi.indices"
    print("Descargando datos climáticos NOAA Niño 1+2...")
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()

    columnas = [
        "anio", "mes", "sst_nino12", "anom_nino12",
        "sst_nino3", "anom_nino3", "sst_nino4", "anom_nino4",
        "sst_nino34", "anom_nino34",
    ]
    df = pd.read_csv(io.StringIO(resp.text), skiprows=1, sep=r"\s+", names=columnas)
    df = df.sort_values(["anio", "mes"]).reset_index(drop=True)

    df["nino12_media_3m"] = df["anom_nino12"].rolling(window=3, center=True).mean().round(2)
    df["estado_el_nino"] = df["nino12_media_3m"].fillna(df["anom_nino12"]).apply(clasificar_el_nino)

    df = df[(df["anio"] >= 2022) & (df["anio"] <= 2026)]
    df = df[["anio", "mes", "anom_nino12", "nino12_media_3m", "estado_el_nino"]]
    df.to_csv("datos_apis/clima_el_nino.csv", index=False, encoding="utf-8-sig")
    print(f"[OK] Guardado datos_apis/clima_el_nino.csv ({len(df)} filas)")
