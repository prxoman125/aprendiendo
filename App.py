import math
import plotly.graph_objects as go
import streamlit as st

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Calculadora Balística / Ballistic Calculator",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CSS PARA FIJAR EL ANCHO DE LA BARRA LATERAL AL 25% ---
st.markdown(
    """
    <style>
        [data-testid="stSidebar"] {
            min-width: 25vw;
            max-width: 25vw;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- DICCIONARIO DE TRADUCCIONES ---
TEXTOS = {
    "Español": {
        "titulo": "Calculadora de Precisión MOA y MRAD",
        "subtitulo": "Cálculo trigonométrico exacto de correcciones angulares, ajuste de torretas y simulación de trayectoria.",
        "idioma_label": "Idioma / Language",
        "panel_entrada": "Parámetros de Entrada",
        "panel_resultados": "Resultados y Ajuste",
        "unidad_dist": "Unidad de distancia",
        "unidades_dist_opciones": ["Metros (m)", "Yardas (yd)"],
        "distancia": "Distancia al objetivo",
        "unidad_tam": "Unidad de desviación o tamaño",
        "unidades_tam_opciones": [
            "Centímetros (cm)",
            "Milímetros (mm)",
            "Pulgadas (in)",
        ],
        "tamano": "Desviación del impacto o tamaño del objetivo",
        "torreta": "Valor por clic de la torreta",
        "torreta_opciones": [
            "0.1 MRAD (1 cm a 100 m)",
            "0.05 MRAD (0.5 cm a 100 m)",
            "1/4 MOA (0.25 MOA)",
            "1/8 MOA (0.125 MOA)",
            "1/2 MOA (0.50 MOA)",
        ],
        "mrad_label": "Corrección en MRAD (Milirradianes)",
        "moa_label": "Corrección en MOA (Minutos de Ángulo)",
        "equiv_mrad": "A esta distancia, 1 MRAD equivale a",
        "equiv_moa": "A esta distancia, 1 MOA equivale a",
        "clics_titulo": "Ajuste de Torreta",
        "clics_texto": "Corrección requerida:",
        "clics_unidad": "clics",
        "clics_exacto": "Valor exacto sin redondeo:",
        "grafica_titulo": "Simulación de Trayectoria y Desviación Angular",
        "eje_x": "Distancia al objetivo",
        "eje_y": "Desviación vertical / lateral",
        "linea_mira": "Línea de mira (0)",
        "trayectoria_proyectil": "Desplazamiento del proyectil",
        "punto_origen": "Origen (Tirador)",
        "punto_impacto": "Impacto / Objetivo",
    },
    "English": {
        "titulo": "MOA & MRAD Precision Calculator",
        "subtitulo": "Exact trigonometric calculation for angular corrections, turret adjustments, and trajectory simulation.",
        "idioma_label": "Language / Idioma",
        "panel_entrada": "Input Parameters",
        "panel_resultados": "Results & Turret Adjustment",
        "unidad_dist": "Distance unit",
        "unidades_dist_opciones": ["Meters (m)", "Yards (yd)"],
        "distancia": "Target distance",
        "unidad_tam": "Impact offset or target size unit",
        "unidades_tam_opciones": [
            "Centimeters (cm)",
            "Millimeters (mm)",
            "Inches (in)",
        ],
        "tamano": "Impact offset or target size",
        "torreta": "Turret click value",
        "torreta_opciones": [
            "0.1 MRAD (1 cm at 100 m)",
            "0.05 MRAD (0.5 cm at 100 m)",
            "1/4 MOA (0.25 MOA)",
            "1/8 MOA (0.125 MOA)",
            "1/2 MOA (0.50 MOA)",
        ],
        "mrad_label": "MRAD Correction (Milliradians)",
        "moa_label": "MOA Correction (Minutes of Angle)",
        "equiv_mrad": "At this distance, 1 MRAD equals",
        "equiv_moa": "At this distance, 1 MOA equals",
        "clics_titulo": "Turret Adjustment",
        "clics_texto": "Required correction:",
        "clics_unidad": "clicks",
        "clics_exacto": "Exact unrounded value:",
        "grafica_titulo": "Trajectory & Angular Offset Simulation",
        "eje_x": "Target distance",
        "eje_y": "Vertical / lateral offset",
        "linea_mira": "Line of sight (0)",
        "trayectoria_proyectil": "Projectile displacement",
        "punto_origen": "Origin (Shooter)",
        "punto_impacto": "Impact / Target",
    },
}

# --- BARRA LATERAL DESLIZABLE (SIDEBAR): PARÁMETROS DE ENTRADA ---
with st.sidebar:
  idioma = st.selectbox("Idioma / Language", ["Español", "English"])
  t = TEXTOS[idioma]

  st.divider()
  st.header(t["panel_entrada"])

  # Selección de distancia
  idx_dist = st.selectbox(
      t["unidad_dist"],
      range(len(t["unidades_dist_opciones"])),
      format_func=lambda x: t["unidades_dist_opciones"][x],
  )
  distancia = st.number_input(
      t["distancia"], min_value=1.0, value=100.0, step=10.0
  )

  # Selección de tamaño/desviación
  idx_tam = st.selectbox(
      t["unidad_tam"],
      range(len(t["unidades_tam_opciones"])),
      format_func=lambda x: t["unidades_tam_opciones"][x],
  )
  tamano = st.number_input(t["tamano"], min_value=0.0, value=10.0, step=0.5)

  # Selección de torreta
  idx_torreta = st.selectbox(
      t["torreta"],
      range(len(t["torreta_opciones"])),
      format_func=lambda x: t["torreta_opciones"][x],
  )

# --- LÓGICA DE CONVERSIÓN Y CÁLCULO ---
# 0: Metros, 1: Yardas
dist_m = distancia if idx_dist == 0 else distancia * 0.9144
unidad_dist_corta = "m" if idx_dist == 0 else "yd"

# 0: cm, 1: mm, 2: in
if idx_tam == 0:
  tam_m = tamano / 100.0
  unidad_tam_corta = "cm"
elif idx_tam == 1:
  tam_m = tamano / 1000.0
  unidad_tam_corta = "mm"
else:
  tam_m = tamano * 0.0254
  unidad_tam_corta = "in"

# Ángulo real en radianes
angulo_rad = math.atan(tam_m / dist_m)

# Conversión exacta a MRAD y MOA
mrad_exacto = angulo_rad * 1000.0
moa_exacto = math.degrees(angulo_rad) * 60.0

# Equivalencias lineales a la distancia ingresada (en cm)
valor_1_mrad_cm = dist_m * math.tan(0.001) * 100.0
valor_1_moa_cm = dist_m * math.tan(math.radians(1.0 / 60.0)) * 100.0

# Cálculo de clics según índice seleccionado
if idx_torreta == 0:  # 0.1 MRAD
  clics = mrad_exacto / 0.1
elif idx_torreta == 1:  # 0.05 MRAD
  clics = mrad_exacto / 0.05
elif idx_torreta == 2:  # 1/4 MOA
  clics = moa_exacto / 0.25
elif idx_torreta == 3:  # 1/8 MOA
  clics = moa_exacto / 0.125
else:  # 1/2 MOA
  clics = moa_exacto / 0.50

# --- PANEL PRINCIPAL (DERECHA): TÍTULO, RESULTADOS Y GRÁFICA ---
st.title(t["titulo"])
st.caption(t["subtitulo"])
st.divider()

with st.container(border=True):
  st.subheader(t["panel_resultados"])

  m_col1, m_col2, m_col3 = st.columns(3)

  with m_col1:
    st.metric(label=t["mrad_label"], value=f"{mrad_exacto:.3f} MRAD")
    st.caption(f"{t['equiv_mrad']} {valor_1_mrad_cm:.2f} cm")

  with m_col2:
    st.metric(label=t["moa_label"], value=f"{moa_exacto:.3f} MOA")
    st.caption(f"{t['equiv_moa']} {valor_1_moa_cm:.2f} cm")

  with m_col3:
    st.metric(
        label=t["clics_titulo"], value=f"{round(clics)} {t['clics_unidad']}"
    )
    st.caption(f"{t['clics_exacto']} {clics:.2f} {t['clics_unidad']}")

# --- GRÁFICA DE SIMULACIÓN DEL PROYECTIL ---
st.subheader(t["grafica_titulo"])

# Generación de puntos para la curva de trayectoria
num_puntos = 60
x_vals = [distancia * (i / (num_puntos - 1)) for i in range(num_puntos)]
y_vals = [tamano * ((i / (num_puntos - 1)) ** 1.3) for i in range(num_puntos)]

fig = go.Figure()

# 1. Línea de referencia (Línea de mira / Eje 0)
fig.add_trace(
    go.Scatter(
        x=[0, distancia],
        y=[0, 0],
        mode="lines",
        name=t["linea_mira"],
        line=dict(color="gray", width=2, dash="dash"),
    )
)

# 2. Trayectoria / Desplazamiento del proyectil
fig.add_trace(
    go.Scatter(
        x=x_vals,
        y=y_vals,
        mode="lines",
        name=t["trayectoria_proyectil"],
        line=dict(color="#FF4B4B", width=3),
        fill="tonexty",
        fillcolor="rgba(255, 75, 75, 0.1)",
    )
)

# 3. Marcadores de Origen e Impacto
fig.add_trace(
    go.Scatter(
        x=[0, distancia],
        y=[0, tamano],
        mode="markers+text",
        name=t["punto_impacto"],
        marker=dict(
            size=[10, 12], color=["#1f77b4", "#FF4B4B"], symbol=["circle", "x"]
        ),
        text=[
            t["punto_origen"],
            f"{tamano} {unidad_tam_corta} ({mrad_exacto:.2f} MRAD)",
        ],
        textposition=["top right", "top left"],
        showlegend=False,
    )
)

# Ajuste visual del eje Y para que se aprecie bien incluso cuando la desviación es 0
margen_y = max(tamano * 1.35, 5.0)

fig.update_layout(
    xaxis_title=f"{t['eje_x']} ({unidad_dist_corta})",
    yaxis_title=f"{t['eje_y']} ({unidad_tam_corta})",
    yaxis=dict(range=[-margen_y * 0.25, margen_y]),
    xaxis=dict(range=[-distancia * 0.03, distancia * 1.08]),
    height=420,
    margin=dict(l=20, r=20, t=30, b=20),
    legend=dict(
        orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
    ),
    hovermode="x unified",
)

# Se agregó config={'displayModeBar': False} para ocultar la barra flotante de Plotly (zoom, pan, etc.)
st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
