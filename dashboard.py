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


# SECCIÓN 1: CLIMA EL NIÑO Y ECONOMÍA AGRÍCOLA

with tab1:
    st.subheader("Temperatura del mar y desempeño del sector agrícola")
    st.info(
        "**¿Qué mide el índice Niño 1+2?** Registra cuántos grados centígrados (°C) más caliente o más frío "
        "se encuentra el mar frente a la costa peruana respecto a su promedio histórico. Cuando supera "
        "**+1.7 °C** se configura un episodio de **Niño Fuerte**, capaz de alterar lluvias, temperaturas y cosechas."
    )

    # Anomalía Niño 1+2
    with st.container(border=True):
        fig1 = px.bar(
            cb,
            x="fecha",
            y="anom_nino12",
            color="estado_el_nino",
            color_discrete_map=COLORES_CLIMA,
            title="Temperatura del mar frente a la costa peruana (Índice Niño 1+2, 2022–2026)",
            labels={"fecha": "Mes", "anom_nino12": "Anomalía (°C)", "estado_el_nino": "Estado climático"},
        )
        fig1.add_hline(y=1.7, line_dash="dash", line_color="#dc2626", annotation_text="Niño Fuerte (+1.7 °C)")
        st.plotly_chart(fig1, width="stretch")
        st.write(
            "A lo largo de estos cinco años se distinguen claramente dos momentos críticos frente al litoral. "
            "Mientras que en 2022 predominaron aguas frías y condiciones neutras, desde marzo de 2023 el mar "
            "superó ampliamente el umbral de Niño Fuerte (+1.7 °C). Tras un periodo más estable entre 2024 y 2025, "
            "los registros de 2026 vuelven a mostrar un calentamiento pronunciado."
        )

    # PBI Agrícola (%)
    with st.container(border=True):
        fig2 = px.line(
            cb,
            x="fecha",
            y="pbi_agricola_var_pct",
            markers=True,
            title="Evolución mensual del PBI Agrícola del Perú (% interanual)",
            labels={"fecha": "Mes", "pbi_agricola_var_pct": "Variación % interanual"},
        )
        fig2.add_hline(y=0, line_dash="dash", line_color="#dc2626", annotation_text="0% (sin crecimiento)")
        st.plotly_chart(fig2, width="stretch")
        st.write(
            "Cuando la línea desciende por debajo de 0%, el sector agrícola produjo menos que en el mismo mes "
            "del año previo. Al contrastar esta serie con la temperatura del mar, se observa que las contracciones "
            "más marcadas —como abril de 2023 y setiembre de 2026— coinciden con los picos de calentamiento costero, "
            "mientras que en 2024 se registró un rebote importante tras la moderación del clima."
        )
