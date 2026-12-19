import streamlit as st
import streamlit.components.v1 as components
import math
import json
import urllib.request
import urllib.parse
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

# --- CSS PARA ESTILOS, MODO OSCURO Y BOTONES ---
st.markdown("""
    <style>
        [data-testid="stHeader"] {
            display: none !important;
        }
        .stApp {
            background-color: #000000;
            color: #ffffff;
        }
        .block-container {
            padding-top: 2rem;
            padding-left: 2rem;
            padding-right: 2rem;
        }
        div[data-testid="stContainer"] {
            background-color: #121212;
            border: 1px solid #262626 !important;
            border-radius: 8px;
        }
        h1, h2, h3, h4, h5, h6, p, span, label {
            color: #ffffff !important;
        }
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
        "subtitulo": "Modelo balístico con arrastre aerodinámico, atmósfera, viento, inclinación y cero.",
        "panel_entrada": "Parámetros",
        "sec_objetivo": "Objetivo y mira",
        "sec_proyectil": "Proyectil y arrastre",
        "sec_atmosfera": "Atmósfera y viento",
        "sec_tiro_cero": "Ángulo, cero y ajuste",
        "unidad_dist": "Unidad de distancia",
        "unidad_dist_help": "Elige si la distancia al objetivo se mide en metros (m) o yardas (yd).",
        "unidades_dist_opciones": ["Metros (m)", "Yardas (yd)"],
        "distancia": "Distancia al objetivo",
        "distancia_help": "Distancia en línea recta desde el punto de disparo hasta el objetivo.",
        "unidad_tam": "Unidad de desviación",
        "unidad_tam_help": "Unidad de medida usada para desviación, altura de mira o deriva.",
        "unidades_tam_opciones": ["Centímetros (cm)", "Milímetros (mm)", "Pulgadas (in)"],
        "tamano": "Desviación o tamaño ref.",
        "tamano_help": "Referencia visual o límite vertical en la unidad elegida.",
        "altura_mira": "Altura de la mira",
        "altura_mira_help": "Distancia vertical entre el eje del cañón y el centro de la mira.",
        "velocidad_ref": "Velocidad inicial v0 (m/s)",
        "velocidad_ref_help": "Velocidad en boca del cañón (v0); se desacelera a lo largo del vuelo según BC, arrastre y densidad.",
        "bc_label": "Coeficiente balístico (BC)",
        "bc_help": "Capacidad del proyectil para vencer la resistencia del aire (valores típicos: 0.15 a 0.80).",
        "drag_label": "Función de arrastre",
        "drag_help": "G1 para proyectiles de base plana/estándar; G7 para proyectiles aerodinámicos de cola de bote.",
        "drag_opciones": ["G1", "G7"],
        "temp_label": "Temperatura (°C)",
        "temp_help": "Temperatura ambiente; afecta la velocidad del sonido y la densidad del aire.",
        "altitud_label": "Altitud (m s.n.m.)",
        "altitud_help": "Altura sobre el nivel del mar; a mayor altitud el aire es menos denso.",
        "viento_vel_label": "Velocidad del viento (m/s)",
        "viento_vel_help": "Magnitud del viento a lo largo del trayecto.",
        "viento_ang_label": "Ángulo del viento (°)",
        "viento_ang_help": "0° = viento de frente, 90° = viento cruzado desde la derecha, 180° = de cola, 270° = desde la izquierda.",
        "angulo_tiro_label": "Ángulo de tiro (°)",
        "angulo_tiro_help": "Inclinación del disparo (+ sube, - baja); reduce la gravedad efectiva perpendicular en un factor cos(θ).",
        "cero_dist_label": "Distancia de cero",
        "cero_dist_help": "Distancia a la que el proyectil cruza la línea de mira (se calcula el ángulo de elevación real).",
        "dir_ajuste_label": "Dirección de corrección",
        "dir_ajuste_help": "Indica hacia dónde mover el punto de impacto en la mira.",
        "dir_ajuste_opciones": [
            "Arriba / Derecha",
            "Arriba / Izquierda",
            "Abajo / Derecha",
            "Abajo / Izquierda"
        ],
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
        "clics_unidad": "clics",
        "clics_exacto": "Exacto:",
        "eje_x": "Distancia",
        "eje_y": "Desviación vertical",
        "eje_z": "Desviación lateral",
        "vista_perfil": "Vista de perfil (caída, cero e inclinación)",
        "vista_superior": "Vista superior (deriva por viento en vuelo)",
        "linea_mira": "Línea de mira",
        "trayectoria_proyectil": "Trayectoria proyectada",
        "trayectoria_relativa": "Caída neta vs cero",
        "trayectoria_corregida": "Ajuste estimado por clic",
        "desviacion_lateral_serie": "Deriva por viento",
        "proyectil_movil": "Proyectil en vuelo",
        "objetivo_label": "Objetivo",
        "punto_origen": "Origen",
        "punto_impacto": "Impacto",
        "ir_simulacion": "Ir a simulación",
        "ir_simulacion_help": "Abre la vista dedicada a la animación sin mostrar los parámetros.",
        "ir_manual": "Manual de uso",
        "ir_manual_help": "Abre el manual completo con la guía de parámetros, fórmulas y lectura de gráficas.",
        "volver_principal": "Volver a parámetros",
        "sim_titulo": "Simulación de Trayectoria",
        "sim_subtitulo": "Vista dual sincronizada (perfil y superior) con elevación de cero y viento vectorial.",
        "play_label": "Reproducir",
        "pausa_label": "Pausar",
        "reiniciar_label": "Reiniciar",
        "tiempo_vuelo_label": "Tiempo estimado de vuelo",
        "tiempo_vuelo_desc": "Velocidad final estimada:",
        "dist_recorrida_label": "Distancia total",
        "dist_recorrida_desc": "Cero:",
        "desv_final_label": "Caída / Deriva final",
        "desv_final_desc": "Densidad aire:",
        "guia_param_titulo": "Guía rápida de parámetros de entrada",
        "guia_param_subtitulo": "Qué representa cada campo y cómo influye en la trayectoria y los clics.",
        "manual_titulo": "Manual de la Calculadora Balística",
        "manual_subtitulo": "Referencia detallada de parámetros, lectura de resultados, simulación y limitaciones del modelo."
    },
    "English": {
        "idioma_label": "Idioma / Language",
        "idioma_help": "Select the language for the interface and parameter descriptions.",
        "titulo": "MOA & MRAD Precision Calculator",
        "subtitulo": "Ballistic model with drag function, atmosphere, wind, shot angle, and zero.",
        "panel_entrada": "Parameters",
        "sec_objetivo": "Target & optic",
        "sec_proyectil": "Projectile & drag",
        "sec_atmosfera": "Atmosphere & wind",
        "sec_tiro_cero": "Shot angle, zero & adjustment",
        "unidad_dist": "Distance unit",
        "unidad_dist_help": "Choose whether target distance is measured in meters (m) or yards (yd).",
        "unidades_dist_opciones": ["Meters (m)", "Yards (yd)"],
        "distancia": "Target distance",
        "distancia_help": "Straight-line distance from the firing position to the target.",
        "unidad_tam": "Offset unit",
        "unidad_tam_help": "Unit of measurement used for offset, sight height, or wind drift.",
        "unidades_tam_opciones": ["Centimeters (cm)", "Millimeters (mm)", "Inches (in)"],
        "tamano": "Offset / size ref.",
        "tamano_help": "Visual reference or vertical scale boundary in the chosen unit.",
        "altura_mira": "Sight height",
        "altura_mira_help": "Vertical distance between bore centerline and optic centerline.",
        "velocidad_ref": "Muzzle velocity v0 (m/s)",
        "velocidad_ref_help": "Initial velocity (v0); slows down along flight based on BC, drag table, and air density.",
        "bc_label": "Ballistic coefficient (BC)",
        "bc_help": "Projectile ability to overcome air drag (typical values: 0.15 to 0.80).",
        "drag_label": "Drag function",
        "drag_help": "G1 for flat-base/standard projectiles; G7 for boat-tail VLD projectiles.",
        "drag_opciones": ["G1", "G7"],
        "temp_label": "Temperature (°C)",
        "temp_help": "Ambient temperature; affects speed of sound and air density.",
        "altitud_label": "Altitude (m ASL)",
        "altitud_help": "Elevation above sea level; higher altitude means thinner air.",
        "viento_vel_label": "Wind speed (m/s)",
        "viento_vel_help": "Magnitud of wind acting along the trajectory.",
        "viento_ang_label": "Wind angle (°)",
        "viento_ang_help": "0° = headwind, 90° = crosswind from right, 180° = tailwind, 270° = from left.",
        "angulo_tiro_label": "Shot angle (°)",
        "angulo_tiro_help": "Uphill (+)/downhill (-) inclination; scales perpendicular gravity by cos(θ).",
        "cero_dist_label": "Zero distance",
        "cero_dist_help": "Range where the bullet crosses the line of sight (solves actual elevation angle).",
        "dir_ajuste_label": "Correction direction",
        "dir_ajuste_help": "Indicates which direction to adjust impact on the scope.",
        "dir_ajuste_opciones": [
            "Up / Right",
            "Up / Left",
            "Down / Right",
            "Down / Left"
        ],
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
        "clics_unidad": "clicks",
        "clics_exacto": "Exact:",
        "eje_x": "Distance",
        "eje_y": "Vertical offset",
        "eje_z": "Lateral drift",
        "vista_perfil": "Side profile (drop, zero & shot angle)",
        "vista_superior": "Top-down view (in-flight wind drift)",
        "linea_mira": "Line of sight",
        "trayectoria_proyectil": "Projected trajectory",
        "trayectoria_relativa": "Net drop vs zero",
        "trayectoria_corregida": "Estimated click adjustment",
        "desviacion_lateral_serie": "Wind drift",
        "proyectil_movil": "Projectile in flight",
        "objetivo_label": "Target",
        "punto_origen": "Origin",
        "punto_impacto": "Impact",
        "ir_simulacion": "Go to simulation",
        "ir_simulacion_help": "Opens the dedicated animation view without showing parameters.",
        "ir_manual": "User Manual",
        "ir_manual_help": "Opens the full manual with parameter guide, formulas, and chart reading.",
        "volver_principal": "Back to parameters",
        "sim_titulo": "Trajectory Simulation",
        "sim_subtitulo": "Synchronized dual view (side & top-down) with zero elevation and vector wind.",
        "play_label": "Play",
        "pausa_label": "Pause",
        "reiniciar_label": "Reset",
        "tiempo_vuelo_label": "Estimated flight time",
        "tiempo_vuelo_desc": "Estimated final velocity:",
        "dist_recorrida_label": "Total distance",
        "dist_recorrida_desc": "Zero:",
        "desv_final_label": "Final drop / drift",
        "desv_final_desc": "Air density:",
        "guia_param_titulo": "Quick Guide to Input Parameters",
        "guia_param_subtitulo": "What each parameter means and how it affects trajectory and clicks.",
        "manual_titulo": "Ballistic Calculator Manual",
        "manual_subtitulo": "Detailed reference for parameters, outputs, simulation, and model scope."
    }
}

EXPLICACIONES_PARAMETROS = {
    "Español": [
        {
            "seccion": "Objetivo y mira",
            "items": [
                ("**Unidad de distancia:** Define si las distancias (objetivo y cero) se trabajan en metros (`m`) o yardas (`yd`)."),
                ("**Distancia al objetivo:** Distancia horizontal/lineal desde el punto de disparo hasta el blanco en la unidad seleccionada."),
                ("**Unidad de desviación:** Unidad (`cm`, `mm` o `in`) usada para expresar la altura de mira, caída vertical y deriva lateral."),
                ("**Desviación o tamaño ref.:** Referencia vertical en la unidad elegida para ayudar a encuadrar el rango vertical de la gráfica de perfil."),
                ("**Altura de la mira:** Distancia vertical entre el centro del ánima del cañón y el eje óptico de la mira. El proyectil sale por debajo de la línea de mira y sube hacia ella según el ángulo de elevación."),
            ],
        },
        {
            "seccion": "Proyectil y arrastre",
            "items": [
                ("**Velocidad inicial v0 (m/s):** Velocidad de salida del proyectil en la boca del cañón. Condiciona el tiempo de vuelo y la energía/velocidad remanente."),
                ("**Coeficiente balístico (BC):** Medida de la capacidad del proyectil para conservar velocidad frente al aire. Un BC mayor implica menor desaceleración."),
                ("**Función de arrastre (G1 / G7):** Curva aerodinámica de referencia. **G1** suele asociarse a proyectiles tradicionales/base plana y **G7** a proyectiles modernos aerodinámicos de cola de bote (*boat-tail*)."),
            ],
        },
        {
            "seccion": "Atmósfera y viento",
            "items": [
                ("**Temperatura (°C):** Influye en la densidad del aire y en la velocidad del sonido. A mayor temperatura, el aire es menos denso y la velocidad del sonido aumenta."),
                ("**Altitud (m s.n.m.):** Elevación sobre el nivel del mar. A mayor altitud, menor presión y densidad del aire, lo que reduce el frenado aerodinámico."),
                ("**Velocidad del viento (m/s):** Rapidez de la masa de aire. Afecta tanto la deriva lateral como el componente axial (frente o cola) sobre la velocidad relativa del proyectil."),
                ("**Ángulo del viento (°):** Dirección del viento respecto al disparo: `0°` = de frente, `90°` = desde la derecha, `180°` = de cola, `270°` = desde la izquierda."),
            ],
        },
        {
            "seccion": "Ángulo, cero y ajuste",
            "items": [
                ("**Ángulo de tiro (°):** Inclinación del disparo hacia arriba (`+`) o hacia abajo (`-`). Escala la gravedad perpendicular a la línea de tiro mediante $\\cos(\\theta)$."),
                ("**Distancia de cero:** Distancia a la que el proyectil cruza la línea de mira ($y = 0$). El modelo calcula el ángulo de elevación necesario para lograr ese cruce."),
                ("**Dirección de corrección:** Etiqueta de referencia de hacia dónde deseas mover el impacto en la mira."),
                ("**Valor por clic:** Paso angular de tu torreta (`0.1 MRAD`, `0.05 MRAD`, `1/4 MOA`, `1/8 MOA` o `1/2 MOA`) para estimar los clics necesarios."),
            ],
        },
    ],
    "English": [
        {
            "seccion": "Target & optic",
            "items": [
                ("**Distance unit:** Sets whether target and zero ranges are entered in meters (`m`) or yards (`yd`)."),
                ("**Target distance:** Distance from the firing position to the target in the selected unit."),
                ("**Offset unit:** Unit (`cm`, `mm`, or `in`) used for sight height, vertical drop, and wind drift."),
                ("**Offset / size ref.:** Vertical reference value in the selected unit used to frame the vertical scale of the side profile chart."),
                ("**Sight height:** Vertical distance between the bore centerline and the optic centerline. The bullet starts below the line of sight and rises toward it based on elevation."),
            ],
        },
        {
            "seccion": "Projectile & drag",
            "items": [
                ("**Muzzle velocity v0 (m/s):** Projectile speed leaving the barrel muzzle, governing flight time and downrange velocity."),
                ("**Ballistic coefficient (BC):** Measure of how well the projectile resists air drag; higher BC means less speed loss."),
                ("**Drag function (G1 / G7):** Drag profile reference. **G1** fits traditional/flat-base profiles; **G7** fits modern boat-tail projectiles."),
            ],
        },
        {
            "seccion": "Atmosphere & wind",
            "items": [
                ("**Temperature (°C):** Affects air density and speed of sound. Higher temperature lowers air density and increases speed of sound."),
                ("**Altitude (m ASL):** Height above sea level. Higher altitude means lower air pressure/density and less drag braking."),
                ("**Wind speed (m/s):** Wind magnitude along the shot path, affecting lateral drift and head/tail wind relative speed."),
                ("**Wind angle (°):** Wind direction relative to the shot: `0°` = headwind, `90°` = from right, `180°` = tailwind, `270°` = from left."),
            ],
        },
        {
            "seccion": "Shot angle, zero & adjustment",
            "items": [
                ("**Shot angle (°):** Uphill (`+`) or downhill (`-`) tilt. Scales perpendicular gravity by $\\cos(\\theta)$."),
                ("**Zero distance:** Range where the bullet crosses the line of sight ($y = 0$). The solver computes the elevation angle for that zero."),
                ("**Correction direction:** Reference label indicating which way you want to shift impact on the optic."),
                ("**Turret click value:** Angular value per click (`0.1 MRAD`, `0.05 MRAD`, `1/4 MOA`, `1/8 MOA`, or `1/2 MOA`) used to estimate clicks."),
            ],
        },
    ],
}

# --- ESTADO PERSISTENTE ---
defaults = {
    "pagina": "principal",
    "idioma": "Español",
    "idx_dist": 0,
    "input_distancia": 100.0,
    "idx_tam": 0,
    "input_tamano": 10.0,
    "input_altura_mira": 5.0,
    "input_velocidad_ref": 800.0,
    "input_bc": 0.420,
    "idx_drag": 1,  # G7 por defecto
    "input_temp": 20.0,
    "input_altitud": 0.0,
    "input_viento_vel": 4.0,
    "input_viento_ang": 90.0,
    "input_angulo_tiro": 0.0,
    "input_cero_dist": 100.0,
    "idx_dir_ajuste": 0,
    "idx_torreta": 0,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# --- SOFTWARE NATIVO DE CLIMA POR ESTADO DE EE. UU. + ASISTENTE LOCAL ---
# Datos de referencia por estado: (lat, lon, temp_ref_c, altitud_ref_m, viento_ref_mps, viento_ang_deg)
ESTADOS_EEUU_CLIMA = {
    "Alabama": (32.806671, -86.791130, 22.0, 150.0, 3.5, 180.0),
    "Alaska": (61.370716, -152.404419, 2.0, 450.0, 5.0, 45.0),
    "Arizona": (33.729759, -111.431221, 26.0, 1100.0, 4.0, 225.0),
    "Arkansas": (34.969704, -92.373123, 21.0, 180.0, 3.8, 180.0),
    "California": (36.116203, -119.681564, 21.0, 500.0, 4.5, 270.0),
    "Colorado": (39.059811, -105.311104, 14.0, 1850.0, 5.0, 270.0),
    "Connecticut": (41.597782, -72.755371, 15.0, 120.0, 4.0, 240.0),
    "Delaware": (39.318523, -75.507141, 17.0, 20.0, 4.2, 210.0),
    "Florida": (27.766279, -81.686783, 26.0, 30.0, 4.5, 110.0),
    "Georgia": (33.040619, -83.643074, 22.0, 200.0, 3.6, 160.0),
    "Hawaii": (21.094318, -157.498337, 26.0, 100.0, 5.5, 70.0),
    "Idaho": (44.240459, -114.478828, 13.0, 1200.0, 4.0, 250.0),
    "Illinois": (40.349457, -88.986137, 16.0, 180.0, 4.5, 220.0),
    "Indiana": (39.849426, -86.258278, 16.0, 210.0, 4.2, 225.0),
    "Iowa": (42.011539, -93.210526, 14.0, 300.0, 4.8, 190.0),
    "Kansas": (38.526600, -96.726486, 18.0, 450.0, 5.5, 180.0),
    "Kentucky": (37.668140, -84.670067, 18.0, 230.0, 3.5, 210.0),
    "Louisiana": (31.169546, -91.867805, 24.0, 25.0, 4.0, 150.0),
    "Maine": (44.693947, -69.381927, 11.0, 150.0, 4.5, 280.0),
    "Maryland": (39.063946, -76.802101, 17.0, 90.0, 4.0, 220.0),
    "Massachusetts": (42.230171, -71.530106, 15.0, 110.0, 4.5, 250.0),
    "Michigan": (43.326618, -84.536095, 13.0, 250.0, 4.5, 240.0),
    "Minnesota": (45.694454, -93.900192, 11.0, 320.0, 4.6, 200.0),
    "Mississippi": (32.741646, -89.678696, 23.0, 90.0, 3.5, 170.0),
    "Missouri": (38.456085, -92.288368, 18.0, 240.0, 4.2, 195.0),
    "Montana": (46.921925, -110.454353, 11.0, 1150.0, 5.0, 260.0),
    "Nebraska": (41.125370, -98.268082, 15.0, 520.0, 5.0, 185.0),
    "Nevada": (38.313515, -117.055374, 20.0, 1450.0, 4.5, 240.0),
    "New Hampshire": (43.452492, -71.563896, 13.0, 250.0, 4.0, 260.0),
    "New Jersey": (40.298904, -74.521011, 17.0, 40.0, 4.3, 220.0),
    "New Mexico": (34.840515, -106.248482, 18.0, 1550.0, 4.5, 225.0),
    "New York": (42.165726, -74.948051, 14.0, 220.0, 4.2, 240.0),
    "North Carolina": (35.630066, -79.806419, 20.0, 210.0, 3.6, 190.0),
    "North Dakota": (47.528912, -99.784012, 10.0, 550.0, 5.5, 270.0),
    "Ohio": (40.388783, -82.764915, 16.0, 260.0, 4.0, 225.0),
    "Oklahoma": (35.565342, -96.928917, 20.0, 350.0, 5.2, 180.0),
    "Oregon": (44.572021, -122.070901, 14.0, 750.0, 4.2, 270.0),
    "Pennsylvania": (40.590752, -77.209755, 15.0, 300.0, 4.0, 240.0),
    "Rhode Island": (41.680893, -71.511780, 15.0, 40.0, 4.5, 240.0),
    "South Carolina": (33.856892, -80.945007, 22.0, 80.0, 3.6, 170.0),
    "South Dakota": (44.299782, -99.438828, 13.0, 580.0, 5.0, 260.0),
    "Tennessee": (35.747845, -86.692345, 19.0, 240.0, 3.4, 200.0),
    "Texas": (31.054487, -97.563461, 24.0, 320.0, 5.0, 165.0),
    "Utah": (40.150032, -111.862434, 15.0, 1500.0, 4.0, 220.0),
    "Vermont": (44.045876, -72.710686, 12.0, 300.0, 3.8, 270.0),
    "Virginia": (37.769337, -78.169968, 18.0, 220.0, 3.8, 210.0),
    "Washington": (47.400902, -121.490494, 13.0, 550.0, 4.3, 250.0),
    "West Virginia": (38.491226, -80.954453, 15.0, 420.0, 3.5, 230.0),
    "Wisconsin": (44.268543, -89.616508, 12.0, 300.0, 4.2, 230.0),
    "Wyoming": (42.755966, -107.302490, 11.0, 1800.0, 5.5, 265.0),
}


def consultar_clima_estado_eeuu(estado: str, usar_api_real: bool = True):
    """
    Obtiene temperatura (°C), altitud (m), velocidad de viento (m/s) y ángulo (°)
    para un estado de EE. UU. Intenta consulta en vivo vía Open-Meteo si está
    habilitado y cae automáticamente en los datos nativos de referencia.
    """
    lat, lon, temp_ref, alt_ref, viento_ref, ang_ref = ESTADOS_EEUU_CLIMA.get(
        estado, (39.8283, -98.5795, 18.0, 300.0, 4.0, 90.0)
    )
    if usar_api_real:
        try:
            url = (
                "https://api.open-meteo.com/v1/forecast?"
                + urllib.parse.urlencode({
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,wind_speed_10m,wind_direction_10m",
                    "wind_speed_unit": "ms",
                })
            )
            req = urllib.request.Request(url, headers={"User-Agent": "BallisticApp/1.0"})
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                curr = payload.get("current", {})
                if "temperature_2m" in curr and "wind_speed_10m" in curr:
                    temp_live = float(curr["temperature_2m"])
                    viento_live = float(curr["wind_speed_10m"])
                    ang_live = float(curr.get("wind_direction_10m", ang_ref)) % 360.0
                    elev_live = float(payload.get("elevation", alt_ref))
                    return {
                        "estado": estado,
                        "temp_c": round(temp_live, 1),
                        "altitud_m": round(elev_live, 0),
                        "viento_vel": round(viento_live, 1),
                        "viento_ang": round(ang_live, 0),
                        "fuente": "Open-Meteo (tiempo real)",
                    }
        except Exception:
            pass

    return {
        "estado": estado,
        "temp_c": temp_ref,
        "altitud_m": alt_ref,
        "viento_vel": viento_ref,
        "viento_ang": ang_ref,
        "fuente": "Catálogo nativo EE. UU.",
    }


PERFILES_PRINCIPIANTE = {
    "Principiante estándar (100 m, G7)": {
        "idx_dist": 0,
        "input_distancia": 100.0,
        "idx_tam": 0,
        "input_tamano": 10.0,
        "input_altura_mira": 5.0,
        "input_velocidad_ref": 800.0,
        "input_bc": 0.420,
        "idx_drag": 1,
        "input_temp": 20.0,
        "input_altitud": 0.0,
        "input_viento_vel": 3.0,
        "input_viento_ang": 90.0,
        "input_angulo_tiro": 0.0,
        "input_cero_dist": 100.0,
        "idx_torreta": 0,
    },
    "Media distancia (500 m, G7)": {
        "idx_dist": 0,
        "input_distancia": 500.0,
        "idx_tam": 0,
        "input_tamano": 40.0,
        "input_altura_mira": 5.0,
        "input_velocidad_ref": 820.0,
        "input_bc": 0.480,
        "idx_drag": 1,
        "input_temp": 20.0,
        "input_altitud": 300.0,
        "input_viento_vel": 4.0,
        "input_viento_ang": 90.0,
        "input_angulo_tiro": 0.0,
        "input_cero_dist": 100.0,
        "idx_torreta": 0,
    },
    "Larga distancia (800 m, alta montaña)": {
        "idx_dist": 0,
        "input_distancia": 800.0,
        "idx_tam": 0,
        "input_tamano": 80.0,
        "input_altura_mira": 5.5,
        "input_velocidad_ref": 850.0,
        "input_bc": 0.540,
        "idx_drag": 1,
        "input_temp": 14.0,
        "input_altitud": 1850.0,
        "input_viento_vel": 5.0,
        "input_viento_ang": 90.0,
        "input_angulo_tiro": 5.0,
        "input_cero_dist": 100.0,
        "idx_torreta": 0,
    },
}


def aplicar_perfil_principiante(nombre_perfil: str):
    """Carga un perfil guiado listo para usar cuando el usuario no conoce los parámetros."""
    perfil = PERFILES_PRINCIPIANTE.get(nombre_perfil)
    if not perfil:
        return []
    for clave, valor in perfil.items():
        st.session_state[clave] = valor
    return [f"Perfil '{nombre_perfil}'"]


def responder_y_configurar_ia_software(prompt_usuario: str, estado_eeuu=None, usar_api_real: bool = False):
    """
    Asistente programado exclusivamente para esta calculadora balística:
    - Explica parámetros, gráficos, MOA/MRAD, clics, simulación y manual.
    - Configura parámetros desde lenguaje natural y/o estados de EE. UU.
    """
    texto = (prompt_usuario or "").strip()
    low = texto.lower()
    actualizados = []
    explicacion = ""

    estado_detectado = estado_eeuu
    if not estado_detectado and low:
        for nombre_estado in ESTADOS_EEUU_CLIMA:
            if nombre_estado.lower() in low:
                estado_detectado = nombre_estado
                break

    if estado_detectado and ("estado" in low or any(n.lower() in low for n in ESTADOS_EEUU_CLIMA)):
        clima = consultar_clima_estado_eeuu(estado_detectado, usar_api_real=usar_api_real)
        st.session_state["input_temp"] = float(clima["temp_c"])
        st.session_state["input_altitud"] = float(clima["altitud_m"])
        st.session_state["input_viento_vel"] = float(clima["viento_vel"])
        st.session_state["input_viento_ang"] = float(clima["viento_ang"])
        actualizados.append(f"{estado_detectado} ({clima['fuente']})")

    if any(k in low for k in ["principiante", "no se nada", "no sé nada", "facil", "fácil", "base"]):
        actualizados.extend(aplicar_perfil_principiante("Principiante estándar (100 m, G7)"))

    if any(k in low for k in ["frío", "frio", "helado", "cold", "freezing", "nieve"]):
        st.session_state["input_temp"] = -5.0
        actualizados.append("Temp = -5.0 °C")
    elif any(k in low for k in ["calor", "caluroso", "hot", "verano", "desierto"]):
        st.session_state["input_temp"] = 35.0
        actualizados.append("Temp = 35.0 °C")

    if any(k in low for k in ["alta montaña", "montaña", "high altitude", "mountain", "altura"]):
        st.session_state["input_altitud"] = max(float(st.session_state["input_altitud"]), 1850.0)
        actualizados.append("Altitud = 1850 m")
    elif any(k in low for k in ["nivel del mar", "costa", "sea level", "coast"]):
        st.session_state["input_altitud"] = 0.0
        actualizados.append("Altitud = 0 m")

    if any(k in low for k in ["sin viento", "calma", "no wind", "calm"]):
        st.session_state["input_viento_vel"] = 0.0
        actualizados.append("Viento = 0.0 m/s")
    elif any(k in low for k in ["mucho viento", "viento fuerte", "strong wind", "gusty", "vendaval"]):
        st.session_state["input_viento_vel"] = 9.0
        actualizados.append("Viento = 9.0 m/s")
    elif any(k in low for k in ["viento moderado", "algo de viento", "breeze"]) and not actualizados:
        st.session_state["input_viento_vel"] = 4.5
        actualizados.append("Viento = 4.5 m/s")

    if any(k in low for k in ["de frente", "headwind", "contra"]):
        st.session_state["input_viento_ang"] = 0.0
        actualizados.append("Ángulo viento = 0°")
    elif any(k in low for k in ["de cola", "tailwind", "a favor"]):
        st.session_state["input_viento_ang"] = 180.0
        actualizados.append("Ángulo viento = 180°")
    elif any(k in low for k in ["derecha", "right"]):
        st.session_state["input_viento_ang"] = 90.0
        actualizados.append("Ángulo viento = 90°")
    elif any(k in low for k in ["izquierda", "left"]):
        st.session_state["input_viento_ang"] = 270.0
        actualizados.append("Ángulo viento = 270°")

    if "g7" in low:
        st.session_state["idx_drag"] = 1
        actualizados.append("Arrastre = G7")
    elif "g1" in low:
        st.session_state["idx_drag"] = 0
        actualizados.append("Arrastre = G1")

    for dist_num in [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]:
        if f" {dist_num} " in f" {low} " or f"{dist_num}m" in low or f"{dist_num} m" in low:
            st.session_state["input_distancia"] = float(dist_num)
            actualizados.append(f"Distancia = {dist_num}")
            break

    if any(k in low for k in ["bc", "coeficiente balistico", "coeficiente balístico"]):
        explicacion = (
            "El **BC (Coeficiente Balístico)** mide qué tan bien mantiene la velocidad el proyectil frente al aire: "
            "valores mayores frenan menos. Si no sabes cuál usar, empieza con `0.420` y función **G7**."
        )
    elif any(k in low for k in ["v0", "velocidad inicial", "velocidad"]):
        explicacion = (
            "**Velocidad inicial v0 (m/s)** es la rapidez del proyectil al salir del cañón. "
            "A mayor v0, menos tiempo de vuelo y menos caída por gravedad; si no tienes dato, usa `800.0` m/s como referencia."
        )
    elif any(k in low for k in ["mira", "altura de mira", "cero", "zero"]):
        explicacion = (
            "**Altura de la mira** es la distancia vertical entre el eje del cañón y el centro óptico (referencia: `5.0` cm). "
            "**Distancia de cero** es el punto donde el proyectil cruza la línea de mira (referencia: `100` m)."
        )
    elif any(k in low for k in ["moa", "mrad", "clic", "clics", "torreta"]):
        explicacion = (
            "**MRAD** y **MOA** son unidades angulares para corregir el impacto: a 100 m, `0.1 MRAD` equivale a ~1 cm por clic "
            "y `1/4 MOA` a ~0.73 cm por clic. La tarjeta **Ajuste de Torreta** convierte la corrección a clics."
        )
    elif any(k in low for k in ["grafica", "gráfica", "perfil", "superior", "simulacion", "simulación", "manual"]):
        explicacion = (
            "La **Vista de perfil** muestra altura/caída y cero; la **Vista superior** muestra deriva lateral por viento. "
            "Usa **Ir a simulación** para ver la animación sincronizada o **Manual de uso** para la guía completa."
        )
    elif not explicacion:
        explicacion = (
            "Soy tu asistente integrado para esta calculadora balística. Puedes elegir un **Perfil guiado** si no sabes de parámetros, "
            "sincronizar un **Estado de EE. UU.** o preguntar qué hace `v0`, `BC`, `G1/G7`, `cero`, `MOA/MRAD` o `clics`."
        )

    return actualizados, explicacion

def ir_a_simulacion():
    st.session_state["pagina"] = "simulacion"


def ir_a_manual():
    st.session_state["pagina"] = "manual"


def volver_a_principal():
    st.session_state["pagina"] = "principal"


def calcular_atmosfera(temp_c: float, altitud_m: float):
    """Calcula densidad del aire (kg/m^3) y velocidad del sonido (m/s)."""
    temp_k = max(temp_c + 273.15, 180.0)
    presion_pa = 101325.0 * ((max(1.0 - 2.25577e-5 * altitud_m, 0.1)) ** 5.25588)
    r_especifica = 287.058
    densidad_aire = presion_pa / (r_especifica * temp_k)
    velocidad_sonido = 20.0502 * math.sqrt(temp_k)
    return densidad_aire, velocidad_sonido


def factor_arrastre_mach(mach: float, drag_tabla: str) -> float:
    """Curva suave de multiplicador de arrastre según número de Mach y función G1/G7."""
    m = max(mach, 0.05)
    transonica = 1.0 + 0.48 * math.exp(-((m - 1.02) ** 2) / 0.045)
    supersonica = 0.72 + 0.22 * math.exp(-max(m - 1.2, 0.0) / 1.8)
    base_g1 = (0.35 + 0.65 * (m ** 0.35)) * transonica * supersonica
    if drag_tabla == "G7":
        return base_g1 * (0.78 if m > 0.9 else 0.88)
    return base_g1


def simular_tramo_3d(
    dist_objetivo_m: float,
    v0_mps: float,
    elevacion_rad: float,
    bc: float,
    drag_tabla: str,
    densidad_aire: float,
    velocidad_sonido: float,
    viento_vel_mps: float,
    viento_ang_deg: float,
    angulo_tiro_deg: float,
    altura_mira_m: float,
    factor_m_a_unidad_tam: float,
    pasos: int = 160,
    dt: float = 0.001
):
    """
    Integra la trayectoria 3D con velocidad relativa al aire (incluyendo viento)
    y ángulo de elevación real desde la boca del cañón (-altura_mira_m).
    """
    g = 9.80665
    theta_rad = math.radians(angulo_tiro_deg)
    g_perp = g * math.cos(theta_rad)
    g_axial = -g * math.sin(theta_rad)

    factor_densidad = densidad_aire / 1.225
    bc_seguro = max(bc, 0.05)

    wind_rad = math.radians(viento_ang_deg)
    vwx = -viento_vel_mps * math.cos(wind_rad)
    vwz = viento_vel_mps * math.sin(wind_rad)
    vwy = 0.0

    vx = max(v0_mps * math.cos(elevacion_rad), 20.0)
    vy = v0_mps * math.sin(elevacion_rad)
    vz = 0.0

    x_m = 0.0
    y_m = -altura_mira_m
    z_m = 0.0
    t_actual = 0.0

    muestras = [{
        "frac": 0.0,
        "x_m": 0.0,
        "t": 0.0,
        "v": math.hypot(vx, vy, vz),
        "y_u": y_m * factor_m_a_unidad_tam,
        "z_u": z_m * factor_m_a_unidad_tam
    }]

    idx_objetivo = 1
    max_iter = 40000
    iter_count = 0

    def paso_integracion(x_val, y_val, z_val, vx_val, vy_val, vz_val, t_val, h_dt):
        vrx = vx_val - vwx
        vry = vy_val - vwy
        vrz = vz_val - vwz
        v_rel = max(math.hypot(vrx, vry, vrz), 1.0)
        mach = v_rel / max(velocidad_sonido, 250.0)

        cd_factor = factor_arrastre_mach(mach, drag_tabla)
        k_drag = (0.00034 * cd_factor * factor_densidad) / bc_seguro
        a_drag_mag = k_drag * v_rel

        ax = -a_drag_mag * vrx + g_axial
        ay = -a_drag_mag * vry - g_perp
        az = -a_drag_mag * vrz

        vx_next = vx_val + ax * h_dt
        vy_next = vy_val + ay * h_dt
        vz_next = vz_val + az * h_dt

        x_next = x_val + 0.5 * (vx_val + vx_next) * h_dt
        y_next = y_val + 0.5 * (vy_val + vy_next) * h_dt
        z_next = z_val + 0.5 * (vz_val + vz_next) * h_dt
        t_next = t_val + h_dt

        return x_next, y_next, z_next, vx_next, vy_next, vz_next, t_next

    while idx_objetivo <= pasos and iter_count < max_iter:
        iter_count += 1
        frac_meta = idx_objetivo / pasos
        x_meta = dist_objetivo_m * frac_meta

        x_try, y_try, z_try, vx_try, vy_try, vz_try, t_try = paso_integracion(
            x_m, y_m, z_m, vx, vy, vz, t_actual, dt
        )

        if x_try >= x_meta and x_try > x_m:
            frac_paso = min(max((x_meta - x_m) / (x_try - x_m), 0.0), 1.0)
            h_parcial = dt * frac_paso
            x_m, y_m, z_m, vx, vy, vz, t_actual = paso_integracion(
                x_m, y_m, z_m, vx, vy, vz, t_actual, h_parcial
            )
            x_m = x_meta
            muestras.append({
                "frac": frac_meta,
                "x_m": x_m,
                "t": t_actual,
                "v": math.hypot(vx, vy, vz),
                "y_u": y_m * factor_m_a_unidad_tam,
                "z_u": z_m * factor_m_a_unidad_tam
            })
            idx_objetivo += 1
        else:
            x_m, y_m, z_m, vx, vy, vz, t_actual = x_try, y_try, z_try, vx_try, vy_try, vz_try, t_try
            if vx <= 1.0 and t_actual > 5.0:
                break

    v_final_mps = math.hypot(vx, vy, vz)
    return muestras, t_actual, v_final_mps, y_m


def resolver_angulo_cero(
    cero_dist_m: float,
    v0_mps: float,
    bc: float,
    drag_tabla: str,
    densidad_aire: float,
    velocidad_sonido: float,
    viento_vel_mps: float,
    viento_ang_deg: float,
    angulo_tiro_deg: float,
    altura_mira_m: float,
    factor_m_a_unidad_tam: float
) -> float:
    """
    Resuelve el ángulo de elevación inicial (en radianes) necesario para que
    la trayectoria cruce y = 0 en la distancia de cero (cero_dist_m).
    """
    if cero_dist_m <= 0.5:
        return 0.0

    def y_en_cero(elev_rad):
        _, _, _, y_fin = simular_tramo_3d(
            dist_objetivo_m=cero_dist_m,
            v0_mps=v0_mps,
            elevacion_rad=elev_rad,
            bc=bc,
            drag_tabla=drag_tabla,
            densidad_aire=densidad_aire,
            velocidad_sonido=velocidad_sonido,
            viento_vel_mps=viento_vel_mps,
            viento_ang_deg=viento_ang_deg,
            angulo_tiro_deg=angulo_tiro_deg,
            altura_mira_m=altura_mira_m,
            factor_m_a_unidad_tam=factor_m_a_unidad_tam,
            pasos=10,
            dt=0.002
        )
        return y_fin

    low = math.radians(-2.0)
    high = math.radians(15.0)
    f_low = y_en_cero(low)
    f_high = y_en_cero(high)

    expansiones = 0
    while f_high < 0.0 and expansiones < 12:
        low = high
        f_low = f_high
        high += math.radians(5.0)
        f_high = y_en_cero(high)
        expansiones += 1

    for _ in range(32):
        mid = 0.5 * (low + high)
        f_mid = y_en_cero(mid)
        if abs(f_mid) < 1e-4:
            return mid
        if f_low * f_mid <= 0.0:
            high = mid
            f_high = f_mid
        else:
            low = mid
            f_low = f_mid

    return 0.5 * (low + high)


def obtener_calculos():
    idioma = st.session_state["idioma"]
    t = TEXTOS[idioma]
    idx_dist = st.session_state["idx_dist"]
    distancia = float(st.session_state["input_distancia"])
    idx_tam = st.session_state["idx_tam"]
    tamano = float(st.session_state["input_tamano"])
    altura_mira = float(st.session_state["input_altura_mira"])
    velocidad_ref = float(st.session_state["input_velocidad_ref"])
    bc = float(st.session_state["input_bc"])
    drag_tabla = t["drag_opciones"][st.session_state["idx_drag"]]
    temp_c = float(st.session_state["input_temp"])
    altitud_m = float(st.session_state["input_altitud"])
    viento_vel = float(st.session_state["input_viento_vel"])
    viento_ang = float(st.session_state["input_viento_ang"])
    angulo_tiro = float(st.session_state["input_angulo_tiro"])
    cero_dist = float(st.session_state["input_cero_dist"])
    dir_ajuste = t["dir_ajuste_opciones"][st.session_state["idx_dir_ajuste"]]
    idx_torreta = st.session_state["idx_torreta"]

    factor_dist_a_m = 1.0 if idx_dist == 0 else 0.9144
    dist_m = distancia * factor_dist_a_m
    cero_dist_m = cero_dist * factor_dist_a_m
    unidad_dist_corta = "m" if idx_dist == 0 else "yd"

    if idx_tam == 0:
        altura_mira_m = altura_mira / 100.0
        factor_m_a_unidad_tam = 100.0
        unidad_tam_corta = "cm"
    elif idx_tam == 1:
        altura_mira_m = altura_mira / 1000.0
        factor_m_a_unidad_tam = 1000.0
        unidad_tam_corta = "mm"
    else:
        altura_mira_m = altura_mira * 0.0254
        factor_m_a_unidad_tam = 1.0 / 0.0254
        unidad_tam_corta = "in"

    densidad_aire, velocidad_sonido = calcular_atmosfera(temp_c, altitud_m)

    elevacion_cero_rad = resolver_angulo_cero(
        cero_dist_m=cero_dist_m,
        v0_mps=velocidad_ref,
        bc=bc,
        drag_tabla=drag_tabla,
        densidad_aire=densidad_aire,
        velocidad_sonido=velocidad_sonido,
        viento_vel_mps=viento_vel,
        viento_ang_deg=viento_ang,
        angulo_tiro_deg=angulo_tiro,
        altura_mira_m=altura_mira_m,
        factor_m_a_unidad_tam=factor_m_a_unidad_tam
    )

    muestras, tiempo_vuelo_s, v_final_mps, _ = simular_tramo_3d(
        dist_objetivo_m=dist_m,
        v0_mps=velocidad_ref,
        elevacion_rad=elevacion_cero_rad,
        bc=bc,
        drag_tabla=drag_tabla,
        densidad_aire=densidad_aire,
        velocidad_sonido=velocidad_sonido,
        viento_vel_mps=viento_vel,
        viento_ang_deg=viento_ang,
        angulo_tiro_deg=angulo_tiro,
        altura_mira_m=altura_mira_m,
        factor_m_a_unidad_tam=factor_m_a_unidad_tam,
        pasos=150,
        dt=0.001
    )

    x_vals = [distancia * m["frac"] for m in muestras]
    y_proyectil_vals = [m["y_u"] for m in muestras]
    z_aire_vals = [m["z_u"] for m in muestras]

    y_final_u = y_proyectil_vals[-1]
    z_final_u = z_aire_vals[-1]

    y_final_m = y_final_u / factor_m_a_unidad_tam
    z_final_m = z_final_u / factor_m_a_unidad_tam

    angulo_elev_rad = math.atan(y_final_m / max(dist_m, 1.0))
    angulo_deriva_rad = math.atan(z_final_m / max(dist_m, 1.0))

    desv_combinada_m = math.hypot(y_final_m, z_final_m)
    angulo_rad = math.atan(desv_combinada_m / max(dist_m, 1.0))
    mrad_exacto = angulo_rad * 1000.0
    moa_exacto = math.degrees(angulo_rad) * 60.0

    valor_1_mrad_cm = (dist_m * math.tan(0.001)) * 100.0
    valor_1_moa_cm = (dist_m * math.tan(math.radians(1.0 / 60.0))) * 100.0

    if idx_torreta == 0:
        clics = mrad_exacto / 0.1
        angulo_clic_elev_rad = round(angulo_elev_rad * 1000.0 / 0.1) * 0.1 * 0.001
    elif idx_torreta == 1:
        clics = mrad_exacto / 0.05
        angulo_clic_elev_rad = round(angulo_elev_rad * 1000.0 / 0.05) * 0.05 * 0.001
    elif idx_torreta == 2:
        clics = moa_exacto / 0.25
        angulo_clic_elev_rad = math.radians(round(math.degrees(angulo_elev_rad) * 60.0 / 0.25) * 0.25 / 60.0)
    elif idx_torreta == 3:
        clics = moa_exacto / 0.125
        angulo_clic_elev_rad = math.radians(round(math.degrees(angulo_elev_rad) * 60.0 / 0.125) * 0.125 / 60.0)
    else:
        clics = moa_exacto / 0.50
        angulo_clic_elev_rad = math.radians(round(math.degrees(angulo_elev_rad) * 60.0 / 0.50) * 0.50 / 60.0)

    muestras_sin_viento, _, _, _ = simular_tramo_3d(
        dist_objetivo_m=dist_m,
        v0_mps=velocidad_ref,
        elevacion_rad=elevacion_cero_rad,
        bc=bc,
        drag_tabla=drag_tabla,
        densidad_aire=densidad_aire,
        velocidad_sonido=velocidad_sonido,
        viento_vel_mps=0.0,
        viento_ang_deg=viento_ang,
        angulo_tiro_deg=angulo_tiro,
        altura_mira_m=altura_mira_m,
        factor_m_a_unidad_tam=factor_m_a_unidad_tam,
        pasos=150,
        dt=0.001
    )
    y_rel_vals = [m["y_u"] for m in muestras_sin_viento]

    y_ajuste_vals = []
    for i, m in enumerate(muestras):
        ajuste_u = (m["x_m"] * math.tan(angulo_clic_elev_rad)) * factor_m_a_unidad_tam
        y_ajuste_vals.append(y_proyectil_vals[i] - ajuste_u)

    max_y = max([tamano, 0.0] + y_proyectil_vals + y_ajuste_vals + [1.0])
    min_y = min([-altura_mira, 0.0] + y_proyectil_vals + y_ajuste_vals + [-1.0])
    max_z = max([z_final_u, 0.0] + z_aire_vals + [1.0])
    min_z = min([z_final_u, 0.0] + z_aire_vals + [-1.0])

    return {
        "t": t,
        "idioma": idioma,
        "distancia": distancia,
        "dist_m": dist_m,
        "unidad_dist_corta": unidad_dist_corta,
        "tamano": tamano,
        "altura_mira": altura_mira,
        "velocidad_ref": velocidad_ref,
        "v_final_mps": v_final_mps,
        "bc": bc,
        "drag_tabla": drag_tabla,
        "temp_c": temp_c,
        "altitud_m": altitud_m,
        "densidad_aire": densidad_aire,
        "velocidad_sonido": velocidad_sonido,
        "elevacion_cero_moa": math.degrees(elevacion_cero_rad) * 60.0,
        "viento_vel": viento_vel,
        "viento_ang": viento_ang,
        "angulo_tiro": angulo_tiro,
        "cero_dist": cero_dist,
        "dir_ajuste": dir_ajuste,
        "unidad_tam_corta": unidad_tam_corta,
        "mrad_exacto": mrad_exacto,
        "moa_exacto": moa_exacto,
        "mrad_elev": math.degrees(angulo_elev_rad) * 60.0 * 0.0290888,
        "mrad_deriva": angulo_deriva_rad * 1000.0,
        "valor_1_mrad_cm": valor_1_mrad_cm,
        "valor_1_moa_cm": valor_1_moa_cm,
        "clics": clics,
        "tiempo_vuelo_s": tiempo_vuelo_s,
        "y_final_u": y_final_u,
        "z_final_u": z_final_u,
        "x_vals": x_vals,
        "y_rel_vals": y_rel_vals,
        "y_proyectil_vals": y_proyectil_vals,
        "y_ajuste_vals": y_ajuste_vals,
        "z_aire_vals": z_aire_vals,
        "max_y": max_y,
        "min_y": min_y,
        "max_z": max_z,
        "min_z": min_z,
    }


def render_simulacion_instantanea_html(d):
    """Renderiza vista de perfil + vista superior con marcador de objetivo, MOA/MRAD y 3 tarjetas."""
    t = d["t"]
    payload = {
        "xVals": d["x_vals"],
        "yVals": d["y_proyectil_vals"],
        "zVals": d["z_aire_vals"],
        "distancia": d["distancia"],
        "yFinal": d["y_final_u"],
        "zFinal": d["z_final_u"],
        "alturaMira": d["altura_mira"],
        "minY": d["min_y"],
        "maxY": d["max_y"],
        "minZ": d["min_z"],
        "maxZ": d["max_z"],
        "mradFinal": round(d["mrad_exacto"], 2),
        "moaFinal": round(d["moa_exacto"], 2),
        "uDist": d["unidad_dist_corta"],
        "uTam": d["unidad_tam_corta"],
        "lblX": t["eje_x"],
        "lblY": t["eje_y"],
        "lblZ": t["eje_z"],
        "lblMira": t["linea_mira"],
        "lblTray": t["trayectoria_proyectil"],
        "lblProy": t["proyectil_movil"],
        "lblObj": t["objetivo_label"],
    }
    data_json = json.dumps(payload)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
        body {{ background: #000000; color: #ffffff; margin: 0; padding-bottom: 10px; }}
        .sim-card {{
          background: #0b0b0e;
          border: 1px solid #26262e;
          border-radius: 10px;
          padding: 16px 18px 14px 18px;
          margin-bottom: 14px;
        }}
        .legend {{
          display: flex;
          justify-content: flex-end;
          gap: 18px;
          font-size: 11px;
          color: #d4d4d8;
          margin-bottom: 10px;
          flex-wrap: wrap;
        }}
        .legend-item {{ display: flex; align-items: center; gap: 6px; }}
        .swatch {{ display: inline-block; width: 14px; height: 2px; border-radius: 2px; }}
        .target-dot {{ display: inline-block; width: 10px; height: 10px; border-radius: 50%; border: 2px solid #f87171; }}
        .views-grid {{
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 14px;
        }}
        .view-box {{
          background: #070709;
          border: 1px solid #1e1e26;
          border-radius: 8px;
          padding: 10px;
        }}
        .view-title {{
          font-size: 12px;
          font-weight: 500;
          color: #e4e4e7;
          margin-bottom: 6px;
        }}
        canvas {{
          width: 100%;
          height: 270px;
          display: block;
          background: #070709;
          border-radius: 6px;
        }}
        .controls {{
          display: flex;
          align-items: center;
          gap: 12px;
          margin-top: 12px;
        }}
        .btn {{
          background: #18181f;
          color: #ffffff;
          border: 1px solid #3f3f4e;
          border-radius: 6px;
          padding: 7px 16px;
          font-size: 12px;
          cursor: pointer;
          transition: background 0.15s ease, border-color 0.15s ease;
        }}
        .btn:hover {{ background: #262632; border-color: #6b7280; }}
        .btn-primary {{ background: #1e293b; border-color: #38bdf8; }}
        .btn-primary:hover {{ background: #0f3a52; }}
        .progress-text {{
          margin-left: auto;
          font-size: 11px;
          color: #a1a1aa;
          font-variant-numeric: tabular-nums;
        }}
        .metrics-grid {{
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 14px;
        }}
        .metric-card {{
          background: #121212;
          border: 1px solid #262626;
          border-radius: 8px;
          padding: 16px 18px;
        }}
        .metric-label {{
          font-size: 12px;
          color: #a1a1aa;
          margin-bottom: 6px;
        }}
        .metric-value {{
          font-size: 28px;
          font-weight: 600;
          color: #ffffff;
          line-height: 1.2;
          margin-bottom: 6px;
        }}
        .metric-caption {{
          font-size: 11px;
          color: #888894;
        }}
      </style>
    </head>
    <body>
      <div class="sim-card">
        <div class="legend">
          <div class="legend-item"><span class="swatch" style="border-top:1.5px dashed #4a4a55;"></span>{t["linea_mira"]}</div>
          <div class="legend-item"><span class="swatch" style="background:rgba(56,189,248,0.45);"></span>{t["trayectoria_proyectil"]}</div>
          <div class="legend-item"><span class="swatch" style="background:#facc15;"></span>{t["proyectil_movil"]}</div>
          <div class="legend-item"><span class="target-dot"></span>{t["objetivo_label"]} ({d["moa_exacto"]:.2f} MOA / {d["mrad_exacto"]:.2f} MRAD)</div>
        </div>

        <div class="views-grid">
          <div class="view-box">
            <div class="view-title">{t["vista_perfil"]}</div>
            <canvas id="sideCanvas"></canvas>
          </div>
          <div class="view-box">
            <div class="view-title">{t["vista_superior"]}</div>
            <canvas id="topCanvas"></canvas>
          </div>
        </div>

        <div class="controls">
          <button class="btn btn-primary" id="btnPlay">▶ {t["play_label"]}</button>
          <button class="btn" id="btnPause">⏸ {t["pausa_label"]}</button>
          <button class="btn" id="btnReset">↺ {t["reiniciar_label"]}</button>
          <span class="progress-text" id="progText">0%</span>
        </div>
      </div>

      <div class="metrics-grid">
        <div class="metric-card">
          <div class="metric-label">{t["tiempo_vuelo_label"]}</div>
          <div class="metric-value">{d["tiempo_vuelo_s"]:.3f} s</div>
          <div class="metric-caption">{t["tiempo_vuelo_desc"]} {d["v_final_mps"]:.1f} m/s ({d["drag_tabla"]} BC {d["bc"]:g})</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">{t["dist_recorrida_label"]}</div>
          <div class="metric-value">{d["distancia"]:g} {d["unidad_dist_corta"]}</div>
          <div class="metric-caption">{t["dist_recorrida_desc"]} {d["cero_dist"]:g} {d["unidad_dist_corta"]} ({d["elevacion_cero_moa"]:.2f} MOA) · {t["dir_ajuste_label"]}: {d["dir_ajuste"]}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">{t["desv_final_label"]}</div>
          <div class="metric-value">{d["y_final_u"]:.1f} / {d["z_final_u"]:.1f} {d["unidad_tam_corta"]}</div>
          <div class="metric-caption">{t["desv_final_desc"]} {d["densidad_aire"]:.3f} kg/m³ · {d["angulo_tiro"]:g}°</div>
        </div>
      </div>

      <script>
        const D = {data_json};
        const sideCanvas = document.getElementById("sideCanvas");
        const topCanvas = document.getElementById("topCanvas");
        const progText = document.getElementById("progText");

        let progress = 0;
        let playing = false;
        let lastTime = null;
        const durationMs = 1800;

        function setupCanvas(canvas) {{
          const rect = canvas.getBoundingClientRect();
          const dpr = window.devicePixelRatio || 1;
          canvas.width = Math.max(1, Math.floor(rect.width * dpr));
          canvas.height = Math.max(1, Math.floor(rect.height * dpr));
          const ctx = canvas.getContext("2d");
          ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
          return {{ ctx, w: rect.width, h: rect.height }};
        }}

        function drawTargetSymbol(ctx, cx, cy, labelText) {{
          ctx.save();
          ctx.strokeStyle = "#f87171";
          ctx.lineWidth = 1.8;
          ctx.beginPath(); ctx.arc(cx, cy, 8, 0, Math.PI * 2); ctx.stroke();
          ctx.beginPath(); ctx.arc(cx, cy, 3.5, 0, Math.PI * 2); ctx.stroke();

          ctx.beginPath();
          ctx.moveTo(cx - 12, cy); ctx.lineTo(cx - 4, cy);
          ctx.moveTo(cx + 4, cy); ctx.lineTo(cx + 12, cy);
          ctx.moveTo(cx, cy - 12); ctx.lineTo(cx, cy - 4);
          ctx.moveTo(cx, cy + 4); ctx.lineTo(cx, cy + 12);
          ctx.stroke();

          if (labelText) {{
            ctx.font = "bold 10px sans-serif";
            ctx.fillStyle = "#fca5a5";
            ctx.textAlign = "right";
            ctx.textBaseline = "bottom";
            ctx.fillText(labelText, cx - 14, cy - 6);
          }}
          ctx.restore();
        }}

        function drawSingleView(ctx, w, h, seriesVals, minVal, maxVal, yAxisLabel, originVal, targetVal, targetBadge) {{
          ctx.clearRect(0, 0, w, h);

          const padL = 52, padR = 20, padT = 14, padB = 38;
          const plotW = w - padL - padR;
          const plotH = h - padT - padB;

          const xMin = -D.distancia * 0.025;
          const xMax = D.distancia * 1.06;
          const rV = Math.max(maxVal - minVal, 2.0);
          const vMin = minVal - rV * 0.22;
          const vMax = maxVal + rV * 0.28;

          const mapX = x => padL + ((x - xMin) / (xMax - xMin)) * plotW;
          const mapV = v => padT + plotH - ((v - vMin) / (vMax - vMin)) * plotH;

          ctx.strokeStyle = "#1a1a22";
          ctx.lineWidth = 1;
          ctx.font = "10px sans-serif";
          ctx.fillStyle = "#8a8a98";

          for (let i = 0; i <= 4; i++) {{
            const vVal = vMin + (i / 4) * (vMax - vMin);
            const pv = mapV(vVal);
            ctx.beginPath(); ctx.moveTo(padL, pv); ctx.lineTo(padL + plotW, pv); ctx.stroke();
            ctx.textAlign = "right"; ctx.textBaseline = "middle";
            ctx.fillText(vVal.toFixed(1), padL - 6, pv);
          }}
          for (let i = 0; i <= 4; i++) {{
            const xVal = (i / 4) * D.distancia;
            const px = mapX(xVal);
            ctx.beginPath(); ctx.moveTo(px, padT); ctx.lineTo(px, padT + plotH); ctx.stroke();
            ctx.textAlign = "center"; ctx.textBaseline = "top";
            ctx.fillText(Math.round(xVal), px, padT + plotH + 6);
          }}

          ctx.fillStyle = "#e4e4e7";
          ctx.textAlign = "center";
          ctx.fillText(`${{D.lblX}} (${{D.uDist}})`, padL + plotW / 2, h - 12);
          ctx.save();
          ctx.translate(13, padT + plotH / 2);
          ctx.rotate(-Math.PI / 2);
          ctx.fillText(`${{yAxisLabel}} (${{D.uTam}})`, 0, 0);
          ctx.restore();

          const tx = mapX(D.distancia);
          ctx.save();
          ctx.setLineDash([4, 4]);
          ctx.strokeStyle = "rgba(248, 113, 113, 0.28)";
          ctx.beginPath(); ctx.moveTo(tx, padT); ctx.lineTo(tx, padT + plotH); ctx.stroke();
          ctx.restore();

          const v0 = mapV(0);
          ctx.save();
          ctx.setLineDash([5, 4]);
          ctx.strokeStyle = "#4a4a55";
          ctx.lineWidth = 1.3;
          ctx.beginPath(); ctx.moveTo(mapX(0), v0); ctx.lineTo(tx, v0); ctx.stroke();
          ctx.restore();

          ctx.strokeStyle = "rgba(56, 189, 248, 0.25)";
          ctx.lineWidth = 2;
          ctx.beginPath();
          for (let i = 0; i < D.xVals.length; i++) {{
            const px = mapX(D.xVals[i]), pv = mapV(seriesVals[i]);
            if (i === 0) ctx.moveTo(px, pv); else ctx.lineTo(px, pv);
          }}
          ctx.stroke();

          const maxIdx = D.xVals.length - 1;
          const exactIdx = progress * maxIdx;
          const idx = Math.floor(exactIdx);
          const frac = exactIdx - idx;
          const currX = idx >= maxIdx ? D.xVals[maxIdx] : D.xVals[idx] + (D.xVals[idx + 1] - D.xVals[idx]) * frac;
          const currV = idx >= maxIdx ? seriesVals[maxIdx] : seriesVals[idx] + (seriesVals[idx + 1] - seriesVals[idx]) * frac;

          if (progress > 0) {{
            ctx.beginPath();
            for (let i = 0; i <= idx; i++) {{
              const px = mapX(D.xVals[i]), pv = mapV(seriesVals[i]);
              if (i === 0) ctx.moveTo(px, pv); else ctx.lineTo(px, pv);
            }}
            ctx.lineTo(mapX(currX), mapV(currV));

            ctx.strokeStyle = "rgba(250, 204, 21, 0.22)";
            ctx.lineWidth = 7;
            ctx.lineCap = "round";
            ctx.stroke();

            ctx.strokeStyle = "#facc15";
            ctx.lineWidth = 2.5;
            ctx.stroke();
          }}

          ctx.strokeStyle = "#71717a";
          ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(mapX(0), mapV(originVal), 4, 0, Math.PI * 2); ctx.stroke();

          drawTargetSymbol(ctx, tx, mapV(targetVal), targetBadge);

          const bx = mapX(currX), bv = mapV(currV);
          ctx.fillStyle = "rgba(250, 204, 21, 0.25)";
          ctx.beginPath(); ctx.arc(bx, bv, 10, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = "#fef08a";
          ctx.strokeStyle = "#facc15";
          ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(bx, bv, 4.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        }}

        function drawAll() {{
          const s = setupCanvas(sideCanvas);
          const tView = setupCanvas(topCanvas);
          const badge = `${{D.moaFinal}} MOA / ${{D.mradFinal}} MRAD`;
          drawSingleView(s.ctx, s.w, s.h, D.yVals, D.minY, D.maxY, D.lblY, -D.alturaMira, D.yFinal, badge);
          drawSingleView(tView.ctx, tView.w, tView.h, D.zVals, D.minZ, D.maxZ, D.lblZ, 0, D.zFinal, D.lblObj);
          progText.textContent = `${{Math.round(progress * 100)}}%`;
        }}

        function step(ts) {{
          if (!playing) return;
          if (lastTime === null) lastTime = ts;
          const dt = ts - lastTime;
          lastTime = ts;
          progress = Math.min(1, progress + dt / durationMs);
          drawAll();
          if (progress < 1) {{
            requestAnimationFrame(step);
          }} else {{
            playing = false;
            lastTime = null;
          }}
        }}

        document.getElementById("btnPlay").addEventListener("click", () => {{
          if (progress >= 1) progress = 0;
          if (!playing) {{
            playing = true;
            lastTime = null;
            requestAnimationFrame(step);
          }}
        }});

        document.getElementById("btnPause").addEventListener("click", () => {{
          playing = false;
          lastTime = null;
        }});

        document.getElementById("btnReset").addEventListener("click", () => {{
          playing = false;
          lastTime = null;
          progress = 0;
          drawAll();
        }});

        window.addEventListener("resize", drawAll);
        drawAll();
      </script>
    </body>
    </html>
    """


def construir_grafica_principal(d):
    t = d["t"]
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=[0, d["distancia"]],
        y=[0, 0],
        mode="lines",
        name=t["linea_mira"],
        line=dict(color="#555555", width=1.5, dash="dot")
    ))

    fig.add_trace(go.Scatter(
        x=d["x_vals"],
        y=d["y_proyectil_vals"],
        mode="lines",
        name=t["trayectoria_proyectil"],
        line=dict(color="#38bdf8", width=2.4, shape="spline")
    ))

    fig.add_trace(go.Scatter(
        x=d["x_vals"],
        y=d["y_rel_vals"],
        mode="lines",
        name=t["trayectoria_relativa"],
        line=dict(color="#ffffff", width=2.0, shape="spline")
    ))

    fig.add_trace(go.Scatter(
        x=d["x_vals"],
        y=d["y_ajuste_vals"],
        mode="lines",
        name=t["trayectoria_corregida"],
        line=dict(color="#9ca3af", width=1.6, dash="dash", shape="spline")
    ))

    fig.add_trace(go.Scatter(
        x=[d["distancia"]],
        y=[d["y_final_u"]],
        mode="markers",
        name=t["objetivo_label"],
        marker=dict(
            size=18,
            color="rgba(248, 113, 113, 0.15)",
            symbol="circle-open",
            line=dict(width=2.2, color="#f87171")
        ),
        showlegend=True
    ))

    fig.add_trace(go.Scatter(
        x=[0, d["distancia"]],
        y=[-d["altura_mira"], d["y_final_u"]],
        mode="markers+text",
        name=t["punto_impacto"],
        marker=dict(
            size=[8, 13],
            color=["#666666", "#ffffff"],
            symbol=["circle", "x-thin"],
            line=dict(width=2.5, color="#ffffff")
        ),
        text=[
            t["punto_origen"],
            f"{d['y_final_u']:.1f} {d['unidad_tam_corta']} ({d['mrad_exacto']:.2f} MRAD / {d['moa_exacto']:.2f} MOA)"
        ],
        textposition=["top right", "top left"],
        textfont=dict(size=10, color="#ffffff"),
        showlegend=False
    ))

    rango_y = max(d["max_y"] - d["min_y"], 2.0)
    fig.update_layout(
        paper_bgcolor="#0b0b0e",
        plot_bgcolor="#070709",
        font=dict(color="#aaaaaa", family="sans-serif", size=11),
        xaxis_title=dict(text=f"{t['eje_x']} ({d['unidad_dist_corta']})", font=dict(size=11, color="#ffffff")),
        yaxis_title=dict(text=f"{t['eje_y']} ({d['unidad_tam_corta']})", font=dict(size=11, color="#ffffff")),
        yaxis=dict(range=[d["min_y"] - rango_y * 0.2, d["max_y"] + rango_y * 0.25], gridcolor="#1a1a22", zerolinecolor="#32323e", showspikes=False),
        xaxis=dict(range=[-d["distancia"] * 0.02, d["distancia"] * 1.06], gridcolor="#1a1a22", showspikes=False),
        height=275,
        margin=dict(l=12, r=12, t=12, b=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10, color="#cccccc")),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#121212", font=dict(color="#ffffff", size=12))
    )
    return fig


