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

# SECCIÓN 2: PRODUCCIÓN EN CAMPO Y CULTIVOS VULNERABLES

with tab2:
    st.subheader("Rendimiento en el campo y regiones más sensibles al clima")
    st.info(
        "**¿Qué significa el rendimiento por hectárea (`kg/ha`)?** Indica cuántos kilogramos de cultivo se "
        "cosechan por cada hectárea sembrada. Una caída frente a un año normal evidencia que el estrés térmico, "
        "las lluvias extremas o la falta de agua redujeron la productividad en las chacras."
    )

    c_f1, c_f2 = st.columns(2)
    cultivos = sorted(rend["cultivo"].unique())
    idx_papa = cultivos.index("Papa") if "Papa" in cultivos else 0
    cultivo_sel = c_f1.selectbox("Explora un cultivo:", cultivos, index=idx_papa)

    regiones = sorted(rend[rend["cultivo"] == cultivo_sel]["region"].unique())
    idx_nac = regiones.index("Nacional") if "Nacional" in regiones else 0
    region_sel = c_f2.selectbox("Región a consultar:", regiones, index=idx_nac)

    col_izq, col_der = st.columns(2)

    # Evolución 2022-2026 del cultivo 
    with col_izq:
        with st.container(border=True):
            df_ev = rend[(rend["cultivo"] == cultivo_sel) & (rend["region"] == region_sel)].sort_values("anio").copy()
            df_ev["etiqueta"] = df_ev["anio"].astype(str)
            df_ev.loc[df_ev["periodo"] == "Ene-Set", "etiqueta"] = "2026 (Ene-Set)"
            r_min, r_max = int(df_ev["anio"].min()), int(df_ev["anio"].max())

            fig3 = px.bar(
                df_ev,
                x="etiqueta",
                y="rendimiento_kg_ha",
                color="condicion_clima",
                color_discrete_map=COLORES_ANIO,
                text_auto=",.0f",
                title=f"Rendimiento de {cultivo_sel} en {region_sel} ({r_min}–{r_max})",
                labels={"etiqueta": "Año", "rendimiento_kg_ha": "Rendimiento (kg/ha)", "condicion_clima": "Clima"},
            )
            fig3.update_xaxes(type="category")
            st.plotly_chart(fig3, width="stretch")
            st.write(
                f"Este seguimiento muestra la estabilidad productiva de **{cultivo_sel}** en **{region_sel}**. "
                "Una disminución en 2023 refleja el impacto directo de las anomalías climáticas en campo, mientras que "
                "los años 2024 a 2026 permiten evaluar si el rendimiento recuperó sus niveles habituales "
                "*(2026 corresponde al avance enero–setiembre)*."
            )

    # Impacto 2023 vs 2022 por región 
    with col_der:
        with st.container(border=True):
            df_2223 = rend[(rend["cultivo"] == cultivo_sel) & (rend["anio"].isin([2022, 2023])) & (rend["region"] != "Nacional")]
            tabla = df_2223.pivot(index="region", columns="anio", values="rendimiento_kg_ha").dropna()

            if 2022 in tabla.columns and 2023 in tabla.columns and not tabla.empty:
                tabla["var_pct"] = ((tabla[2023] - tabla[2022]) / tabla[2022] * 100).round(1)
                tabla = tabla.reset_index().sort_values("var_pct")
                tabla["resultado"] = tabla["var_pct"].apply(lambda v: "Caída en 2023" if v < 0 else "Subida en 2023")

                fig4 = px.bar(
                    tabla,
                    x="var_pct",
                    y="region",
                    orientation="h",
                    color="resultado",
                    color_discrete_map={"Caída en 2023": "#dc2626", "Subida en 2023": "#16a34a"},
                    text="var_pct",
                    title=f"Variación del rendimiento de {cultivo_sel} durante El Niño 2023 (%)",
                    labels={"var_pct": "Variación % (2023 vs. 2022)", "region": "Región", "resultado": "Impacto"},
                )
                fig4.update_traces(texttemplate="%{text:+.1f}%", textposition="outside")
                fig4.add_vline(x=0, line_color="#475569")
                st.plotly_chart(fig4, width="stretch")
                st.write(
                    "El Fenómeno El Niño no afecta igual a todo el territorio. Las barras rojas señalan los "
                    "departamentos donde el rendimiento retrocedió en 2023 frente a 2022."
                )
            else:
                st.warning("No hay suficientes datos simultáneos de 2022 y 2023 para este cultivo.")

# SECCIÓN 3: AGROEXPORTACIONES

