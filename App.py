import streamlit as st
import math
import plotly.graph_objects as go
import os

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
    initial_sidebar_state="collapsed"
)

# --- CSS PARA ESTILOS, MODO OSCURO, COLUMNAS CON SCROLL INDEPENDIENTE Y BOTONES ---
st.markdown("""
    <style>
        /* Ocultar barra superior nativa de Streamlit por completo */
        [data-testid="stHeader"] {
            display: none !important;
        }
        /* Fondo negro monocromático para toda la aplicación */
        .stApp {
            background-color: #000000;
            color: #ffffff;
        }
        /* Ajuste general del contenedor principal */
        .block-container {
            padding-top: 2rem;
            padding-left: 2rem;
            padding-right: 2rem;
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
        
        /* Botones de más y menos: el brillo solo ocurre al presionar (:active) y se quita al soltar */
        [data-testid="stNumberInput"] button {
            color: #888888 !important;
            background-color: transparent !important;
            border: 1px solid transparent !important;
            transition: background-color 0.1s ease, color 0.1s ease;
        }
        [data-testid="stNumberInput"] button:hover {
            color: #ffffff !important;
            background-color: rgba(255, 255, 255, 0.05) !important;
            border-color: #444444 !important;
        }
        [data-testid="stNumberInput"] button:active {
            color: #ffffff !important;
            background-color: rgba(255, 255, 255, 0.2) !important;
            border-color: #ffffff !important;
            box-shadow: 0 0 10px rgba(255, 255, 255, 0.8) !important;
        }
        [data-testid="stNumberInput"] button:focus {
            outline: none !important;
            box-shadow: none !important;
        }
    </style>
""", unsafe_allow_html=True)

