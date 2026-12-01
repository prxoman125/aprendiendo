import streamlit as st
import math

# Configuración de la página
st.set_page_config(
    page_title="Calculadora Balística MOA y MRAD",
    page_icon="🎯",
    layout="centered"
)

st.title("🎯 Calculadora Precisa de MOA y MRAD")
st.write("Ingresa la distancia y el tamaño o desviación del impacto para obtener las correcciones angulares exactas.")

# --- ENTRADA DE DATOS ---
st.header("1. Parámetros de Tiro")
col1, col2 = st.columns(2)

with col1:
    unidad_dist = st.selectbox("Unidad de distancia:", ["Metros (m)", "Yardas (yd)"])
    distancia = st.number_input("Distancia al objetivo:", min_value=1.0, value=100.0, step=10.0)

with col2:
    unidad_tam = st.selectbox("Unidad de desviación / tamaño:", ["Centímetros (cm)", "Milímetros (mm)", "Pulgadas (in)"])
    tamano = st.number_input("Tamaño o desviación del impacto:", min_value=0.0, value=10.0, step=0.5)

# --- CONVERSIÓN A METROS (ESTÁNDAR INTERNO) ---
# Convertir distancia a metros
if unidad_dist == "Metros (m)":
    dist_m = distancia
else:
    dist_m = distancia * 0.9144

# Convertir tamaño/desviación a metros
if unidad_tam == "Centímetros (cm)":
    tam_m = tamano / 100.0
elif unidad_tam == "Milímetros (mm)":
    tam_m = tamano / 1000.0
else:
    tam_m = tamano * 0.0254

# --- CÁLCULOS TRIGONOMÉTRICOS EXACTOS ---
# Ángulo en radianes: atan(opuesto / adyacente)
angulo_rad = math.atan(tam_m / dist_m)

# MRAD exactos (1 rad = 1000 mrad)
mrad_exacto = angulo_rad * 1000.0

# MOA exactos (1 rad = (180 / pi) * 60 MOA)
moa_exacto = math.degrees(angulo_rad) * 60.0

# --- RESULTADOS ---
st.divider()
st.header("2. Resultados Angulares")

res_col1, res_col2 = st.columns(2)

with res_col1:
    st.metric(label="MRAD (Milirradianes)", value=f"{mrad_exacto:.3f} MRAD")
    st.caption(f"A esta distancia, 1 MRAD = {(dist_m * math.tan(0.001)) * 100:.2f} cm")

with res_col2:
    st.metric(label="MOA (Minutos de Ángulo)", value=f"{moa_exacto:.3f} MOA")
    st.caption(f"A esta distancia, 1 MOA = {(dist_m * math.tan(math.radians(1/60))) * 100:.2f} cm")

# --- CONVERSOR DE CLICS PARA TORRETAS ---
st.divider()
st.header("3. Ajuste de Clics en Visor")

torreta = st.selectbox(
    "Valor por clic de tu visor:",
    [
        "0.1 MRAD (1 cm a 100 m)",
        "0.05 MRAD (0.5 cm a 100 m)",
        "1/4 MOA (0.25 MOA)",
        "1/8 MOA (0.125 MOA)",
        "1/2 MOA (0.50 MOA)"
    ]
)

if "0.1 MRAD" in torreta:
    clics = mrad_exacto / 0.1
elif "0.05 MRAD" in torreta:
    clics = mrad_exacto / 0.05
elif "1/4 MOA" in torreta:
    clics = moa_exacto / 0.25
elif "1/8 MOA" in torreta:
    clics = moa_exacto / 0.125
else:
    clics = moa_exacto / 0.5

st.info(f"🔧 **Corrección necesaria:** **{round(clics)} clics** *(valor exacto: {clics:.2f} clics)*")