with tab3:
    st.subheader("Comportamiento de las agroexportaciones frente a El Niño")
    st.info(
        "**Toneladas vs. dólares: ** El **Volumen (t)** mide la cantidad física enviada al exterior, "
        "mientras que el **Valor FOB (Miles USD)** registra el ingreso económico generado. "
        "Ambos indicadores pueden moverse en sentidos opuestos cuando la menor cosecha eleva los precios internacionales."
    )

    exp_anual = exp[exp["periodo"] == "Ene-Dic"]
    exp_parcial = exp[exp["periodo"] == "Ene-Set"]

    top_productos = (
        exp_anual[exp_anual["metrica"] == "Valor FOB (Miles USD)"]
        .groupby("producto")["valor"]
        .mean()
        .sort_values(ascending=False)
        .head(15)
        .index.tolist()
    )

    e_f1, e_f2 = st.columns(2)
    metrica_sel = e_f1.radio("Indicador a comparar:", ["Volumen (t)", "Valor FOB (Miles USD)"], horizontal=True)
    prod_sel = e_f2.selectbox("Producto agroexportador:", top_productos, index=0)

    # Evolución anual 2022-2025 y Ene-Set 2025 vs 2026
    with st.container(border=True):
        col_e1, col_e2 = st.columns([2, 1])
        with col_e1:
            df_ea = exp_anual[(exp_anual["producto"] == prod_sel) & (exp_anual["metrica"] == metrica_sel)].sort_values("anio")
            e_min, e_max = int(df_ea["anio"].min()), int(df_ea["anio"].max())
            fig5a = px.bar(
                df_ea,
                x=df_ea["anio"].astype(str),
                y="valor",
                color="condicion_clima",
                color_discrete_map=COLORES_ANIO,
                text_auto=",.0f",
                title=f"{prod_sel}: evolución anual completa ({e_min}–{e_max})",
                labels={"x": "Año", "valor": metrica_sel, "condicion_clima": "Clima"},
            )
            fig5a.update_xaxes(type="category")
            st.plotly_chart(fig5a, width="stretch")

        with col_e2:
            df_ep = exp_parcial[(exp_parcial["producto"] == prod_sel) & (exp_parcial["metrica"] == metrica_sel)].sort_values("anio")
            if not df_ep.empty:
                fig5b = px.bar(
                    df_ep,
                    x=df_ep["anio"].astype(str),
                    y="valor",
                    color=df_ep["anio"].astype(str),
                    color_discrete_map={"2025": "#0284c7", "2026": "#f97316"},
                    text_auto=",.0f",
                    title="Avance enero–setiembre (2025 vs. 2026)",
                    labels={"x": "Año (Ene–Set)", "valor": metrica_sel},
                )
                fig5b.update_xaxes(type="category")
                fig5b.update_layout(showlegend=False)
                st.plotly_chart(fig5b, width="stretch")
            else:
                st.info("Sin dato en el corte Ene–Set 2026 para este producto.")

        st.warning(
            "Nota metodológica: como 2026 solo cuenta con registros hasta setiembre, el gráfico derecho "
            "compara enero–setiembre de 2026 contra el mismo tramo de 2025 para evaluar periodos equivalentes."
        )

    # 8 productos en El Niño 2023 vs 2022 
    top8 = top_productos[:8]
    df_e23 = exp_anual[(exp_anual["producto"].isin(top8)) & (exp_anual["anio"].isin([2022, 2023]))]
    piv_e = df_e23.pivot_table(index=["producto", "metrica"], columns="anio", values="valor").dropna()

    if 2022 in piv_e.columns and 2023 in piv_e.columns:
        with st.container(border=True):
            piv_e["var_pct"] = ((piv_e[2023] - piv_e[2022]) / piv_e[2022] * 100).round(1)
            piv_e = piv_e.reset_index()

            fig6 = px.bar(
                piv_e,
                x="producto",
                y="var_pct",
                color="metrica",
                barmode="group",
                color_discrete_map={"Volumen (t)": "#dc2626", "Valor FOB (Miles USD)": "#2563eb"},
                text="var_pct",
                title="Volumen enviado vs. ingresos (FOB) durante El Niño 2023 (Top 8)",
                labels={"producto": "Producto", "var_pct": "Variación % (2023 vs. 2022)", "metrica": "Indicador"},
            )
            fig6.update_traces(texttemplate="%{text:+.1f}%", textposition="outside")
            fig6.add_hline(y=0, line_color="#475569")
            st.plotly_chart(fig6, width="stretch")
            st.success(
                "Un caso llamativo es el arándano: aunque el calor de 2023 redujo las toneladas exportadas en "
                "**25.1%**, la menor oferta impulsó su precio internacional y permitió que los ingresos en dólares "
                "crecieran **22.8%**. En cambio, productos como el mango y el café sufrieron retrocesos tanto en "
                "volumen físico como en valor FOB."
            )

