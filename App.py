import streamlit as st
import math

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Calculadora Balística / Ballistic Calculator",
    layout="wide"
)

# --- DICCIONARIO DE TRADUCCIONES ---
TEXTOS = {
    "Español": {
        "titulo": "Calculadora de Precisión MOA y MRAD",
        "subtitulo": "Cálculo trigonométrico exacto de correcciones angulares y ajuste de torretas.",
        "idioma_label": "Idioma / Language",
        "panel_entrada": "Parámetros de Entrada",
        "panel_resultados": "Resultados y Ajuste",
        "unidad_dist": "Unidad de distancia",
        "unidades_dist_opciones": ["Metros (m)", "Yardas (yd)"],
        "distancia": "Distancia al objetivo",
        "unidad_tam": "Unidad de desviación o tamaño",
        "unidades_tam_opciones": ["Centímetros (cm)", "Milímetros (mm)", "Pulgadas (in)"],
        "tamano": "Desviación del impacto o tamaño del objetivo",
        "torreta": "Valor por clic de la torreta",
        "torreta_opciones": [
            "0.1 MRAD (1 cm a 100 m)",
            "0.05 MRAD (0.5 cm a 100 m)",
            "1/4 MOA (0.25 MOA)",
            "1/8 MOA (0.125 MOA)",
            "1/2 MOA (0.50 MOA)"
        ],
        "mrad_label": "Corrección en MRAD (Milirradianes)",
        "moa_label": "Corrección en MOA (Minutos de Ángulo)",
        "equiv_mrad": "A esta distancia, 1 MRAD equivale a",
        "equiv_moa": "A esta distancia, 1 MOA equivale a",
        "clics_titulo": "Ajuste de Torreta",
        "clics_texto": "Corrección requerida:",
        "clics_unidad": "clics",
        "clics_exacto": "Valor exacto sin redondeo:"
    },
    "English": {
        "titulo": "MOA & MRAD Precision Calculator",
        "subtitulo": "Exact trigonometric calculation for angular corrections and turret adjustments.",
        "idioma_label": "Language / Idioma",
        "panel_entrada": "Input Parameters",
        "panel_resultados": "Results & Turret Adjustment",
        "unidad_dist": "Distance unit",
        "unidades_dist_opciones": ["Meters (m)", "Yards (yd)"],
        "distancia": "Target distance",
        "unidad_tam": "Impact offset or target size unit",
        "unidades_tam_opciones": ["Centimeters (cm)", "Millimeters (mm)", "Inches (in)"],
        "tamano": "Impact offset or target size",
        "torreta": "Turret click value",
        "torreta_opciones": [
            "0.1 MRAD (1 cm at 100 m)",
            "0.05 MRAD (0.5 cm at 100 m)",
            "1/4 MOA (0.25 MOA)",
            "1/8 MOA (0.125 MOA)",
            "1/2 MOA (0.50 MOA)"
        ],
        "mrad_label": "MRAD Correction (Milliradians)",
        "moa_label": "MOA Correction (Minutes of Angle)",
        "equiv_mrad": "At this distance, 1 MRAD equals",
        "equiv_moa": "At this distance, 1 MOA equals",
        "clics_titulo": "Turret Adjustment",
        "clics_texto": "Required correction:",
        "clics_unidad": "clicks",
        "clics_exacto": "Exact unrounded value:"
    }
}

# --- SELECTOR DE IDIOMA EN LA BARRA SUPERIOR ---
col_titulo, col_idioma = st.columns([4, 1])

with col_idioma:
    idioma = st.selectbox("Idioma / Language", ["Español", "English"], label_visibility="collapsed")

t = TEXTOS[idioma]

with col_titulo:
    st.title(t["titulo"])
    st.caption(t["subtitulo"])

st.divider()

# --- ESTRUCTURA PRINCIPAL: IZQUIERDA (ENTRADA) | DERECHA (RESULTADOS) ---
col_izq, col_der = st.columns([1, 1.2], gap="large")

with col_izq:
    with st.container(border=True):
        st.subheader(t["panel_entrada"])
        
        # Selección de distancia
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

        # Selección de tamaño/desviación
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

        # Selección de torreta
        idx_torreta = st.selectbox(
            t["torreta"],
            range(len(t["torreta_opciones"])),
            format_func=lambda x: t["torreta_opciones"][x]
        )

# --- LÓGICA DE CONVERSIÓN Y CÁLCULO ---
# 0: Metros, 1: Yardas
dist_m = distancia if idx_dist == 0 else distancia * 0.9144

# 0: cm, 1: mm, 2: in
if idx_tam == 0:
    tam_m = tamano / 100.0
elif idx_tam == 1:
    tam_m = tamano / 1000.0
else:
    tam_m = tamano * 0.0254

# Ángulo real en radianes
angulo_rad = math.atan(tam_m / dist_m)

# Conversión exacta a MRAD y MOA
mrad_exacto = angulo_rad * 1000.0
moa_exacto = math.degrees(angulo_rad) * 60.0

# Equivalencias lineales a la distancia ingresada (en cm)
valor_1_mrad_cm = (dist_m * math.tan(0.001)) * 100.0
valor_1_moa_cm = (dist_m * math.tan(math.radians(1.0 / 60.0))) * 100.0

# Cálculo de clics según índice seleccionado
if idx_torreta == 0:      # 0.1 MRAD
    clics = mrad_exacto / 0.1
elif idx_torreta == 1:    # 0.05 MRAD
    clics = mrad_exacto / 0.05
elif idx_torreta == 2:    # 1/4 MOA
    clics = moa_exacto / 0.25
elif idx_torreta == 3:    # 1/8 MOA
    clics = moa_exacto / 0.125
else:                     # 1/2 MOA
    clics = moa_exacto / 0.50

# --- PANEL DERECHO: RESULTADOS ---
with col_der:
    with st.container(border=True):
        st.subheader(t["panel_resultados"])
        
        m_col1, m_col2 = st.columns(2)
        
        with m_col1:
            st.metric(
                label=t["mrad_label"],
                value=f"{mrad_exacto:.3f} MRAD"
            )
            st.caption(f"{t['equiv_mrad']} {valor_1_mrad_cm:.2f} cm")
            
        with m_col2:
            st.metric(
                label=t["moa_label"],
                value=f"{moa_exacto:.3f} MOA"
            )
            st.caption(f"{t['equiv_moa']} {valor_1_moa_cm:.2f} cm")

        st.divider()
        
        st.markdown(f"**{t['clics_titulo']}**")
        st.info(
            f"{t['clics_texto']} **{round(clics)} {t['clics_unidad']}**  \n"
            f"{t['clics_exacto']} {clics:.2f} {t['clics_unidad']}"
        )
