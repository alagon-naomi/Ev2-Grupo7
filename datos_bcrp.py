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

def extraer_anio_mes(df):
    anios, meses = [], []
    for texto in df["periodo_bcrp"].astype(str):
        m = re.match(r"([A-Za-z]{3})\.?(\d{2,4})", texto.strip())
        if m:
            mes = MESES.get(m.group(1).capitalize())
            anio = int(m.group(2))
            if anio < 100:
                anio += 2000
        else:
            anio, mes = None, None
        anios.append(anio)
        meses.append(mes)
    df.insert(0, "anio", anios)
    df.insert(1, "mes", meses)
    return df.sort_values(["anio", "mes"]).reset_index(drop=True)

if __name__ == "__main__":
    series = {
        "PN01714AM": "pbi_agricola_var_pct",
        "PN38740BM": "exp_agricolas_tradicionales_musd",
        "PN38744BM": "exp_agropecuarias_no_trad_musd",
    }

    df_final = None
    for codigo, nombre in series.items():
        print(f"Descargando {codigo} ({nombre})...")
        df_s = descargar_serie_bcrp(codigo, nombre)
        df_final = df_s if df_final is None else pd.merge(df_final, df_s, on="periodo_bcrp", how="outer")

    df_final = extraer_anio_mes(df_final)
    df_final.to_csv("datos_apis/bcrp_mensual.csv", index=False, encoding="utf-8-sig")
    print(f"[OK] Guardado datos_apis/bcrp_mensual.csv ({len(df_final)} filas)")