def construir_grafica_superior(d):
    t = d["t"]
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=[0, d["distancia"]],
        y=[0, 0],
        mode="lines",
        name=t["linea_mira"],
        line=dict(color="#555555", width=1.5, dash="dot")
    ))

    fig.add_trace(go.Scatter(
        x=d["x_vals"],
        y=d["z_aire_vals"],
        mode="lines",
        name=t["desviacion_lateral_serie"],
        line=dict(color="#facc15", width=2.4, shape="spline"),
        fill="tozeroy",
        fillcolor="rgba(250, 204, 21, 0.05)"
    ))

    fig.add_trace(go.Scatter(
        x=[d["distancia"]],
        y=[d["z_final_u"]],
        mode="markers",
        name=t["objetivo_label"],
        marker=dict(
            size=18,
            color="rgba(248, 113, 113, 0.15)",
            symbol="circle-open",
            line=dict(width=2.2, color="#f87171")
        ),
        showlegend=True
    ))

    fig.add_trace(go.Scatter(
        x=[0, d["distancia"]],
        y=[0, d["z_final_u"]],
        mode="markers+text",
        name=t["punto_impacto"],
        marker=dict(
            size=[8, 13],
            color=["#666666", "#facc15"],
            symbol=["circle", "x-thin"],
            line=dict(width=2.2, color="#ffffff")
        ),
        text=[
            t["punto_origen"],
            f"{d['z_final_u']:.1f} {d['unidad_tam_corta']}"
        ],
        textposition=["top right", "top left"],
        textfont=dict(size=10, color="#ffffff"),
        showlegend=False
    ))

    rango_z = max(d["max_z"] - d["min_z"], 2.0)
    fig.update_layout(
        paper_bgcolor="#0b0b0e",
        plot_bgcolor="#070709",
        font=dict(color="#aaaaaa", family="sans-serif", size=11),
        xaxis_title=dict(text=f"{t['eje_x']} ({d['unidad_dist_corta']})", font=dict(size=11, color="#ffffff")),
        yaxis_title=dict(text=f"{t['eje_z']} ({d['unidad_tam_corta']})", font=dict(size=11, color="#ffffff")),
        yaxis=dict(range=[d["min_z"] - rango_z * 0.22, d["max_z"] + rango_z * 0.28], gridcolor="#1a1a22", zerolinecolor="#32323e", showspikes=False),
        xaxis=dict(range=[-d["distancia"] * 0.02, d["distancia"] * 1.06], gridcolor="#1a1a22", showspikes=False),
        height=275,
        margin=dict(l=12, r=12, t=12, b=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10, color="#cccccc")),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#121212", font=dict(color="#ffffff", size=12))
    )
    return fig


