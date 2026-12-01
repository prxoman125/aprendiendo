import streamlit as st
import math

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Calculadora Balística Profesional",
    page_icon="🎯",
    layout="wide"
)

# --- DISEÑO MONOCROMÁTICO Y ESTYLOS CSS ---
st.markdown("""
    <style>
        /* Fondo general de la aplicación y tipografía */
        .stApp {
            background-color: #0a0a0a;
            color: #f1f1f1;
        }
        
        /* Ocultar elementos innecesarios de Streamlit para limpieza visual */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}

        /* Contenedores principales (tarjetas) con bordes negros/grises oscuros */
        div.stContainer, div[data-testid="stVerticalBlock"] > div[data-testid="stContainer"] {
            background-color: #121212;
            border: 1px solid #262626;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.5);
        }

        /* Estilo para las métricas */
        div[data-testid="stMetric"] {
            background-color: #1a1a1a;
            border: 1px solid #333333;
            padding: 12px;
            border-radius: 8px;
        }
        
        div[data-testid="stMetricLabel"] {
            color: #a0a0a0 !important;
        }

        div[data-testid="stMetricValue"] {
            color: #ffffff !important;
        }

        /* Inputs y Selectbox personalizados al estilo monocromático */
        .stSelectbox div[data-baseweb="select"] > div, 
        .stNumberInput input {
            background-color: #161616 !important;
            color: #ffffff !important;
            border-color: #333333 !important;
        }

        /* Divisores */
        hr {
            border-color: #262626;
        }
    </style>
""", unsafe_allow_html=True)

# --- DICCIONARIO DE TRADUCCIONES ---
TEXTOS = {
    "Español": {
        "titulo": "SISTEMA DE PRECISIÓN MOA & MRAD",
        "subtitulo": "Cálculo balístico avanzado para correcciones angulares y ajuste de torretas.",
        "panel_entrada": "Parámetros de Entrada",
        "panel_resultados": "Resultados y Ajuste de Torreta",
        "unidad_dist": "Unidad de Distancia",
        "unidades_dist_opciones": ["Metros (m)", "Yardas (yd)"],
        "distancia": "Distancia al Objetivo",
        "unidad_tam": "Unidad de Desviación / Tamaño",
        "unidades_tam_opciones": ["Centímetros (cm)", "Milímetros (mm)", "Pulgadas (in)"],
        "tamano": "Magnitud de Desviación o Blanco",
        "torreta": "Mecánica de la Torreta (Valor por Clic)",
        "torreta_opciones": [
            "0.1 MRAD (1 cm a 100 m)",
            "0.05 MRAD (0.5 cm a 100 m)",
            "1/4 MOA (0.25 MOA)",
            "1/8 MOA (0.125 MOA)",
            "1/2 MOA (0.50 MOA)"
        ],
        "mrad_label": "Corrección MRAD",
        "moa_label": "Corrección MOA",
        "equiv_mrad": "1 MRAD a esta distancia:",
        "equiv_moa": "1 MOA a esta distancia:",
        "clics_titulo": "Ajuste Sugerido",
        "clics_texto": "Corrección recomendada:",
        "clics_unidad": "clics",
        "clics_exacto": "Valor exacto (sin redondear):"
    },
    "English": {
        "titulo": "MOA & MRAD PRECISION SYSTEM",
        "subtitulo": "Advanced ballistic calculation for angular corrections and turret adjustments.",
        "panel_entrada": "Input Parameters",
        "panel_resultados": "Results & Turret Adjustment",
        "unidad_dist": "Distance Unit",
        "unidades_dist_opciones": ["Meters (m)", "Yards (yd)"],
        "distancia": "Target Distance",
        "unidad_tam": "Offset / Size Unit",
        "unidades_tam_opciones": ["Centimeters (cm)", "Millimeters (mm)", "Inches (in)"],
        "tamano": "Impact Offset or Target Size",
        "torreta": "Turret Click Value",
        "torreta_opciones": [
            "0.1 MRAD (1 cm at 100 m)",
            "0.05 MRAD (0.5 cm at 100 m)",
            "1/4 MOA (0.25 MOA)",
            "1/8 MOA (0.125 MOA)",
            "1/2 MOA (0.50 MOA)"
        ],
        "mrad_label": "MRAD Correction",
        "moa_label": "MOA Correction",
        "equiv_mrad": "1 MRAD at this distance:",
        "equiv_moa": "1 MOA at this distance:",
        "clics_titulo": "Suggested Adjustment",
        "clics_texto": "Required correction:",
        "clics_unidad": "clicks",
        "clics_exacto": "Exact unrounded value:"
    }
}

# --- ENCABEZADO Y SELECTOR DE IDIOMA ---
col_head, col_lang = st.columns([4, 1])

with col_lang:
    idioma = st.selectbox("Language", ["Español", "English"], label_visibility="collapsed")

t = TEXTOS[idioma]

with col_head:
    st.markdown(f"### {t['titulo']}")
    st.caption(t['subtitulo'])

st.divider()

# --- ESTRUCTURA PRINCIPAL DE DOS COLUMNAS ---
col_izq, col_der = st.columns([1, 1.2], gap="large")

with col_izq:
    with st.container():
        st.markdown(f"#### {t['panel_entrada']}")
        
        idx_dist = st.selectbox(
            t["unidad_dist"],
            range(len(t["unidades_dist_opciones"])),
            format_func=lambda x: t["unidades_dist_opciones"][x]
        )
        distancia = st.number_input(
            t["distancia"],
            min_value=1.0,
            value=100.0,
            step=10.0
        )

        idx_tam = st.selectbox(
            t["unidad_tam"],
            range(len(t["unidades_tam_opciones"])),
            format_func=lambda x: t["unidades_tam_opciones"][x]
        )
        tamano = st.number_input(
            t["tamano"],
            min_value=0.0,
            value=10.0,
            step=0.5
        )

        idx_torreta = st.selectbox(
            t["torreta"],
            range(len(t["torreta_opciones"])),
            format_func=lambda x: t["torreta_opciones"][x]
        )

# --- NÚCLEO DE CÁLCULO MATEMÁTICO ---
dist_m = distancia if idx_dist == 0 else distancia * 0.9144

if idx_tam == 0:
    tam_m = tamano / 100.0
elif idx_tam == 1:
    tam_m = tamano / 1000.0
else:
    tam_m = tamano * 0.0254

angulo_rad = math.atan(tam_m / dist_m) if dist_m > 0 else 0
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

# --- PANEL DERECHO DE RESULTADOS ---
with col_der:
    with st.container():
        st.markdown(f"#### {t['panel_resultados']}")
        
        m_col1, m_col2 = st.columns(2)
        
        with m_col1:
            st.metric(
                label=t["mrad_label"],
                value=f"{mrad_exacto:.3f}"
            )
            st.caption(f"{t['equiv_mrad']} **{valor_1_mrad_cm:.2f} cm**")
            
        with m_col2:
            st.metric(
                label=t["moa_label"],
                value=f"{moa_exacto:.3f}"
            )
            st.caption(f"{t['equiv_moa']} **{valor_1_moa_cm:.2f} cm**")

        st.divider()
        
        st.markdown(f"**{t['clics_titulo']}**")
        st.code(
            f"{t['clics_texto']} {round(clics)} {t['clics_unidad']}\n"
            f"{t['clics_exacto']} {clics:.2f} {t['clics_unidad']}",
            language="text"
        )
