from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
archivo_excel = BASE_DIR / "4.- COMERCIO INTERNO DICIEMBRE 2024.xlsx"
archivo_salida = BASE_DIR / "c68_2024_limpio.csv"

xl = pd.ExcelFile(archivo_excel)
hoja = next(h for h in xl.sheet_names if h.replace(" ", "").upper() in {"C.68", "68"})
df = pd.read_excel(xl, sheet_name=hoja, header=None)

fila_hdr = None
for idx in range(len(df)):
    valores = [str(x).strip().lower() for x in df.iloc[idx].tolist() if pd.notna(x)]
    if any("rubros" in v for v in valores):
        fila_hdr = idx
        break

if fila_hdr is None:
    raise ValueError("No se encontró la fila de encabezados con 'Rubros' en la hoja.")

cols_prod = [
    i for i, v in enumerate(df.iloc[fila_hdr].tolist())
    if pd.notna(v) and "rubros" in str(v).lower()
]

bloques = []
for idx_inicio, col_start in enumerate(cols_prod):
    col_end = cols_prod[idx_inicio + 1] if idx_inicio + 1 < len(cols_prod) else df.shape[1]
    sub = df.iloc[fila_hdr + 1 :, col_start:col_end].copy()

    headers = [
        " ".join(str(x).replace("\xa0", " ").split()) if pd.notna(x) else f"col_{j}"
        for j, x in enumerate(df.iloc[fila_hdr, col_start:col_end].tolist())
    ]
    sub.columns = headers
    sub = sub.rename(columns={sub.columns[0]: "producto", sub.columns[1]: "um"})

    sub = sub[sub["producto"].notna() & sub["um"].notna()].copy()
    sub["producto"] = sub["producto"].astype(str).apply(lambda x: " ".join(x.replace("\xa0", " ").split()))
    sub["um"] = sub["um"].astype(str).apply(lambda x: " ".join(x.replace("\xa0", " ").split()))

    patrones_excluir = ("fuente:", "nota:", "elaboración:", "no disponible", "continúa", "sigue...")
    sub = sub[~sub["producto"].str.lower().str.startswith(patrones_excluir, na=False)].copy()

    largo = sub.melt(id_vars=["producto", "um"], var_name="lugar", value_name="precio")
    largo["lugar"] = largo["lugar"].astype(str).apply(lambda x: " ".join(x.replace("\xa0", " ").split()))
    largo = largo[~largo["lugar"].str.startswith("col_")].copy()

    largo["precio"] = (
        largo["precio"]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .str.replace("--", "", regex=False)
        .str.strip()
    )
    largo["precio"] = pd.to_numeric(largo["precio"], errors="coerce")
    bloques.append(largo.dropna(subset=["precio"]))

resultado = pd.concat(bloques, ignore_index=True)
resultado.to_csv(archivo_salida, index=False, encoding="utf-8-sig")
print("Listo:", archivo_salida, "| Filas:", len(resultado))