def render_explicacion_parametros(idioma: str):
    t = TEXTOS[idioma]
    bloques = EXPLICACIONES_PARAMETROS[idioma]
    with st.container(border=True):
        st.subheader(t["guia_param_titulo"])
        st.caption(t["guia_param_subtitulo"])
        cols = st.columns(2, gap="medium")
        for idx, bloque in enumerate(bloques):
            with cols[idx % 2]:
                st.markdown(f"**{bloque['seccion']}**")
                for desc in bloque["items"]:
                    st.markdown(f"- {desc}")


def render_pagina_manual(idioma: str):
    t = TEXTOS[idioma]
    if idioma == "Español":
        st.markdown("### 1. Flujo de uso")
        st.markdown(
            "- **Parámetros:** Configura distancia, unidad, mira, proyectil (`v0`, `BC`, `G1`/`G7`), atmósfera/viento y cero.\n"
            "- **Gráficas principales:** Observa la vista de perfil (elevación, cero y caída) y la vista superior (deriva lateral por viento).\n"
            "- **Simulación:** Usa el botón **Ir a simulación** para ver la animación sincronizada de ambas vistas.\n"
            "- **Manual:** Esta pantalla reúne la referencia de parámetros, unidades y alcance del modelo."
        )
        st.divider()
        render_explicacion_parametros("Español")
        st.divider()
        st.markdown("### 2. Unidades angulares y clics")
        st.markdown(
            "- **MRAD (milirradianes):** $1\\text{ mrad} \\approx 0.1\\text{ m}$ a $1000\\text{ m}$ ($\\approx 1\\text{ cm}$ a $100\\text{ m}$).\n"
            "- **MOA (minutos de arco):** $1\\text{ MOA} = \\frac{1}{60}^{\\circ}$ ($\\approx 2.9089\\text{ cm}$ a $100\\text{ m}$, o $\\approx 1.047\\text{ in}$ a $100\\text{ yd}$).\n"
            "- **Clics de torreta:** Se calculan dividiendo la corrección angular exacta entre el valor por clic seleccionado."
        )
        st.divider()
        st.markdown("### 3. Alcance y limitaciones del modelo")
        st.markdown(
            "- El modelo resuelve el ángulo de elevación para la distancia de cero e integra la trayectoria 3D con velocidad relativa al aire, Mach y atmósfera.\n"
            "- Es un modelo simplificado: no incorpora tablas oficiales de fabricantes, deriva giroscópica (*spin drift*) ni efecto Coriolis, por lo que no reemplaza pruebas reales ni calculadoras balísticas certificadas."
        )
    else:
        st.markdown("### 1. Workflow")
        st.markdown(
            "- **Parameters:** Set distance, units, optic height, projectile (`v0`, `BC`, `G1`/`G7`), atmosphere/wind, and zero.\n"
            "- **Main Charts:** Inspect the side profile (drop, zero, and angle) and top-down view (lateral wind drift).\n"
            "- **Simulation:** Click **Go to simulation** for a synchronized dual-view animation.\n"
            "- **Manual:** This view provides parameter descriptions, angular units, and model scope."
        )
        st.divider()
        render_explicacion_parametros("English")
        st.divider()
        st.markdown("### 2. Angular Units & Turret Clicks")
        st.markdown(
            "- **MRAD (milliradians):** $1\\text{ mrad} \\approx 0.1\\text{ m}$ at $1000\\text{ m}$ ($\\approx 1\\text{ cm}$ at $100\\text{ m}$).\n"
            "- **MOA (minutes of angle):** $1\\text{ MOA} = \\frac{1}{60}^{\\circ}$ ($\\approx 2.9089\\text{ cm}$ at $100\\text{ m}$, or $\\approx 1.047\\text{ in}$ at $100\\text{ yd}$).\n"
            "- **Turret Clicks:** Computed by dividing the angular correction by the selected click value."
        )
        st.divider()
        st.markdown("### 3. Model Scope & Limitations")
        st.markdown(
            "- The solver finds the zero elevation angle and integrates a 3D trajectory with relative airspeed, Mach drag scaling, and atmospheric density.\n"
            "- It remains a simplified model without official manufacturer drag tables, spin drift, or Coriolis effects, so it should not replace verified range data."
        )


