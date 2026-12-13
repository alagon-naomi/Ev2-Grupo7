"""
Unión y limpieza final de las 3 fuentes del proyecto:
  - Fuente 1: CSVs limpios de la carpeta datos_midagri (c20, c74_c75/c78_c79, c64/c68)
  - Fuente 2: API BCRP (datos_apis/bcrp_mensual.csv)
  - Fuente 3: Clima NOAA Niño 1+2 (datos_apis/clima_el_nino.csv)
"""

import os
import re
import pandas as pd

os.makedirs("datos_limpios", exist_ok=True)

# Resumen climático anual 
CLIMA_POR_ANIO = {
    2022: "2022: Neutro / La Niña",
    2023: "2023: El Niño Fuerte",
    2024: "2024: Transición a Neutro",
    2025: "2025: Neutro",
    2026: "2026: Actual (Ene-Set)",
}

# Principales productos de exportación
NOMBRES_EXPORTACION = {
    "0810400000": "Arándanos frescos",
    "0806100000": "Uvas frescas",
    "0804400000": "Paltas frescas",
    "0901119000": "Café sin tostar",
    "0709200000": "Espárragos frescos",
    "0804502000": "Mangos frescos",
    "1801001900": "Cacao en grano",
    "0805299000": "Cítricos",
    "0803901100": "Bananas / Plátanos",
    "0703100000": "Cebollas frescas",
    "1008509000": "Quinua",
    "0904211090": "Páprika seca",
    "0910110000": "Jengibre (Kion)",
    "0811909100": "Mango congelado",
    "2005991000": "Alcachofas en conserva",
    "0805502200": "Limón Tahití",
}

# Productos que no son agrícolas en C.64 / C.68 (carnes, lácteos, aceites, fideos)
NO_AGRICOLAS = ("carne", "pollo", "huevo", "leche", "aceite", "fideos", "azúcar", "azucar")


def limpiar_region(texto):
    """Limpia guiones cortados (ej. 'Are- quipa') y deja solo el nombre del departamento."""
    t = re.sub(r"-\s+", "", str(texto)).strip()
    t = t.split("(")[0].strip()
    correcciones = {
        "Ancash": "Áncash",
        "Apurimac": "Apurímac",
        "Huáncavelica": "Huancavelica",
        "M. de Dios": "Madre de Dios",
        "Cajamarca Chota": "Cajamarca",
    }
    return correcciones.get(t, t)


def limpiar_producto_precio(texto):
    """Unifica diferencias pequeñas de escritura entre 2022 y 2026."""
    p = re.sub(r"\s+\d+/\s*$", "", str(texto).strip())
    p = re.sub(r"\s+", " ", p)
    mapa = {
        "Papa amarilla/tumbay": "Papa amarilla",
        "Tomate marzano/katia": "Tomate",
        "Limón sutil bolsa": "Limón sutil",
        "Limon sutil bolsa": "Limón sutil",
        "Limón sutil cajón": "Limón sutil",
        "Cebolla cabeza roja": "Cebolla roja",
        "Zapallo Macre": "Zapallo macre",
        "Papaya (selva)": "Papaya",
        "Platano isla": "Plátano isla",
        "Platano bellaco": "Plátano bellaco",
        "Plátano seda congo costa": "Plátano seda",
        "Platano seda congo": "Plátano seda",
        "Platano seda selva": "Plátano seda",
        "Palta fuerte costa": "Palta fuerte",
    }
    return mapa.get(p, p)



# 1. RENDIMIENTO REGIONAL (c20 de datos_midagri, 2022-2026)