# SECCIÓN 4: PRECIOS EN MERCADOS 
with tab4:
    st.subheader("Precios promedio al consumidor en las regiones del Perú")
    st.info(
        "**Del campo al mercado: brechas de precios en el Perú.** Los datos reflejan el precio minorista "
        "(**S/ por kg**) registrado en las capitales de departamento al cierre de diciembre (2022–2025) y "
        "en setiembre de 2026, permitiendo observar cómo llegan los cambios agrícolas al bolsillo familiar."
    )

    # Priorizar alimentos presentes en los 5 años
    conteo = pre.groupby("producto")["anio"].nunique()
    prods_5 = sorted(conteo[conteo >= 5].index.tolist())
    otros = [p for p in sorted(pre["producto"].unique()) if p not in prods_5]
    lista_alimentos = prods_5 + otros

    idx_limon = lista_alimentos.index("Limón sutil") if "Limón sutil" in lista_alimentos else 0
    p_f1, p_f2 = st.columns(2)
    alimento_sel = p_f1.selectbox("Consulta un alimento:", lista_alimentos, index=idx_limon)

    df_al = pre[pre["producto"] == alimento_sel]
    anios_al = sorted(df_al["anio"].unique())
    anio_sel = p_f2.selectbox("Año del reporte regional:", anios_al, index=len(anios_al) - 1)

    col_p1, col_p2 = st.columns(2)

    # Línea de precio promedio nacional 2022-2026
    with col_p1:
        with st.container(border=True):
            prom_nac = df_al.groupby(["anio", "mes_corte"], as_index=False)["precio_soles"].mean().sort_values("anio")
            prom_nac["precio_soles"] = prom_nac["precio_soles"].round(2)
            p_min, p_max = int(prom_nac["anio"].min()), int(prom_nac["anio"].max())
            rango_anios = f"{p_min}–{p_max}" if p_min != p_max else str(p_min)

            fig7 = px.line(
                prom_nac,
                x="mes_corte",
                y="precio_soles",
                markers=True,
                text="precio_soles",
                title=f"Precio promedio nacional de {alimento_sel} ({rango_anios})",
                labels={"mes_corte": "Corte oficial", "precio_soles": "Precio promedio (S/ por kg)"},
            )
            fig7.update_traces(texttemplate="S/ %{text:.2f}", textposition="top center")
            st.plotly_chart(fig7, width="stretch")
            st.write(
                f"Esta trayectoria resume la evolución del precio promedio de **{alimento_sel}** en el país. "
                "Las subidas fuertes suelen aparecer cuando una menor cosecha o interrupciones en el transporte "
                "encarecen el abastecimiento en los mercados locales."
            )
    # Barras horizontales por departamento en el año elegido
    with col_p2:
        with st.container(border=True):
            df_anio = df_al[df_al["anio"] == anio_sel].sort_values("precio_soles")
            prom_anio = df_anio["precio_soles"].mean()
            etiqueta_corte = df_anio["mes_corte"].iloc[0] if not df_anio.empty else str(anio_sel)

            fig8 = px.bar(
                df_anio,
                x="precio_soles",
                y="region",
                orientation="h",
                color="precio_soles",
                color_continuous_scale="YlOrRd",
                text="precio_soles",
                title=f"Comparación regional de precios: {alimento_sel} ({etiqueta_corte})",
                labels={"precio_soles": "Precio (S/ por kg)", "region": "Región"},
            )
            fig8.update_traces(texttemplate="S/ %{text:.2f}", textposition="outside")
            fig8.add_vline(
                x=prom_anio,
                line_dash="dash",
                line_color="#dc2626",
                annotation_text=f"Promedio: S/ {prom_anio:.2f}",
                annotation_position="bottom right",
            )
            fig8.update_layout(coloraxis_showscale=False, height=460)
            st.plotly_chart(fig8, width="stretch")
            if not df_anio.empty:
                cara = df_anio.iloc[-1]
                barata = df_anio.iloc[0]
                st.success(
                    f"En {etiqueta_corte}, el precio más alto se registró en **{cara['region']}** "
                    f"(S/ {cara['precio_soles']:.2f}/kg) y el más bajo en **{barata['region']}** "
                    f"(S/ {barata['precio_soles']:.2f}/kg), reflejando diferencias en cercanía a zonas "
                    "productoras y costos de traslado."
                )
