# Impacto del Fenómeno El Niño en la Agricultura del Perú (2022–2026)

**UNIVERSIDAD NACIONAL AGRARIA LA MOLINA**  
**Curso:** Lenguaje de Programación 2  
**Docente:** Ana Cecilia Vargas Paredes  

**Evaluación 2**  
**Grupo 7 - Aspecto Agrícola**

> **Dashboard publicado:** [Abrir dashboard en Streamlit](https://impacto-agricola-peru.streamlit.app/)

## Pregunta guía

> *¿De qué manera los datos oficiales, entre otros, permiten anticipar, cuantificar y gestionar el impacto del Fenómeno El Niño en las regiones del Perú?*

## Objetivo general
Desarrollar un flujo automatizado de extracción, limpieza, integración y análisis de datos que cruce información oficial climática, económica y agraria del periodo **2022–2026**, con el fin de **anticipar, cuantificar y gestionar** el impacto del Fenómeno El Niño en el sector agrícola de las regiones del Perú presentando los resultados en un dashboard.

## Objetivos específicos

1. **Integrar tres fuentes oficiales** (archivos del MIDAGRI, API del BCRP y registros climáticos de NOAA).   
2. **Evaluar la relación entre el calentamiento marino costero (Niño 1+2) y el desempeño del sector agrícola**, contrastando la temperatura del mar frente a la costa peruana con la variación mensual del PBI Agrícola.
3. **Identificar cultivos y regiones más vulnerables en campo**, comparando la evolución del rendimiento agrícola (`kg/ha`) por departamento entre años neutros (2022, 2024–2025) y episodios de Niño Fuerte (2023 y 2026).
4. **Cuantificar el impacto en las agroexportaciones**, diferenciando el comportamiento del volumen físico exportado (`toneladas`) frente al valor económico generado (`FOB en miles de US$`) en los principales productos agrícolas.
5. **Analizar el traslado del impacto hacia los mercados regionales**, examinando la evolución de los precios promedio al consumidor (`S/ por kg`).

## Fuente de datos
| Fuente | Institución | Qué aporta | Periodo |
|---|---|---|---|
| **Fuente 1** | **MIDAGRI** *(Boletín Agro en Cifras)* | Rendimiento en campo (`kg/ha`), agroexportaciones (volumen y valor FOB) y precios al consumidor por departamento | 2022 – Set 2026 |
| **Fuente 2** | **BCRP** *(API BCRPData)* | Variación mensual del PBI Agrícola y agroexportaciones mensuales en formato JSON | Ene 2022 – Set 2026 |
| **Fuente 3** | **NOAA CPC** *(Índice Niño 1+2)* | Anomalía térmica mensual del mar frente a la costa peruana y clasificación climática | Ene 2022 – Set 2026 |

**Criterio de integración:**
- **NOAA + BCRP** se cruzan mensualmente por `(anio, mes)` usando `pd.merge`, permitiendo alinear la evolución climática con el PBI Agrícola.
- **Contexto climático anual + MIDAGRI** se conectan por `anio` y `region`, contrastando la línea base de 2022, el episodio de El Niño Fuerte en 2023, la recuperación de 2024–2025 y la nueva alerta cálida de 2026 *(enero–setiembre)*.

## Principales hallazgos (2022–2026)

- **Clima y economía:** Las mayores contracciones mensuales del PBI Agrícola —**−15.8 %** en abril de 2023 y **−9.8 %** en setiembre de 2026— coinciden con episodios de **Niño Fuerte** (alcanzando **+4.69 °C** en setiembre de 2026).
- **Vulnerabilidad regional:** El impacto es desigual en el territorio; durante 2023 destacaron las caídas de rendimiento en la sierra sur por déficit hídrico (por ejemplo, en Puno la quinua cayó **−39.4 %** y la papa **−31.5 %**) junto a afectaciones por calor y lluvias en la costa norte.
- **Volumen vs. valor en agroexportaciones:** En 2023 el arándano redujo su volumen exportado en **−25.1 %**, pero la menor oferta elevó su precio internacional e hizo crecer su valor FOB en **+22.8 %**; en contraste, productos como el mango y el café cayeron en ambos indicadores.
- **Precios regionales:** Los alimentos agrícolas presentan brechas marcadas entre departamentos según su cercanía a las zonas de producción y los costos logísticos de abastecimiento.

## Estructura del Repositorio
```text
Ev2-Grupo7/
├── README.md
├── .gitignore
├── requirements.txt
├── Presentacion.pdf
├── extraccion_bcrp.py        # Fuente 2: consulta JSON a la API del BCRP
├── extraccion_clima.py       # Fuente 3: descarga del índice Niño 1+2 (NOAA)
├── integracion_datos.py      # Limpieza y cruce de las tres fuentes
├── dashboard.py              # Dashboard 
├── datos_midagri/            # Fuente 1: archivos y CSVs por año (2022–2026)
├── datos_apis/               # Salidas descargadas de BCRP y NOAA
└── datos_limpios/            # Tablas integradas para el dashboard
```

## Instrucciones de Ejecución
### Opción A — Acceso directo en línea (sin instalar nada)
Abre el dashboard publicado en Streamlit Community Cloud:
- **Enlace:** [Abrir dashboard](https://impacto-agricola-peru.streamlit.app/)

### Opción B — Ejecución en local
**Requisitos previos:** Python 3.10 o superior y Git.

1. **Clonar el repositorio y entrar a la carpeta:**
```bash
git clone https://github.com/alagon-naomi/Ev2-Grupo7.git
cd Ev2-Grupo7
```

2. **Crear y activar el entorno virtual (Windows / PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

*(En macOS o Linux usar: `source .venv/bin/activate`)*

3. **Instalar las dependencias:**
```bash
pip install -r requirements.txt
```

4. **Iniciar el dashboard interactivo:**
```bash
streamlit run dashboard.py
```
El navegador se abrirá automáticamente en `http://localhost:8501`.


## Equipo de Trabajo
| Integrante | Usuario | Rol en el proyecto | Responsabilidades principales | Archivos a cargo |
|---|---|---|---|---|
| **Quinto Pinedo Orlando Alfredo Ruben** | @Rubs-5 | Gestión y limpieza de datos agrarios (Fuente 1) | Recopilación de boletines *Agro en Cifras* del MIDAGRI (2022–2026) y limpieza inicial de rendimiento, agroexportaciones y precios por región. | `datos_midagri/` |
| **Oxsa Quispe Laura Isabel** | @lys-dotcom |Extracción de APIs oficiales (Fuentes 2 y 3) | Desarrollo de scripts de consumo HTTP/JSON para la API del BCRP y descarga/clasificación del índice climático NOAA Niño 1+2. | `extraccion_bcrp.py`, `extraccion_clima.py`, `datos_apis/` |
| **De la Torre Contreras Adolfo Yoel** | @yoelADOLFO0712 |Integración ETL y aseguramiento de calidad | Unificación de las tres fuentes, estandarización de departamentos y cultivos, separación de volumen vs. valor FOB y generación de tablas limpias. | `integracion_datos.py`, `datos_limpios/` |
| **Alagon Vicente Naomi Aracely** | @alagon-naomi |Desarrollo del dashboard y despliegue web | Diseño de visualizaciones interactivas en Streamlit y Plotly, redacción educativa de hallazgos, documentación y publicación en Streamlit Cloud. | `dashboard.py`, `README.md`, `requirements.txt` |