def unir_rendimiento():
    archivos = [
        ("datos_midagri/DICIEMBRE2023/c20_agricola_2023_limpio.csv", "Ene-Dic", [2022, 2023]),
        ("datos_midagri/DICIEMBRE2024/c20_agricola_2024_limpio.csv", "Ene-Dic", [2023, 2024]),
        ("datos_midagri/DICIEMBRE2025/c20_agricola_2025_limpio.csv", "Ene-Dic", [2024, 2025]),
        ("datos_midagri/SEPTIEMBRE2026/c20_agricola_2026_set_limpio.csv", "Ene-Set", [2026]),
    ]

    tablas = []
    for ruta, periodo, anios_validos in archivos:
        df = pd.read_csv(ruta)
        # Quitar columnas duplicadas de los bloques horizontales
        df = df.drop(columns=["Región.1", "Años.1", "Región.2", "Años.2"], errors="ignore")
        df["anio"] = df["Años"].astype(str).str.replace("p", "", regex=False).astype(int)
        df["region"] = df["Región"].apply(limpiar_region)
        df = df[df["anio"].isin(anios_validos)]

        # Pasar cultivos de columnas a filas (formato largo)
        df_largo = df.drop(columns=["Región", "Años"]).melt(
            id_vars=["region", "anio"],
            var_name="cultivo",
            value_name="rendimiento_kg_ha",
        )
        df_largo["periodo"] = periodo
        tablas.append(df_largo)

    df_total = pd.concat(tablas, ignore_index=True)
    df_total["rendimiento_kg_ha"] = pd.to_numeric(df_total["rendimiento_kg_ha"], errors="coerce")
    df_total = df_total[df_total["rendimiento_kg_ha"] > 0]
    df_total = df_total.drop_duplicates(subset=["region", "anio", "cultivo"], keep="last")
    df_total["rendimiento_kg_ha"] = df_total["rendimiento_kg_ha"].round(1)
    df_total["condicion_clima"] = df_total["anio"].map(CLIMA_POR_ANIO)
    return df_total.sort_values(["cultivo", "region", "anio"]).reset_index(drop=True)



# 2. AGROEXPORTACIONES (c74_c75 y c78_c79 de datos_midagri, 2022-2026)

def unir_exportaciones():
    archivos = [
        ("datos_midagri/DICIEMBRE2023/c78_c79_2023_limpio.csv", "Ene-Dic", "2022", "2023"),
        ("datos_midagri/DICIEMBRE2024/c78_c79_2024_limpio.csv", "Ene-Dic", "2023", "2024"),
        ("datos_midagri/DICIEMBRE2025/c78_c79_2025_limpio.csv", "Ene-Dic", "2024", "2025"),
        ("datos_midagri/SEPTIEMBRE2026/c78_c79_2026_limpio.csv", "Ene-Set", "2025", "2026"),
    ]

    tablas = []
    for ruta, periodo, col_prev, col_curr in archivos:
        df = pd.read_csv(ruta, dtype={"subpartida": str})
        df["subpartida"] = df["subpartida"].str.strip().str.zfill(10)
        # Las primeras 50 filas son Volumen (t) y las últimas 50 son Valor FOB (Miles USD)
        mitad = len(df) // 2
        df["metrica"] = ["Volumen (t)"] * mitad + ["Valor FOB (Miles USD)"] * (len(df) - mitad)
        # Conservar solo los productos agrícolas principales definidos en NOMBRES_EXPORTACION
        df = df[df["subpartida"].isin(NOMBRES_EXPORTACION)].copy()
        df["producto"] = df["subpartida"].map(NOMBRES_EXPORTACION)

        df_largo = df[["subpartida", "producto", "metrica", col_prev, col_curr]].melt(
            id_vars=["subpartida", "producto", "metrica"],
            var_name="anio",
            value_name="valor",
        )
        df_largo["anio"] = df_largo["anio"].astype(int)
        df_largo["periodo"] = periodo
        tablas.append(df_largo)

    df_total = pd.concat(tablas, ignore_index=True)
    df_total["valor"] = pd.to_numeric(df_total["valor"], errors="coerce").round(2)
    df_total = df_total.dropna(subset=["valor"])
    df_total = df_total.drop_duplicates(subset=["subpartida", "metrica", "periodo", "anio"], keep="last")
    df_total["condicion_clima"] = df_total["anio"].map(CLIMA_POR_ANIO)
    return df_total.sort_values(["metrica", "periodo", "producto", "anio"]).reset_index(drop=True)


# 3. PRECIOS AL CONSUMIDOR (c64 y c68 de datos_midagri, 2022-2026)

