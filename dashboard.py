r"""
Dashboard: Impacto del Fenómeno El Niño en la Agricultura del Perú (2022-2026)
Ejecutar:
    .venv\Scripts\streamlit.exe run dashboard.py
"""

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Impacto de El Niño en el Agro del Perú (2022-2026)",
    page_icon="🌱",
    layout="wide",
)

COLORES_CLIMA = {
    "La Niña": "#2563eb",
    "Neutro": "#64748b",
    "Niño Débil": "#f59e0b",
    "Niño Moderado": "#ea580c",
    "Niño Fuerte": "#dc2626",
}

COLORES_ANIO = {
    "2022: Neutro / La Niña": "#2563eb",
    "2023: El Niño Fuerte": "#dc2626",
    "2024: Transición a Neutro": "#f59e0b",
    "2025: Neutro": "#16a34a",
    "2026: Actual (Ene-Set)": "#9333ea",
}

# Cargar archivos
cb = pd.read_csv("datos_limpios/clima_bcrp_mensual.csv")
cb["fecha"] = pd.to_datetime(cb["fecha"])
rend = pd.read_csv("datos_limpios/rendimiento_regional.csv")
exp = pd.read_csv("datos_limpios/agroexportaciones.csv")
pre = pd.read_csv("datos_limpios/precios_consumidor.csv")

# ENCABEZADO Y TARJETAS 

st.title("Impacto del Fenómeno El Niño en la Agricultura del Perú (2022–2026)")
st.write(
    "Explora cómo el calentamiento del mar frente a la costa peruana ha influido en la economía agrícola, "
    "la producción en campo, las agroexportaciones y los precios de alimentos en las regiones del Perú."
)

# Indicadores principales
pico_nino = cb.loc[cb["anom_nino12"].idxmax()]
peor_pbi = cb.loc[cb["pbi_agricola_var_pct"].idxmin()]
ultimo = cb.iloc[-1]
mes_actual = ultimo["fecha"].strftime("%b %Y")

k1, k2, k3, k4 = st.columns(4)
with k1:
    with st.container(border=True):
        st.metric(
            "Pico máximo de El Niño (Niño 1+2)",
            f"{pico_nino['anom_nino12']:+.2f} °C",
            f"{pico_nino['fecha'].strftime('%b %Y')} ({pico_nino['estado_el_nino']})",
            delta_color="inverse",
        )
with k2:
    with st.container(border=True):
        st.metric(
            "Mayor caída del PBI Agrícola",
            f"{peor_pbi['pbi_agricola_var_pct']:+.1f} %",
            f"{peor_pbi['fecha'].strftime('%b %Y')} ({peor_pbi['estado_el_nino']})",
            delta_color="inverse",
        )
with k3:
    with st.container(border=True):
        st.metric(
            f"PBI Agrícola actual ({mes_actual})",
            f"{ultimo['pbi_agricola_var_pct']:+.1f} %",
            "Variación interanual (BCRP)",
        )
with k4:
    with st.container(border=True):
        st.metric(
            f"Clima actual ({mes_actual})",
            f"{ultimo['anom_nino12']:+.2f} °C",
            f"Estado: {ultimo['estado_el_nino']}",
        )

st.divider()

# Barra lateral 
with st.sidebar:
    st.header("Fuentes oficiales")
    st.markdown(
        """
        1. **MIDAGRI (Boletín Agro en Cifras):** rendimiento agrícola, agroexportaciones y precios minoristas (2022–2026).
        2. **BCRP (BCRPData):** variación mensual del PBI Agrícola (2022–2026).
        3. **NOAA CPC (Índice Niño 1+2):** anomalía térmica del mar frente a la costa del Perú (2022–2026).
        """
    )
    st.warning("Nota: los registros de 2026 corresponden al corte más reciente disponible (**setiembre 2026**).")


# SECCIONES EN PESTAÑAS

tab1, tab2, tab3, tab4 = st.tabs([
    "Clima y Economía",
    "Producción en Campo",
    "Agroexportaciones",
    "Precios en Mercados",
])