# --- DICCIONARIO DE TRADUCCIONES ---
TEXTOS = {
    "Español": {
        "idioma_label": "Idioma / Language",
        "idioma_help": "Selecciona el idioma de la interfaz y las descripciones.",
        "titulo": "Calculadora de Precisión MOA y MRAD",
        "subtitulo": "Cálculo trigonométrico exacto y simulación de trayectoria.",
        "panel_entrada": "Parámetros",
        "panel_resultados": "Resultados y Ajuste",
        "unidad_dist": "Unidad de distancia",
        "unidad_dist_help": "Elige si la distancia al objetivo se mide en metros (m) o yardas (yd).",
        "unidades_dist_opciones": ["Metros (m)", "Yardas (yd)"],
        "distancia": "Distancia al objetivo",
        "distancia_help": "Distancia en línea recta desde el punto de disparo hasta el objetivo.",
        "unidad_tam": "Unidad de desviación",
        "unidad_tam_help": "Unidad de medida usada para la desviación del impacto o el tamaño del objetivo.",
        "unidades_tam_opciones": ["Centímetros (cm)", "Milímetros (mm)", "Pulgadas (in)"],
        "tamano": "Desviación o tamaño",
        "tamano_help": "Separación entre el punto de impacto y el punto de mira, o tamaño total del objetivo/grupo.",
        "torreta": "Valor por clic",
        "torreta_help": "Cuánto cambia el punto de impacto en la mira por cada clic de la torreta.",
        "torreta_opciones": [
            "0.1 MRAD (1 cm a 100 m)",
            "0.05 MRAD (0.5 cm a 100 m)",
            "1/4 MOA (0.25 MOA)",
            "1/8 MOA (0.125 MOA)",
            "1/2 MOA (0.50 MOA)"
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
        "punto_impacto": "Impacto"
    },
    "English": {
        "idioma_label": "Idioma / Language",
        "idioma_help": "Select the language for the interface and parameter descriptions.",
        "titulo": "MOA & MRAD Precision Calculator",
        "subtitulo": "Exact trigonometric calculation and trajectory simulation.",
        "panel_entrada": "Parameters",
        "panel_resultados": "Results & Adjustment",
        "unidad_dist": "Distance unit",
        "unidad_dist_help": "Choose whether target distance is measured in meters (m) or yards (yd).",
        "unidades_dist_opciones": ["Meters (m)", "Yards (yd)"],
        "distancia": "Target distance",
        "distancia_help": "Straight-line distance from the firing position to the target.",
        "unidad_tam": "Offset unit",
        "unidad_tam_help": "Unit of measurement used for impact offset or target/group size.",
        "unidades_tam_opciones": ["Centimeters (cm)", "Millimeters (mm)", "Inches (in)"],
        "tamano": "Impact offset or size",
        "tamano_help": "Distance between the point of impact and point of aim, or the target/group size.",
        "torreta": "Turret click value",
        "torreta_help": "How much the point of impact shifts per single click of your scope turret.",
        "torreta_opciones": [
            "0.1 MRAD (1 cm at 100 m)",
            "0.05 MRAD (0.5 cm at 100 m)",
            "1/4 MOA (0.25 MOA)",
            "1/8 MOA (0.125 MOA)",
            "1/2 MOA (0.50 MOA)"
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
        "punto_impacto": "Impact"
    }
}

# --- DISEÑO DE DOS COLUMNAS FIJAS ---
col_param, col_main = st.columns([1, 4], gap="large")

with col_param:
    with st.container(border=True):
        idioma_previo = st.session_state.get("idioma", "Español")
        t_init = TEXTOS[idioma_previo]
        idioma = st.selectbox(
            t_init["idioma_label"],
            ["Español", "English"],
            key="idioma",
            help=t_init["idioma_help"]
        )
        t = TEXTOS[idioma]
        
        st.divider()
        st.header(t["panel_entrada"])
        
        idx_dist = st.selectbox(
            t["unidad_dist"],
            range(len(t["unidades_dist_opciones"])),
            format_func=lambda x: t["unidades_dist_opciones"][x],
            help=t["unidad_dist_help"]
        )
        distancia = st.number_input(
            t["distancia"],
            min_value=1.0,
            value=100.0,
            step=10.0,
            help=t["distancia_help"]
        )

        idx_tam = st.selectbox(
            t["unidad_tam"],
            range(len(t["unidades_tam_opciones"])),
            format_func=lambda x: t["unidades_tam_opciones"][x],
            help=t["unidad_tam_help"]
        )
        tamano = st.number_input(
            t["tamano"],
            min_value=0.0,
            value=10.0,
            step=0.5,
            help=t["tamano_help"]
        )

        idx_torreta = st.selectbox(
            t["torreta"],
            range(len(t["torreta_opciones"])),
            format_func=lambda x: t["torreta_opciones"][x],
            help=t["torreta_help"]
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

valor_1_mrad_cm = (dist_m * math.tan(0.001)) * 100.0
valor_1_moa_cm = (dist_m * math.tan(math.radians(1.0 / 60.0))) * 100.0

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

with col_main:
    # --- PANEL PRINCIPAL ---
    st.title(t["titulo"])
    st.caption(t["subtitulo"])

    # --- 1. GRÁFICA PROFESIONAL ARRIBA ---
    num_puntos = 80
    x_vals = [distancia * (i / (num_puntos - 1)) for i in range(num_puntos)]
    y_vals = [tamano * ((i / (num_puntos - 1)) ** 1.3) for i in range(num_puntos)]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=[0, distancia],
        y=[0, 0],
        mode="lines",
        name=t["linea_mira"],
        line=dict(color="#333333", width=1.5, dash="dot")
    ))

    fig.add_trace(go.Scatter(
        x=x_vals,
        y=y_vals,
        mode="lines",
        name=t["trayectoria_proyectil"],
        line=dict(color="#ffffff", width=2.5, shape="spline"),
        fill="tonexty",
        fillcolor="rgba(255, 255, 255, 0.02)"
    ))

    fig.add_trace(go.Scatter(
        x=[0, distancia],
        y=[0, tamano],
        mode="markers+text",
        name=t["punto_impacto"],
        marker=dict(size=[8, 11], color=["#555555", "#ffffff"], symbol=["circle", "x-thin"], line=dict(width=2, color="#000000")),
        text=[t["punto_origen"], f"{tamano} {unidad_tam_corta} ({mrad_exacto:.2f} MRAD)"],
        textposition=["top right", "top left"],
        textfont=dict(size=11, color="#bbbbbb"),
        showlegend=False
    ))

    margen_y = max(tamano * 1.4, 5.0)

    fig.update_layout(
        paper_bgcolor="#000000",
        plot_bgcolor="#000000",
        font=dict(color="#aaaaaa", family="sans-serif", size=11),
        xaxis_title=dict(text=f"{t['eje_x']} ({unidad_dist_corta})", font=dict(size=11, color="#ffffff")),
        yaxis_title=dict(text=f"{t['eje_y']} ({unidad_tam_corta})", font=dict(size=11, color="#ffffff")),
        yaxis=dict(range=[-margen_y * 0.2, margen_y], gridcolor="#111111", zerolinecolor="#262626", showspikes=False),
        xaxis=dict(range=[-distancia * 0.02, distancia * 1.06], gridcolor="#111111", showspikes=False),
        height=270,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10, color="#aaaaaa")),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#121212", font=dict(color="#ffffff", size=12))
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # --- 2. RESULTADOS DEBAJO DE LA GRÁFICA ---
    r_col1, r_col2, r_col3 = st.columns(3)

    with r_col1:
        with st.container(border=True):
            st.metric(
                label=t["mrad_label"],
                value=f"{mrad_exacto:.3f} MRAD"
            )
            st.caption(f"{t['equiv_mrad']} {valor_1_mrad_cm:.2f} cm")
                
    with r_col2:
        with st.container(border=True):
            st.metric(
                label=t["moa_label"],
                value=f"{moa_exacto:.3f} MOA"
            )
            st.caption(f"{t['equiv_moa']} {valor_1_moa_cm:.2f} cm")

    with r_col3:
        with st.container(border=True):
            st.metric(
                label=t["clics_titulo"],
                value=f"{round(clics)} {t['clics_unidad']}"
            )
            st.caption(f"{t['clics_exacto']} {clics:.2f}")
```[cite: 1]

### Cambios realizados:
* Se añadieron las claves `*_help` en `TEXTOS["Español"]` y `TEXTOS["English"]` para cada parámetro de entrada[cite: 1].
* Se pasó `help=...` a los controles de **Idioma**, **Unidad de distancia**, **Distancia al objetivo**, **Unidad de desviación**, **Desviación o tamaño** y **Valor por clic**, para que Streamlit muestre automáticamente el ícono `?` y su explicación en el idioma seleccionado[cite: 1].