def unir_precios():
    archivos = [
        ("datos_midagri/DICIEMBRE2022/c64_2022_limpio.csv", 2022, "Dic 2022"),
        ("datos_midagri/DICIEMBRE2023/c68_2023_limpio.csv", 2023, "Dic 2023"),
        ("datos_midagri/DICIEMBRE2024/c68_2024_limpio.csv", 2024, "Dic 2024"),
        ("datos_midagri/DICIEMBRE2025/c68_2025_limpio.csv", 2025, "Dic 2025"),
        ("datos_midagri/SEPTIEMBRE2026/c68_2026_limpio.csv", 2026, "Set 2026"),
    ]

    tablas = []
    for ruta, anio, mes_corte in archivos:
        df = pd.read_csv(ruta)
        # Solo productos medidos en kilogramos
        um_limpia = df["um"].astype(str).str.lower().str.replace(".", "", regex=False).str.strip()
        df = df[um_limpia == "kg"].copy()
        # Quitar carnes, lácteos, aceites y fideos
        es_no_agro = df["producto"].astype(str).str.lower().apply(lambda x: any(k in x for k in NO_AGRICOLAS))
        df = df[~es_no_agro].copy()

        df["region"] = df["lugar"].apply(limpiar_region)
        df["producto"] = df["producto"].apply(limpiar_producto_precio)
        df["precio_soles"] = pd.to_numeric(df["precio"], errors="coerce")
        df["anio"] = anio
        df["mes_corte"] = mes_corte
        tablas.append(df[["region", "producto", "anio", "mes_corte", "precio_soles"]])

    df_total = pd.concat(tablas, ignore_index=True).dropna(subset=["precio_soles"])
    # Promediar si un departamento tuvo dos ciudades en un mismo año
    df_total = df_total.groupby(["region", "producto", "anio", "mes_corte"], as_index=False)["precio_soles"].mean()
    df_total["precio_soles"] = df_total["precio_soles"].round(2)
    df_total["condicion_clima"] = df_total["anio"].map(CLIMA_POR_ANIO)
    return df_total.sort_values(["producto", "region", "anio"]).reset_index(drop=True)



# 4. CRUCE CLIMA NOAA (Fuente 3) + BCRP (Fuente 2), 2022-2026

def unir_clima_bcrp():
    clima = pd.read_csv("datos_apis/clima_el_nino.csv")
    bcrp = pd.read_csv("datos_apis/bcrp_mensual.csv")

    clima = clima[["anio", "mes", "anom_nino12", "nino12_media_3m", "estado_el_nino"]].copy()
    clima["estado_el_nino"] = clima["estado_el_nino"].replace({"Niño Fuerte/Extraordinario": "Niño Fuerte"})

    bcrp = bcrp[["anio", "mes", "pbi_agricola_var_pct", "exp_agricolas_tradicionales_musd", "exp_agropecuarias_no_trad_musd"]].copy()
    df = pd.merge(clima, bcrp, on=["anio", "mes"], how="inner")
    df["fecha"] = df["anio"].astype(str) + "-" + df["mes"].astype(str).str.zfill(2) + "-01"
    return df.sort_values(["anio", "mes"]).reset_index(drop=True)


if __name__ == "__main__":
    df_rend = unir_rendimiento()
    df_rend.to_csv("datos_limpios/rendimiento_regional.csv", index=False, encoding="utf-8-sig")
    print(f"[OK] datos_limpios/rendimiento_regional.csv ({len(df_rend)} filas)")

    df_exp = unir_exportaciones()
    df_exp.to_csv("datos_limpios/agroexportaciones.csv", index=False, encoding="utf-8-sig")
    print(f"[OK] datos_limpios/agroexportaciones.csv ({len(df_exp)} filas)")

    df_pre = unir_precios()
    df_pre.to_csv("datos_limpios/precios_consumidor.csv", index=False, encoding="utf-8-sig")
    print(f"[OK] datos_limpios/precios_consumidor.csv ({len(df_pre)} filas)")

    df_cb = unir_clima_bcrp()
    df_cb.to_csv("datos_limpios/clima_bcrp_mensual.csv", index=False, encoding="utf-8-sig")
    print(f"[OK] datos_limpios/clima_bcrp_mensual.csv ({len(df_cb)} filas)")