pagina_slot = st.empty()

if st.session_state["pagina"] == "principal":
    with pagina_slot.container():
        t = TEXTOS[st.session_state["idioma"]]
        col_param, col_main = st.columns([1, 4], gap="large")

        with col_param:
            with st.container(border=True):
                idioma = st.selectbox(
                    t["idioma_label"],
                    ["Español", "English"],
                    index=0 if st.session_state["idioma"] == "Español" else 1,
                    help=t["idioma_help"]
                )
                st.session_state["idioma"] = idioma
                t = TEXTOS[idioma]

                st.divider()
                st.header(t["panel_entrada"])

                # 1. Objetivo y mira
                st.caption(f"**{t['sec_objetivo']}**")
                idx_dist = st.selectbox(
                    t["unidad_dist"],
                    range(len(t["unidades_dist_opciones"])),
                    index=st.session_state["idx_dist"],
                    format_func=lambda x: t["unidades_dist_opciones"][x],
                    help=t["unidad_dist_help"]
                )
                st.session_state["idx_dist"] = idx_dist

                st.number_input(t["distancia"], min_value=1.0, step=10.0, key="input_distancia", help=t["distancia_help"])

                idx_tam = st.selectbox(
                    t["unidad_tam"],
                    range(len(t["unidades_tam_opciones"])),
                    index=st.session_state["idx_tam"],
                    format_func=lambda x: t["unidades_tam_opciones"][x],
                    help=t["unidad_tam_help"]
                )
                st.session_state["idx_tam"] = idx_tam

                st.number_input(t["tamano"], step=0.5, key="input_tamano", help=t["tamano_help"])
                st.number_input(t["altura_mira"], min_value=0.0, step=0.5, key="input_altura_mira", help=t["altura_mira_help"])

                st.divider()
                # 2. Proyectil y arrastre
                st.caption(f"**{t['sec_proyectil']}**")
                st.number_input(t["velocidad_ref"], min_value=50.0, step=25.0, key="input_velocidad_ref", help=t["velocidad_ref_help"])
                st.number_input(t["bc_label"], min_value=0.05, max_value=1.50, step=0.01, format="%.3f", key="input_bc", help=t["bc_help"])

                idx_drag = st.selectbox(
                    t["drag_label"],
                    range(len(t["drag_opciones"])),
                    index=st.session_state["idx_drag"],
                    format_func=lambda x: t["drag_opciones"][x],
                    help=t["drag_help"]
                )
                st.session_state["idx_drag"] = idx_drag

                st.divider()
                # 3. Atmósfera y viento + Software nativo EE. UU. / Asistente IA
                st.caption(f"**{t['sec_atmosfera']}**")
                with st.expander("🤖 Asistente del Software y Clima EE. UU.", expanded=True):
                    perfil_sel = st.selectbox(
                        "Perfil guiado (sin saber de parámetros)",
                        options=list(PERFILES_PRINCIPIANTE.keys()),
                        index=0,
                        key="perfil_principiante_sel",
                    )
                    if st.button("Cargar perfil guiado", use_container_width=True, key="btn_cargar_perfil"):
                        cambios_p = aplicar_perfil_principiante(perfil_sel)
                        st.session_state["ia_ultimo_mensaje"] = (
                            f"Cargué **{perfil_sel}** con valores seguros iniciales para que veas las gráficas y clics de inmediato."
                        )
                        if cambios_p:
                            st.caption("Aplicado: " + ", ".join(cambios_p))
                        st.rerun()

                    st.divider()
                    estado_sel = st.selectbox(
                        "Estado de EE. UU.",
                        options=list(ESTADOS_EEUU_CLIMA.keys()),
                        index=list(ESTADOS_EEUU_CLIMA.keys()).index("Texas"),
                        key="estado_eeuu_sel",
                    )
                    usar_api = st.checkbox(
                        "Consultar clima actual (Open-Meteo)",
                        value=False,
                        key="usar_api_clima_eeuu",
                    )
                    if st.button("Sincronizar estado a parámetros", use_container_width=True, key="btn_sync_estado"):
                        res_clima = consultar_clima_estado_eeuu(estado_sel, usar_api_real=usar_api)
                        st.session_state["input_temp"] = float(res_clima["temp_c"])
                        st.session_state["input_altitud"] = float(res_clima["altitud_m"])
                        st.session_state["input_viento_vel"] = float(res_clima["viento_vel"])
                        st.session_state["input_viento_ang"] = float(res_clima["viento_ang"])
                        st.session_state["ia_ultimo_mensaje"] = (
                            f"**{res_clima['estado']}** ({res_clima['fuente']}): temperatura `{res_clima['temp_c']} °C`, "
                            f"altitud `{res_clima['altitud_m']} m` y viento `{res_clima['viento_vel']} m/s` a `{res_clima['viento_ang']}°`."
                        )
                        st.rerun()

                    prompt_ia = st.text_input(
                        "Pregunta o pide ajustar parámetros",
                        placeholder="Ej. '¿qué es BC?' o 'Colorado viento fuerte 500m'",
                        key="prompt_asistente_parametros",
                    )
                    if st.button("Consultar y configurar", use_container_width=True, key="btn_aplicar_ia"):
                        cambios, resp_ia = responder_y_configurar_ia_software(
                            prompt_ia, estado_eeuu=estado_sel, usar_api_real=usar_api
                        )
                        if cambios:
                            st.session_state["ia_ultimo_mensaje"] = (
                                f"{resp_ia}\n\n*Parámetros actualizados:* {', '.join(cambios)}"
                            )
                        else:
                            st.session_state["ia_ultimo_mensaje"] = resp_ia
                        st.rerun()

                    if st.session_state.get("ia_ultimo_mensaje"):
                        st.info(st.session_state["ia_ultimo_mensaje"])
                st.number_input(t["temp_label"], min_value=-50.0, max_value=60.0, step=1.0, key="input_temp", help=t["temp_help"])
                st.number_input(t["altitud_label"], min_value=-500.0, max_value=6000.0, step=50.0, key="input_altitud", help=t["altitud_help"])
                st.number_input(t["viento_vel_label"], min_value=0.0, max_value=50.0, step=0.5, key="input_viento_vel", help=t["viento_vel_help"])
                st.number_input(t["viento_ang_label"], min_value=0.0, max_value=360.0, step=15.0, key="input_viento_ang", help=t["viento_ang_help"])

                st.divider()
                # 4. Ángulo de tiro, cero y ajuste
                st.caption(f"**{t['sec_tiro_cero']}**")
                st.number_input(t["angulo_tiro_label"], min_value=-60.0, max_value=60.0, step=1.0, key="input_angulo_tiro", help=t["angulo_tiro_help"])
                st.number_input(t["cero_dist_label"], min_value=1.0, step=10.0, key="input_cero_dist", help=t["cero_dist_help"])

                idx_dir = st.selectbox(
                    t["dir_ajuste_label"],
                    range(len(t["dir_ajuste_opciones"])),
                    index=st.session_state["idx_dir_ajuste"],
                    format_func=lambda x: t["dir_ajuste_opciones"][x],
                    help=t["dir_ajuste_help"]
                )
                st.session_state["idx_dir_ajuste"] = idx_dir

                idx_torreta = st.selectbox(
                    t["torreta"],
                    range(len(t["torreta_opciones"])),
                    index=st.session_state["idx_torreta"],
                    format_func=lambda x: t["torreta_opciones"][x],
                    help=t["torreta_help"]
                )
                st.session_state["idx_torreta"] = idx_torreta

        d = obtener_calculos()

        with col_main:
            col_titulo, col_botones = st.columns([3.2, 1.8])
            with col_titulo:
                st.title(t["titulo"])
                st.caption(
                    f"{t['subtitulo']} · {t['dir_ajuste_label']}: **{d['dir_ajuste']}** · "
                    f"Cero: **{d['cero_dist']:g} {d['unidad_dist_corta']}** ({d['elevacion_cero_moa']:.2f} MOA)"
                )
            with col_botones:
                st.write("")
                b_col1, b_col2 = st.columns(2)
                with b_col1:
                    st.button(
                        t["ir_simulacion"],
                        help=t["ir_simulacion_help"],
                        use_container_width=True,
                        on_click=ir_a_simulacion
                    )
                with b_col2:
                    st.button(
                        t["ir_manual"],
                        help=t["ir_manual_help"],
                        use_container_width=True,
                        on_click=ir_a_manual
                    )

            g_col1, g_col2 = st.columns(2, gap="medium")
            with g_col1:
                with st.container(border=True):
                    st.caption(f"**{t['vista_perfil']}**")
                    st.plotly_chart(
                        construir_grafica_principal(d),
                        use_container_width=True,
                        config={"displayModeBar": False},
                        key="grafica_principal_perfil"
                    )
            with g_col2:
                with st.container(border=True):
                    st.caption(f"**{t['vista_superior']}**")
                    st.plotly_chart(
                        construir_grafica_superior(d),
                        use_container_width=True,
                        config={"displayModeBar": False},
                        key="grafica_principal_superior"
                    )

            r_col1, r_col2, r_col3 = st.columns(3)
            with r_col1:
                with st.container(border=True):
                    st.metric(label=t["mrad_label"], value=f"{d['mrad_exacto']:.3f} MRAD")
                    st.caption(f"{t['equiv_mrad']} {d['valor_1_mrad_cm']:.2f} cm · {d['dir_ajuste']}")
            with r_col2:
                with st.container(border=True):
                    st.metric(label=t["moa_label"], value=f"{d['moa_exacto']:.3f} MOA")
                    st.caption(f"{t['equiv_moa']} {d['valor_1_moa_cm']:.2f} cm · {d['dir_ajuste']}")
            with r_col3:
                with st.container(border=True):
                    st.metric(label=t["clics_titulo"], value=f"{round(d['clics'])} {t['clics_unidad']}")
                    st.caption(f"{t['clics_exacto']} {d['clics']:.2f} · {d['dir_ajuste']}")



elif st.session_state["pagina"] == "simulacion":
    d = obtener_calculos()
    t = d["t"]
    with pagina_slot.container():
        col_enc, col_botones = st.columns([3.2, 1.8])
        with col_enc:
            st.title(t["sim_titulo"])
            st.caption(t["sim_subtitulo"])
        with col_botones:
            st.write("")
            b_col1, b_col2 = st.columns(2)
            with b_col1:
                st.button(
                    t["volver_principal"],
                    use_container_width=True,
                    on_click=volver_a_principal
                )
            with b_col2:
                st.button(
                    t["ir_manual"],
                    help=t["ir_manual_help"],
                    use_container_width=True,
                    on_click=ir_a_manual
                )

        components.html(
            render_simulacion_instantanea_html(d),
            height=620,
            scrolling=False
        )

else:
    t = TEXTOS[st.session_state["idioma"]]
    with pagina_slot.container():
        col_enc, col_botones = st.columns([3.5, 1.5])
        with col_enc:
            st.title(t["manual_titulo"])
            st.caption(t["manual_subtitulo"])
        with col_botones:
            st.write("")
            st.button(
                t["volver_principal"],
                use_container_width=True,
                on_click=volver_a_principal
            )

        render_pagina_manual(st.session_state["idioma"])
