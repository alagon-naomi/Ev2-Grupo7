from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
archivo_excel = next(BASE_DIR.glob("5.- COMERCIO EXTERNO ENERO-SETIEMBRE 2026.xlsx"))
archivo_salida = BASE_DIR / "c78_c79_2026_limpio.csv"

nombres_col = {0: "subpartida", 1: "descripcion", 2: "2025", 3: "2026", 4: "var%", 5: "2025_set", 6: "2026_set", 7: "var%_set"}

df = pd.read_excel(archivo_excel, sheet_name="C.78-C.79", header=None)
fila_hdr = df[df.iloc[:, 0].astype(str).str.contains("Subpartida", case=False, na=False)].index[0]

tabla = df.iloc[fila_hdr + 2 :].copy()
tabla.columns = [nombres_col.get(i, f"col_{i}") for i in range(tabla.shape[1])]
tabla = tabla[tabla["descripcion"].notna()].copy()
tabla = tabla[~tabla["descripcion"].astype(str).str.startswith(("Fuente:", "Elaboración:", "Otros", "r "))]
tabla = tabla[~tabla["descripcion"].astype(str).str.strip().str.lower().isin({"descripcion", "descripción"})]
tabla["subpartida"] = tabla["subpartida"].apply(lambda x: "" if pd.isna(x) else str(x).strip())

tabla.to_csv(archivo_salida, index=False, encoding="utf-8-sig")
print("Listo:", archivo_salida)