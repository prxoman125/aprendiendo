import math
import os
import plotly.graph_objects as go
import streamlit as st

# --- FORZAR MODO OSCURO NATIVO DE STREAMLIT AL INICIO ---
os.makedirs(".streamlit", exist_ok=True)
config_path = os.path.join(".streamlit", "config.toml")
if not os.path.exists(config_path):
  with open(config_path, "w") as f:
    f.write('[theme]\nbase = "dark"\n')

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Calculadora Balística / Ballistic Calculator",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CSS PARA ESTILOS, BOTONES, MODO OSCURO Y BOTÓN DE SIDEBAR FLOTANTE ---
st.markdown(
    """
    <style>
        /* Ocultar barra superior pero mantener visible el botón de colapsar/expandir el sidebar */
        [data-testid="stHeader"] {
            background-color: transparent !important;
            visibility: hidden;
        }
        /* Botón flotante para abrir/cerrar el sidebar siempre disponible */
        [data-testid="collapsedControl"] {
            visibility: visible !important;
            display: flex !important;
            position: fixed !important;
            top: 12px !important;
            left: 12px !important;
            z-index: 999999 !important;
            background-color: #121212 !important;
            border: 1px solid #333333 !important;
            border-radius: 6px;
            color: #ffffff !important;
        }
        [data-testid="collapsedControl"]:hover {
            border-color: #ffffff !important;
            background-color: #262626 !important;
        }

        /* Ancho del sidebar al 20% y fondo oscuro */
        [data-testid="stSidebar"] {
            min-width: 20vw;
            max-width: 20vw;
            background-color: #0b0b0b;
        }
        /* Fondo negro monocromático para toda la aplicación */
        .stApp {
            background-color: #000000;
            color: #ffffff;
        }
        /* Subir el bloque principal un 10% más arriba */
        .block-container {
            margin-top: -10vh;
        }
        /* Ajuste de contenedores y textos */
        div[data-testid="stContainer"] {
            background-color: #121212;
            border: 1px solid #262626 !important;
            border-radius: 8px;
        }
        h1, h2, h3, h4, h5, h6, p, span, label {
            color: #ffffff !important;
        }
        /* Botones de más y menos: tono base oscuro y brillo blanco al interactuar */
        [data-testid="stNumberInput"] button {
            color: #888888 !important;
            background-color: transparent !important;
            border: 1px solid transparent !important;
            transition: all 0.2s ease;
        }
        [data-testid="stNumberInput"] button:hover, 
        [data-testid="stNumberInput"] button:active,
        [data-testid="stNumberInput"] button:focus {
            color: #ffffff !important;
            background-color: rgba(255, 255, 255, 0.08) !important;
            border-color: #ffffff !important;
            box-shadow: 0 0 8px rgba(255, 255, 255, 0.5) !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- DICCIONARIO DE TRADUCCIONES ---
TEXTOS = {
    "Español": {
        "titulo": "Calculadora de Precisión MOA y MRAD",
        "subtitulo": "Cálculo trigonométrico exacto y simulación de trayectoria.",
        "panel_entrada": "Parámetros",
        "panel_resultados": "Resultados y Ajuste",
        "unidad_dist": "Unidad de distancia",
        "unidades_dist_opciones": ["Metros (m)", "Yardas (yd)"],
        "distancia": "Distancia al objetivo",
        "unidad_tam": "Unidad de desviación",
        "unidades_tam_opciones": [
            "Centímetros (cm)",
            "Milímetros (mm)",
            "Pulgadas (in)",
        ],
        "tamano": "Desviación o tamaño",
        "torreta": "Valor por clic",
        "torreta_opciones": [
            "0.1 MRAD (1 cm a 100 m)",
            "0.05 MRAD (0.5 cm a 100 m)",
            "1/4 MOA (0.25 MOA)",
            "1/8 MOA (0.125 MOA)",
            "1/2 MOA (0.50 MOA)",
        ],
        "mrad_label": "Corrección MRAD",
        "moa_label": "Corrección MOA",
        "equiv_mrad": "1 MRAD =",
        "equiv_moa": "1 MOA =",
        "clics_titulo": "Ajuste de Torreta",
        "clics_texto": "Corrección requerida:",
        "clics_unidad": "clics",
        "clics_exacto": "Exacto:",
        "grafica_titulo": "Simulación Profesional de Trayectoria",
        "eje_x": "Distancia",
        "eje_y": "Desviación",
        "linea_mira": "Línea de mira",
        "trayectoria_proyectil": "Trayectoria del proyectil",
        "punto_origen": "Origen",
        "punto_impacto": "Impacto",
    },
    "English": {
        "titulo": "MOA & MRAD Precision Calculator",
        "subtitulo": "Exact trigonometric calculation and trajectory simulation.",
        "panel_entrada": "Parameters",
        "panel_resultados": "Results & Adjustment",
        "unidad_dist": "Distance unit",
        "unidades_dist_opciones": ["Meters (m)", "Yards (yd)"],
        "distancia": "Target distance",
        "unidad_tam": "Offset unit",
        "unidades_tam_opciones": [
            "Centimeters (cm)",
            "Millimeters (mm)",
            "Inches (in)",
        ],
        "tamano": "Impact offset or size",
        "torreta": "Turret click value",
        "torreta_opciones": [
            "0.1 MRAD (1 cm at 100 m)",
            "0.05 MRAD (0.5 cm at 100 m)",
            "1/4 MOA (0.25 MOA)",
            "1/8 MOA (0.125 MOA)",
            "1/2 MOA (0.50 MOA)",
        ],
        "mrad_label": "MRAD Correction",
        "moa_label": "MOA Correction",
        "equiv_mrad": "1 MRAD =",
        "equiv_moa": "1 MOA =",
        "clics_titulo": "Turret Adjustment",
        "clics_texto": "Required correction:",
        "clics_unidad": "clicks",
        "clics_exacto": "Exact:",
        "grafica_titulo": "Professional Trajectory Simulation",
        "eje_x": "Distance",
        "eje_y": "Offset",
        "linea_mira": "Line of sight",
        "trayectoria_proyectil": "Projectile trajectory",
        "punto_origen": "Origin",
        "punto_impacto": "Impact",
    },
}

# --- BARRA LATERAL DESLIZABLE (SIDEBAR): PARÁMETROS (20%) ---
with st.sidebar:
  idioma = st.selectbox("Idioma / Language", ["Español", "English"])
  t = TEXTOS[idioma]

  st.divider()
  st.header(t["panel_entrada"])

  idx_dist = st.selectbox(
      t["unidad_dist"],
      range(len(t["unidades_dist_opciones"])),
      format_func=lambda x: t["unidades_dist_opciones"][x],
  )
  distancia = st.number_input(
      t["distancia"], min_value=1.0, value=100.0, step=10.0
  )

  idx_tam = st.selectbox(
      t["unidad_tam"],
      range(len(t["unidades_tam_opciones"])),
      format_func=lambda x: t["unidades_tam_opciones"][x],
  )
  tamano = st.number_input(t["tamano"], min_value=0.0, value=10.0, step=0.5)

  idx_torreta = st.selectbox(
      t["torreta"],
      range(len(t["torreta_opciones"])),
      format_func=lambda x: t["torreta_opciones"][x],
  )

# --- LÓGICA DE CÁLCULO ---
dist_m = distancia if idx_dist == 0 else distancia * 0.9144
unidad_dist_corta = "m" if idx_dist == 0 else "yd"

if idx_tam == 0:
  tam_m = tamano / 100.0
  unidad_tam_corta = "cm"
elif idx_tam == 1:
  tam_m = tamano / 1000.0
  unidad_tam_corta = "mm"
else:
  tam_m = tamano * 0.0254
  unidad_tam_corta = "in"

angulo_rad = math.atan(tam_m / dist_m)
mrad_exacto = angulo_rad * 1000.0
moa_exacto = math.degrees(angulo_rad) * 60.0

valor_1_mrad_cm = dist_m * math.tan(0.001) * 100.0
valor_1_moa_cm = dist_m * math.tan(math.radians(1.0 / 60.0)) * 100.0

if idx_torreta == 0:
  clics = mrad_exacto / 0.1
elif idx_torreta == 1:
  clics = mrad_exacto / 0.05
elif idx_torreta == 2:
  clics = moa_exacto / 0.25
elif idx_torreta == 3:
  clics = moa_exacto / 0.125
else:
  clics = moa_exacto / 0.50

# --- PANEL PRINCIPAL ---
st.title(t["titulo"])
st.caption(t["subtitulo"])

# --- 1. GRÁFICA PROFESIONAL ARRIBA CON CUADRÍCULAS SUTILES ---
num_puntos = 80
x_vals = [distancia * (i / (num_puntos - 1)) for i in range(num_puntos)]
y_vals = [tamano * ((i / (num_puntos - 1)) ** 1.3) for i in range(num_puntos)]

fig = go.Figure()

# Línea de mira base (referencia)
fig.add_trace(
    go.Scatter(
        x=[0, distancia],
        y=[0, 0],
        mode="lines",
        name=t["linea_mira"],
        line=dict(color="#333333", width=1.5, dash="dot"),
    )
)

# Trayectoria suavizada con estilo profesional (spline)
fig.add_trace(
    go.Scatter(
        x=x_vals,
        y=y_vals,
        mode="lines",
        name=t["trayectoria_proyectil"],
        line=dict(color="#ffffff", width=2.5, shape="spline"),
        fill="tonexty",
        fillcolor="rgba(255, 255, 255, 0.02)",
    )
)

# Puntos de origen e impacto con diseño estilizado
fig.add_trace(
    go.Scatter(
        x=[0, distancia],
        y=[0, tamano],
        mode="markers+text",
        name=t["punto_impacto"],
        marker=dict(
            size=[8, 11],
            color=["#555555", "#ffffff"],
            symbol=["circle", "x-thin"],
            line=dict(width=2, color="#000000"),
        ),
        text=[
            t["punto_origen"],
            f"{tamano} {unidad_tam_corta} ({mrad_exacto:.2f} MRAD)",
        ],
        textposition=["top right", "top left"],
        textfont=dict(size=11, color="#bbbbbb"),
        showlegend=False,
    )
)

margen_y = max(tamano * 1.4, 5.0)

fig.update_layout(
    paper_bgcolor="#000000",
    plot_bgcolor="#000000",
    font=dict(color="#aaaaaa", family="sans-serif", size=11),
    xaxis_title=dict(
        text=f"{t['eje_x']} ({unidad_dist_corta})",
        font=dict(size=11, color="#ffffff"),
    ),
    yaxis_title=dict(
        text=f"{t['eje_y']} ({unidad_tam_corta})",
        font=dict(size=11, color="#ffffff"),
    ),
    yaxis=dict(
        range=[-margen_y * 0.2, margen_y],
        gridcolor="#111111",
        zerolinecolor="#262626",
        showspikes=False,
    ),
    xaxis=dict(
        range=[-distancia * 0.02, distancia * 1.06],
        gridcolor="#111111",
        showspikes=False,
    ),
    height=270,
    margin=dict(l=10, r=10, t=10, b=10),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1,
        font=dict(size=10, color="#aaaaaa"),
    ),
    hovermode="x unified",
    hoverlabel=dict(bgcolor="#121212", font=dict(color="#ffffff", size=12)),
)

st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

# --- 2. RESULTADOS DEBAJO DE LA GRÁFICA ---
r_col1, r_col2, r_col3 = st.columns(3)

with r_col1:
  with st.container(border=True):
    st.metric(label=t["mrad_label"], value=f"{mrad_exacto:.3f} MRAD")
    st.caption(f"{t['equiv_mrad']} {valor_1_mrad_cm:.2f} cm")

with r_col2:
  with st.container(border=True):
    st.metric(label=t["moa_label"], value=f"{moa_exacto:.3f} MOA")
    st.caption(f"{t['equiv_moa']} {valor_1_moa_cm:.2f} cm")

with r_col3:
  with st.container(border=True):
    st.metric(
        label=t["clics_titulo"], value=f"{round(clics)} {t['clics_unidad']}"
    )
    st.caption(f"{t['clics_exacto']} {clics:.2f}")
