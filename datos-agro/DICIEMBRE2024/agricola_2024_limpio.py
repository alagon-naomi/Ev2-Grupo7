from pathlib import Path
import warnings
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

BASE_DIR = Path(__file__).resolve().parent
archivo_excel = next(BASE_DIR.glob("1.- AGRÍCOLA DICIEMBRE 2024.xlsx"))
archivo_salida = BASE_DIR / "c20_agricola_2024_limpio.csv"

df = pd.read_excel(archivo_excel, sheet_name="c-20", header=None)
fila_hdr = df[df.iloc[:, 0].astype(str).str.strip().str.lower().isin({"región", "region"})].index[0]

tabla = df.iloc[fila_hdr + 1 :].dropna(how="all").copy()
tabla.columns = [f"col_{i}" if pd.isna(v) or not str(v).strip() else " ".join(str(v).split()) for i, v in enumerate(df.iloc[fila_hdr])]

es_nota = tabla.apply(
    lambda r: r.astype(str).str.strip().str.lower().str.startswith((
        "fuente", "elaboración", "elaboracion", "nota",
        "p provisional", "p preliminar", "sigue", "dirección general", "direccion general"
    )).any(),
    axis=1,
)
tabla = tabla[~es_nota].copy()
tabla.iloc[:, 0] = tabla.iloc[:, 0].ffill()

tabla.to_csv(archivo_salida, index=False, encoding="utf-8-sig")
print("Listo:", archivo_salida)