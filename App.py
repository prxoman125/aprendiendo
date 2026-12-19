import streamlit as st
import streamlit.components.v1 as components
import math
import json
import re
import plotly.graph_objects as go
import os
import urllib.request
import urllib.error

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

# --- CSS PARA ESTILOS, MODO OSCURO, BUSCADOR SUPERIOR Y TEXTO FLOTANTE ---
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
            padding-top: 1.5rem;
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
        .ai-topbar {
            background: linear-gradient(180deg, #111318 0%, #0b0c10 100%);
            border: 1px solid #262a36;
            border-radius: 10px;
            padding: 12px 16px;
            margin-bottom: 14px;
        }
        .ai-answer-box {
            background: #0d1117;
            border: 1px solid #2b3a4a;
            border-left: 4px solid #38bdf8;
            border-radius: 8px;
            padding: 12px 16px;
            margin-top: 8px;
            margin-bottom: 14px;
            font-size: 0.92rem;
            line-height: 1.5;
        }
        .floating-chart-note {
            position: relative;
            background: rgba(13, 18, 28, 0.96);
            border: 1px solid #38bdf8;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.72), 0 0 0 1px rgba(56, 189, 248, 0.18);
            border-radius: 10px;
            padding: 12px 14px;
            margin-top: 8px;
            margin-bottom: 8px;
            font-size: 0.86rem;
            line-height: 1.45;
        }
        .floating-chart-badge {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 600;
            color: #7dd3fc !important;
            background: rgba(56, 189, 248, 0.14);
            border: 1px solid rgba(56, 189, 248, 0.35);
            border-radius: 999px;
            padding: 2px 8px;
            margin-bottom: 6px;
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
        "elev_titulo": "Elevación (Arriba / Abajo)",
        "deriva_titulo": "Deriva / Viento (Izquierda / Derecha)",
        "desv_radial_label": "Desviación radial total",
        "desv_radial_nota": "Dato informativo (hipotenusa de Y y Z); no se convierte a clics de torreta.",
        "equiv_mrad": "1 MRAD =",
        "equiv_moa": "1 MOA =",
        "clics_unidad": "clics",
        "clics_01_mrad": "Clics (0.1 MRAD):",
        "clics_025_moa": "Clics (1/4 MOA):",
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
        "camara_lenta_label": "Cámara lenta",
        "tiempo_vuelo_label": "Tiempo estimado de vuelo",
        "tiempo_vuelo_desc": "Velocidad final estimada:",
        "dist_recorrida_label": "Distancia total",
        "dist_recorrida_desc": "Cero:",
        "desv_final_label": "Caída / Deriva final",
        "desv_final_desc": "Densidad aire:",
        "guia_param_titulo": "Guía rápida de parámetros de entrada",
        "guia_param_subtitulo": "Qué representa cada campo y cómo influye en la trayectoria y los clics.",
        "manual_titulo": "Manual de la Calculadora Balística",
        "manual_subtitulo": "Referencia detallada de parámetros, lectura de resultados, simulación y limitaciones del modelo.",
        "ai_placeholder": "Pregunta cualquier cosa sobre tus cálculos, MRAD/MOA, clics, viento, cero, atmósfera o escenarios...",
        "ai_btn": "Preguntar a la IA",
        "ai_apply": "Aplicar parámetros sugeridos por la IA",
        "ai_applied_msg": "Parámetros actualizados según el análisis de la IA.",
        "ai_clear": "Limpiar",
        "ai_badge": "Copiloto Balístico IA (Motor Interno)",
        "btn_explicar_grafica": "IA: Explicar gráfica con valores activos",
        "btn_ocultar_grafica": "Ocultar explicación IA",
        "flotante_badge": "Explicación IA · Valores activos"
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
        "viento_vel_help": "Magnitude of wind acting along the trajectory.",
        "viento_ang_label": "Wind angle (°)",
        "viento_ang_help": "0° = headwind, 90° = crosswind from right, 180° = tailwind, 270° = from left.",
        "angulo_tiro_label": "Shot angle (°)",
        "angulo_tiro_help": "Uphill (+)/downhill (-) inclination; scales perpendicular gravity by cos(θ).",
        "cero_dist_label": "Zero distance",
        "cero_dist_help": "Range where the bullet crosses the line of sight (solves actual elevation angle).",
        "dir_ajuste_label": "Correction direction",
        "dir_ajuste_help": "Indicates which direction to adjust impact on the scope.",
        "dir_ajuste_opciones": [
            "Arriba / Derecha",
            "Arriba / Izquierda",
            "Abajo / Derecha",
            "Abajo / Izquierda"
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
        "elev_titulo": "Elevation (Arriba / Abajo)",
        "deriva_titulo": "Windage / Drift (Izquierda / Derecha)",
        "desv_radial_label": "Desviación radial total",
        "desv_radial_nota": "Informational only (hypotenuse of Y and Z); not converted to turret clicks.",
        "equiv_mrad": "1 MRAD =",
        "equiv_moa": "1 MOA =",
        "clics_unidad": "clicks",
        "clics_01_mrad": "Clicks (0.1 MRAD):",
        "clics_025_moa": "Clicks (1/4 MOA):",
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
        "camara_lenta_label": "Slow motion",
        "tiempo_vuelo_label": "Estimated flight time",
        "tiempo_vuelo_desc": "Estimated final velocity:",
        "dist_recorrida_label": "Total distance",
        "dist_recorrida_desc": "Zero:",
        "desv_final_label": "Final drop / drift",
        "desv_final_desc": "Air density:",
        "guia_param_titulo": "Quick Guide to Input Parameters",
        "guia_param_subtitulo": "What each parameter means and how it affects trajectory and clicks.",
        "manual_titulo": "Ballistic Calculator Manual",
        "manual_subtitulo": "Detailed reference for parameters, outputs, simulation, and model scope.",
        "ai_placeholder": "Ask anything about your calculations, MRAD/MOA, clicks, wind, zero, atmosphere, or scenarios...",
        "ai_btn": "Ask AI",
        "ai_apply": "Apply AI-suggested parameters",
        "ai_applied_msg": "Parameters updated from AI analysis.",
        "ai_clear": "Clear",
        "ai_badge": "Ballistic AI Copilot (Built-in Engine)",
        "btn_explicar_grafica": "AI: Explain chart with active values",
        "btn_ocultar_grafica": "Hide AI explanation",
        "flotante_badge": "AI Explanation · Active values"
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
                ("**Dirección de corrección:** Asigna los componentes vertical (`Arriba` / `Abajo`) a Elevación y horizontal (`Derecha` / `Izquierda`) a Deriva, mostrando el sentido real para llevar el impacto al centro."),
                ("**Valor por clic:** Paso angular de tu torreta (`0.1 MRAD`, `0.05 MRAD`, `1/4 MOA`, `1/8 MOA` o `1/2 MOA`) para estimar los clics de cada eje por separado."),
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
                ("**Correction direction:** Assigns vertical (`Arriba` / `Abajo`) to Elevation and horizontal (`Derecha` / `Izquierda`) to Windage, aligned with moving impact to target center."),
                ("**Turret click value:** Angular value per click (`0.1 MRAD`, `0.05 MRAD`, `1/4 MOA`, `1/8 MOA`, or `1/2 MOA`) for independent axis clicks."),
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
    "ai_query": "",
    "ai_respuesta": "",
    "ai_historial": [],
    "ai_sugerencia_params": None,
    "ai_aviso_aplicado": "",
    "flotante_perfil": False,
    "flotante_superior": False,
    "flotante_sim_perfil": False,
    "flotante_sim_superior": False,
    "bot_minimizado": False,
    "bot_voz_activa": True,
    "bot_estado": "locked",
    "bot_focus_chat": False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def ir_a_simulacion():
    st.session_state["pagina"] = "simulacion"


def ir_a_manual():
    st.session_state["pagina"] = "manual"


def volver_a_principal():
    st.session_state["pagina"] = "principal"


def toggle_flotante(clave: str):
    st.session_state[clave] = not st.session_state.get(clave, False)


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


def parsear_direccion_entrada(dir_ajuste: str):
    """Extrae los componentes vertical (Arriba/Abajo) y horizontal (Derecha/Izquierda) seleccionados."""
    partes = [p.strip() for p in dir_ajuste.split("/")]
    vert_sel = partes[0] if len(partes) > 0 and partes[0] in ("Arriba", "Abajo") else "Arriba"
    horiz_sel = partes[1] if len(partes) > 1 and partes[1] in ("Derecha", "Izquierda") else "Derecha"
    return vert_sel, horiz_sel


def calcular_clics_eje(mrad_val: float, moa_val: float, idx_torreta: int) -> float:
    """Calcula los clics para un eje dado según el paso de torreta seleccionado."""
    if idx_torreta == 0:
        return mrad_val / 0.1
    elif idx_torreta == 1:
        return mrad_val / 0.05
    elif idx_torreta == 2:
        return moa_val / 0.25
    elif idx_torreta == 3:
        return moa_val / 0.125
    else:
        return moa_val / 0.50


def obtener_calculos(overrides: dict | None = None):
    """Ejecuta el motor balístico principal usando st.session_state o un diccionario de overrides."""
    ov = overrides or {}

    def _get(clave):
        return ov[clave] if clave in ov else st.session_state[clave]

    idioma = st.session_state["idioma"]
    t = TEXTOS[idioma]
    idx_dist = int(_get("idx_dist"))
    distancia = float(_get("input_distancia"))
    idx_tam = int(_get("idx_tam"))
    tamano = float(_get("input_tamano"))
    altura_mira = float(_get("input_altura_mira"))
    velocidad_ref = float(_get("input_velocidad_ref"))
    bc = float(_get("input_bc"))
    drag_tabla = t["drag_opciones"][int(_get("idx_drag"))]
    temp_c = float(_get("input_temp"))
    altitud_m = float(_get("input_altitud"))
    viento_vel = float(_get("input_viento_vel"))
    viento_ang = float(_get("input_viento_ang"))
    angulo_tiro = float(_get("input_angulo_tiro"))
    cero_dist = float(_get("input_cero_dist"))
    dir_ajuste = t["dir_ajuste_opciones"][int(_get("idx_dir_ajuste"))]
    idx_torreta = int(_get("idx_torreta"))
    torreta_label = t["torreta_opciones"][idx_torreta]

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

    vert_sel, horiz_sel = parsear_direccion_entrada(dir_ajuste)

    if abs(y_final_m) < 1e-6:
        dir_elev_real = vert_sel
    else:
        dir_elev_real = "Arriba" if y_final_m < 0.0 else "Abajo"

    if abs(z_final_m) < 1e-6:
        dir_deriva_real = horiz_sel
    else:
        dir_deriva_real = "Izquierda" if z_final_m > 0.0 else "Derecha"

    angulo_elev_rad = math.atan(abs(y_final_m) / max(dist_m, 1.0))
    mrad_elev = angulo_elev_rad * 1000.0
    moa_elev = math.degrees(angulo_elev_rad) * 60.0
    clics_elev_01_mrad = mrad_elev / 0.1
    clics_elev_025_moa = moa_elev / 0.25
    clics_elev_sel = calcular_clics_eje(mrad_elev, moa_elev, idx_torreta)

    angulo_deriva_rad = math.atan(abs(z_final_m) / max(dist_m, 1.0))
    mrad_deriva = angulo_deriva_rad * 1000.0
    moa_deriva = math.degrees(angulo_deriva_rad) * 60.0
    clics_deriva_01_mrad = mrad_deriva / 0.1
    clics_deriva_025_moa = moa_deriva / 0.25
    clics_deriva_sel = calcular_clics_eje(mrad_deriva, moa_deriva, idx_torreta)

    desv_radial_m = math.hypot(y_final_m, z_final_m)
    desv_radial_u = desv_radial_m * factor_m_a_unidad_tam
    angulo_radial_rad = math.atan(desv_radial_m / max(dist_m, 1.0))
    mrad_radial = angulo_radial_rad * 1000.0
    moa_radial = math.degrees(angulo_radial_rad) * 60.0

    valor_1_mrad_cm = (dist_m * math.tan(0.001)) * 100.0
    valor_1_moa_cm = (dist_m * math.tan(math.radians(1.0 / 60.0))) * 100.0

    if idx_torreta == 0:
        angulo_clic_elev_rad = round(angulo_elev_rad * 1000.0 / 0.1) * 0.1 * 0.001
    elif idx_torreta == 1:
        angulo_clic_elev_rad = round(angulo_elev_rad * 1000.0 / 0.05) * 0.05 * 0.001
    elif idx_torreta == 2:
        angulo_clic_elev_rad = math.radians(round(math.degrees(angulo_elev_rad) * 60.0 / 0.25) * 0.25 / 60.0)
    elif idx_torreta == 3:
        angulo_clic_elev_rad = math.radians(round(math.degrees(angulo_elev_rad) * 60.0 / 0.125) * 0.125 / 60.0)
    else:
        angulo_clic_elev_rad = math.radians(round(math.degrees(angulo_elev_rad) * 60.0 / 0.50) * 0.50 / 60.0)

    signo_elev = 1.0 if dir_elev_real == "Arriba" else -1.0
    angulo_clic_elev_con_signo = signo_elev * angulo_clic_elev_rad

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
        ajuste_u = (m["x_m"] * math.tan(angulo_clic_elev_con_signo)) * factor_m_a_unidad_tam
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
        "vert_sel": vert_sel,
        "horiz_sel": horiz_sel,
        "dir_elev_real": dir_elev_real,
        "dir_deriva_real": dir_deriva_real,
        "torreta_label": torreta_label,
        "unidad_tam_corta": unidad_tam_corta,
        "mrad_elev": mrad_elev,
        "moa_elev": moa_elev,
        "clics_elev_01_mrad": clics_elev_01_mrad,
        "clics_elev_025_moa": clics_elev_025_moa,
        "clics_elev_sel": clics_elev_sel,
        "mrad_deriva": mrad_deriva,
        "moa_deriva": moa_deriva,
        "clics_deriva_01_mrad": clics_deriva_01_mrad,
        "clics_deriva_025_moa": clics_deriva_025_moa,
        "clics_deriva_sel": clics_deriva_sel,
        "desv_radial_u": desv_radial_u,
        "mrad_radial": mrad_radial,
        "moa_radial": moa_radial,
        "valor_1_mrad_cm": valor_1_mrad_cm,
        "valor_1_moa_cm": valor_1_moa_cm,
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


def _obtener_api_key_gemini() -> str:
    try:
        if "GEMINI_API_KEY" in st.secrets and st.secrets["GEMINI_API_KEY"]:
            return str(st.secrets["GEMINI_API_KEY"])
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY", "").strip()


def _validar_parametros_balisticos(sugerencia: dict, d: dict, pregunta: str) -> dict:
    """Valida y acota los parámetros sugeridos por la IA dentro de rangos balísticos reales."""
    ql = pregunta.lower()
    pide_subsonica = any(k in ql for k in ["subsónic", "subsonic", "subsónica", "subsonico"])
    pide_artico = any(k in ql for k in ["ártic", "artic", "extremo", "congel", "bajo cero"])

    s = dict(sugerencia)
    idx_dist = s.get("idx_dist", st.session_state["idx_dist"])
    dist_val = s.get("input_distancia", d["distancia"])
    factor_dist = 1.0 if idx_dist == 0 else 0.9144
    dist_m = max(1.0, float(dist_val) * factor_dist)

    if dist_m <= 150.0:
        if "input_velocidad_ref" not in s:
            s["input_velocidad_ref"] = 330.0 if pide_subsonica else 360.0
        s["input_velocidad_ref"] = max(280.0, min(400.0 if pide_subsonica else 880.0, float(s["input_velocidad_ref"])))
        if "input_bc" not in s:
            s["input_bc"] = 0.140
        s["input_bc"] = max(0.100, min(0.300, float(s["input_bc"])))
    elif dist_m <= 600.0:
        if "input_velocidad_ref" not in s:
            s["input_velocidad_ref"] = 815.0
        if not pide_subsonica:
            s["input_velocidad_ref"] = max(750.0, min(880.0, float(s["input_velocidad_ref"])))
        if "input_bc" not in s:
            s["input_bc"] = 0.250
        s["input_bc"] = max(0.200, min(0.350, float(s["input_bc"])))
        s["idx_drag"] = 1
    else:
        if "input_velocidad_ref" not in s:
            s["input_velocidad_ref"] = 870.0
        if not pide_subsonica:
            s["input_velocidad_ref"] = max(800.0, min(950.0, float(s["input_velocidad_ref"])))
        if "input_bc" not in s:
            s["input_bc"] = 0.320
        s["input_bc"] = max(0.250, min(0.450, float(s["input_bc"])))
        s["idx_drag"] = 1

    if "input_angulo_tiro" in s:
        s["input_angulo_tiro"] = round(max(-45.0, min(45.0, float(s["input_angulo_tiro"]))), 3)

    if not pide_artico:
        temp_actual = float(s.get("input_temp", st.session_state["input_temp"]))
        if temp_actual < 15.0 or temp_actual > 25.0 or "input_temp" in s:
            s["input_temp"] = max(15.0, min(25.0, temp_actual if 15.0 <= temp_actual <= 25.0 else 20.0))

    alt_actual = float(s.get("input_altitud", st.session_state["input_altitud"]))
    if alt_actual < 0.0 or alt_actual > 2000.0 or "input_altitud" in s:
        s["input_altitud"] = max(0.0, min(2000.0, alt_actual if 0.0 <= alt_actual <= 2000.0 else 100.0))

    if "input_viento_vel" in s:
        s["input_viento_vel"] = max(1.0, min(6.0, float(s["input_viento_vel"])))
    else:
        v_act = float(st.session_state["input_viento_vel"])
        if v_act <= 0.0 or v_act > 12.0:
            s["input_viento_vel"] = 3.0

    if "input_cero_dist" not in s:
        cero_m = 100.0 if dist_m >= 100.0 else max(25.0, round(dist_m * 0.5, 1))
        s["input_cero_dist"] = round(cero_m / factor_dist, 1)

    return s


def _extraer_sugerencia_parametros(pregunta: str, d: dict) -> dict:
    """Extrae parámetros mencionados en el mensaje y calcula el ángulo geométrico real con atan2."""
    ql = pregunta.lower().replace(",", ".")
    sugerencia = {}

    m_km = re.search(r"(\d+(?:\.\d+)?)\s*(?:km|kil[oó]metros?)", ql)
    m_dist = re.search(
        r"(?:a|de|objetivo(?:\s+(?:a|de|en))?|distancia(?:\s+(?:a|de|en))?|hasta)\s*(\d+(?:\.\d+)?)\s*(?:metros?|m\b|yardas?|yd\b)",
        ql
    )
    if not m_dist:
        m_dist = re.search(r"(\d+(?:\.\d+)?)\s*(?:metros?|m\b|yardas?|yd\b)", ql)

    dist_m_detectada = None
    if m_km:
        dist_m_detectada = float(m_km.group(1)) * 1000.0
        sugerencia["idx_dist"] = 0
        sugerencia["input_distancia"] = dist_m_detectada
    elif m_dist:
        val = float(m_dist.group(1))
        unidad_txt = m_dist.group(0)
        es_yd = ("yard" in unidad_txt) or re.search(r"\byd\b", unidad_txt) is not None
        sugerencia["idx_dist"] = 1 if es_yd else 0
        sugerencia["input_distancia"] = val
        dist_m_detectada = val * (0.9144 if es_yd else 1.0)

    m_alt_obj = re.search(
        r"(?:altura\s+(?:del\s+objetivo|objetivo)|encima(?:\s+del\s+ca[ñn][oó]n)?|arriba|abajo|debajo|desviaci[oó]n)\D{0,15}(\d+(?:\.\d+)?)\s*(cm|cent[ií]metros?|mm|mil[ií]metros?|in|pulgadas?|m\b|metros?)",
        ql
    )
    if not m_alt_obj:
        m_alt_obj = re.search(
            r"(\d+(?:\.\d+)?)\s*(cm|cent[ií]metros?|mm|mil[ií]metros?|in|pulgadas?|m\b|metros?)\s+(?:encima|arriba|abajo|debajo|del\s+ca[ñn][oó]n)",
            ql
        )

    dist_efectiva = dist_m_detectada if dist_m_detectada is not None else d["dist_m"]

    if m_alt_obj:
        val_h = float(m_alt_obj.group(1))
        u_h = m_alt_obj.group(2)
        es_neg = any(neg in ql for neg in ["abajo", "debajo", "bajo"])

        if "mm" in u_h or "mil" in u_h:
            altura_m = val_h / 1000.0
            sugerencia["idx_tam"] = 1
            sugerencia["input_tamano"] = -val_h if es_neg else val_h
        elif "in" in u_h or "pulg" in u_h:
            altura_m = val_h * 0.0254
            sugerencia["idx_tam"] = 2
            sugerencia["input_tamano"] = -val_h if es_neg else val_h
        elif u_h.startswith("m"):
            altura_m = val_h
            sugerencia["idx_tam"] = 0
            val_cm = val_h * 100.0
            sugerencia["input_tamano"] = -val_cm if es_neg else val_cm
        else:
            altura_m = val_h / 100.0
            sugerencia["idx_tam"] = 0
            sugerencia["input_tamano"] = -val_h if es_neg else val_h

        altura_m_con_signo = -altura_m if es_neg else altura_m
        angulo_real_deg = math.degrees(math.atan2(altura_m_con_signo, max(dist_efectiva, 1.0)))
        sugerencia["input_angulo_tiro"] = round(angulo_real_deg, 3)

    m_v0 = re.search(r"(?:v0|velocidad(?:\s+inicial)?)\D{0,12}(\d+(?:\.\d+)?)\s*(?:m/s|mps)?", ql)
    if m_v0:
        sugerencia["input_velocidad_ref"] = float(m_v0.group(1))

    m_bc = re.search(r"\bbc\b\D{0,8}(0?\.\d+|1\.[0-5]\d*)", ql)
    if m_bc:
        sugerencia["input_bc"] = float(m_bc.group(1))
    if "g1" in ql and "g7" not in ql:
        sugerencia["idx_drag"] = 0
    elif "g7" in ql:
        sugerencia["idx_drag"] = 1

    m_viento = re.search(r"viento\D{0,12}(\d+(?:\.\d+)?)\s*(?:m/s)?", ql)
    if m_viento:
        sugerencia["input_viento_vel"] = float(m_viento.group(1))
    if "izquierda" in ql:
        sugerencia["input_viento_ang"] = 270.0
    elif "derecha" in ql:
        sugerencia["input_viento_ang"] = 90.0
    elif "frente" in ql:
        sugerencia["input_viento_ang"] = 0.0
    elif "cola" in ql:
        sugerencia["input_viento_ang"] = 180.0

    m_ang = re.search(r"[aá]ngulo(?:\s+de\s+tiro)?\D{0,10}(-?\d+(?:\.\d+)?)\s*°?", ql)
    if m_ang and not m_alt_obj:
        sugerencia["input_angulo_tiro"] = float(m_ang.group(1))

    if sugerencia:
        sugerencia = _validar_parametros_balisticos(sugerencia, d, pregunta)

    return sugerencia


def _consultar_gemini_si_disponible(pregunta: str, contexto_resumen: str, idioma: str) -> str:
    api_key = _obtener_api_key_gemini()
    if not api_key:
        return ""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
    prompt_sistema = (
        "Eres el copiloto balístico avanzado integrado en una Calculadora Balística en Streamlit. "
        "Debes generar únicamente parámetros balísticos REALISTAS y COHERENTES con el escenario solicitado. "
        "REGLAS OBLIGATORIAS:\n"
        "1. Selección realista de proyectil según la distancia:\n"
        "   - Corta distancia (0-150 m): calibres subsónicos o ligeros (v0: 280-400 m/s, BC: 0.100-0.200).\n"
        "   - Media distancia (150-600 m): rifles estándar (v0: 750-880 m/s, BC G7: 0.200-0.300).\n"
        "   - Larga distancia (600-1500+ m): rifles de precisión supersónicos (v0: 800-950 m/s, BC G7: 0.250-0.400). "
        "NUNCA sugieras velocidades menores a 700 m/s para 1000 m salvo que el usuario pida munición subsónica.\n"
        "2. Cálculo geométrico exacto del ángulo de tiro (°): si el usuario indica altura del objetivo encima/debajo "
        "del cañón, usa atan2(altura_en_metros, distancia_en_metros) convertido a grados (+ si encima, - si debajo). "
        "Ejemplo: 30 cm (0.30 m) encima a 1000 m = +0.017° (~0.02°), nunca -60°.\n"
        "3. Atmósfera y viento normales por defecto: temperatura 15 °C a 25 °C (nunca -50 °C salvo clima ártico), "
        "altitud 0 m a 2000 m s.n.m. (nunca negativa), viento moderado entre 1 m/s y 6 m/s.\n"
        "4. Valida que los valores sean realistas para evitar caídas absurdas y usa SIEMPRE los valores exactos "
        "calculados por el motor físico del escenario sugerido.\n"
        f"Responde en el idioma seleccionado: {idioma}.\n\n"
        f"ESTADO ACTUAL Y VALORES EXACTOS DEL MOTOR:\n{contexto_resumen}"
    )
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"{prompt_sistema}\n\nConsulta del usuario: {pregunta}"}
                ]
            }
        ]
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            candidatos = data.get("candidates", [])
            if candidatos:
                partes = candidatos[0].get("content", {}).get("parts", [])
                texto = "".join(p.get("text", "") for p in partes).strip()
                return texto
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError):
        return ""
    return ""


def responder_asistente_avanzado(pregunta: str, d: dict):
    """Ejecuta el motor físico principal con los parámetros sugeridos para que los números coincidan al 100%."""
    q = pregunta.strip()
    if not q:
        return "", {}
    ql = q.lower()

    sugerencia = _extraer_sugerencia_parametros(q, d)
    sim_d = obtener_calculos(overrides=sugerencia) if sugerencia else d

    resumen = (
        f"Distancia: {sim_d['distancia']:g} {sim_d['unidad_dist_corta']} | "
        f"Cero: {sim_d['cero_dist']:g} {sim_d['unidad_dist_corta']} | "
        f"v0: {sim_d['velocidad_ref']:g} m/s | BC: {sim_d['bc']:.3f} ({sim_d['drag_tabla']}) | "
        f"Viento: {sim_d['viento_vel']:g} m/s a {sim_d['viento_ang']:g}° | "
        f"Ángulo tiro: {sim_d['angulo_tiro']:g}° | "
        f"Tiempo vuelo: {sim_d['tiempo_vuelo_s']:.3f} s | Velocidad final: {sim_d['v_final_mps']:.1f} m/s | "
        f"Desviación vertical Y final: {sim_d['y_final_u']:.2f} {sim_d['unidad_tam_corta']} | "
        f"Desviación lateral Z final: {sim_d['z_final_u']:.2f} {sim_d['unidad_tam_corta']} | "
        f"Elevación ({sim_d['dir_elev_real']}): {sim_d['mrad_elev']:.3f} MRAD / {sim_d['moa_elev']:.3f} MOA | "
        f"Deriva ({sim_d['dir_deriva_real']}): {sim_d['mrad_deriva']:.3f} MRAD / {sim_d['moa_deriva']:.3f} MOA | "
        f"Desviación radial total: {sim_d['mrad_radial']:.3f} MRAD / {sim_d['moa_radial']:.3f} MOA"
    )

    remota = _consultar_gemini_si_disponible(q, resumen, d["idioma"])
    if remota:
        return remota, sugerencia

    es = (d["idioma"] == "Español")
    bloques = []

    pide_clics_mrad_moa = any(k in ql for k in ["clic", "clics", "click", "mrad", "mil", "moa", "torreta", "turret", "radial"])
    pide_viento = any(k in ql for k in ["viento", "wind", "deriva", "drift", "lateral", "cruzado", "frente", "cola"])
    pide_cero_mira = any(k in ql for k in ["cero", "zero", "mira", "scope", "altura", "sight", "elevación", "elevacion"])
    pide_atmosfera = any(k in ql for k in ["temperatura", "altitud", "densidad", "aire", "sonido", "mach", "atmósfera", "atmosfera", "clima"])
    pide_proyectil = any(k in ql for k in ["bc", "coeficiente", "arrastre", "drag", "g1", "g7", "v0", "velocidad", "tiempo de vuelo", "flight time"])
    pide_angulo = any(k in ql for k in ["ángulo", "angulo", "inclinación", "inclinacion", "subir", "bajar", "uphill", "downhill"])

    if es:
        if pide_clics_mrad_moa:
            bloques.append(
                "**Correcciones por eje independiente (sin combinar hipotenusa para clics):**\n"
                f"- **Elevación ({sim_d['dir_elev_real']}):** {sim_d['y_final_u']:.2f} {sim_d['unidad_tam_corta']} → "
                f"**{sim_d['mrad_elev']:.3f} MRAD** / **{sim_d['moa_elev']:.3f} MOA**. "
                f"Clics: **{round(sim_d['clics_elev_01_mrad'])}** a `0.1 MRAD` ({sim_d['clics_elev_01_mrad']:.2f} exactos), "
                f"**{round(sim_d['clics_elev_025_moa'])}** a `1/4 MOA` ({sim_d['clics_elev_025_moa']:.2f} exactos), "
                f"y **{round(sim_d['clics_elev_sel'])}** en tu torreta *({sim_d['torreta_label']})*.\n"
                f"- **Deriva / Viento ({sim_d['dir_deriva_real']}):** {sim_d['z_final_u']:.2f} {sim_d['unidad_tam_corta']} → "
                f"**{sim_d['mrad_deriva']:.3f} MRAD** / **{sim_d['moa_deriva']:.3f} MOA**. "
                f"Clics: **{round(sim_d['clics_deriva_01_mrad'])}** a `0.1 MRAD` ({sim_d['clics_deriva_01_mrad']:.2f} exactos), "
                f"**{round(sim_d['clics_deriva_025_moa'])}** a `1/4 MOA` ({sim_d['clics_deriva_025_moa']:.2f} exactos), "
                f"y **{round(sim_d['clics_deriva_sel'])}** en tu torreta *({sim_d['torreta_label']})*.\n"
                f"- **Desviación radial total (informativa):** {sim_d['desv_radial_u']:.2f} {sim_d['unidad_tam_corta']} "
                f"(**{sim_d['mrad_radial']:.3f} MRAD** / **{sim_d['moa_radial']:.3f} MOA**) — no se convierte a clics."
            )

        if pide_viento:
            bloques.append(
                "**Análisis de viento y deriva lateral:**\n"
                f"- Viento: **{sim_d['viento_vel']:g} m/s** desde **{sim_d['viento_ang']:g}°** (`0°` frente, `90°` derecha, `180°` cola, `270°` izquierda).\n"
                f"- Desviación lateral final: **{sim_d['z_final_u']:.2f} {sim_d['unidad_tam_corta']}**, requiriendo ajuste hacia **{sim_d['dir_deriva_real']}** "
                f"(**{sim_d['mrad_deriva']:.3f} MRAD** / **{sim_d['moa_deriva']:.3f} MOA**)."
            )

        if pide_cero_mira:
            bloques.append(
                "**Cero, altura de mira y elevación:**\n"
                f"- Cero a **{sim_d['cero_dist']:g} {sim_d['unidad_dist_corta']}** con elevación resuelta de **{sim_d['elevacion_cero_moa']:.2f} MOA** "
                f"y altura de mira de **{sim_d['altura_mira']:g} {sim_d['unidad_tam_corta']}**.\n"
                f"- A **{sim_d['distancia']:g} {sim_d['unidad_dist_corta']}**, la desviación vertical es **{sim_d['y_final_u']:.2f} {sim_d['unidad_tam_corta']}** "
                f"(sentido real al centro: **{sim_d['dir_elev_real']}**)."
            )

        if pide_atmosfera:
            mach_final = sim_d["v_final_mps"] / max(sim_d["velocidad_sonido"], 1.0)
            bloques.append(
                "**Atmósfera y régimen de velocidad:**\n"
                f"- Con **{sim_d['temp_c']:g} °C** y **{sim_d['altitud_m']:g} m s.n.m.**, la densidad del aire es **{sim_d['densidad_aire']:.3f} kg/m³** "
                f"y la velocidad del sonido es **{sim_d['velocidad_sonido']:.1f} m/s**.\n"
                f"- El proyectil llega a **{sim_d['v_final_mps']:.1f} m/s** (Mach **{mach_final:.2f}**)."
            )

        if pide_proyectil:
            bloques.append(
                "**Proyectil, arrastre y tiempo de vuelo:**\n"
                f"- Configuración: **v0 = {sim_d['velocidad_ref']:g} m/s**, **BC = {sim_d['bc']:.3f}**, curva **{sim_d['drag_tabla']}**.\n"
                f"- Tiempo de vuelo a **{sim_d['distancia']:g} {sim_d['unidad_dist_corta']}**: **{sim_d['tiempo_vuelo_s']:.3f} s**, "
                f"velocidad final estimada: **{sim_d['v_final_mps']:.1f} m/s**."
            )

        if pide_angulo:
            bloques.append(
                "**Ángulo de tiro (inclinación):**\n"
                f"- Ángulo: **{sim_d['angulo_tiro']:g}°**. La gravedad perpendicular efectiva se escala por $\\cos({sim_d['angulo_tiro']:g}^\\circ) = {math.cos(math.radians(sim_d['angulo_tiro'])):.4f}$."
            )

        if not bloques or sugerencia:
            bloques.append("**1. Análisis del escenario y física del vuelo (motor sincronizado):**")
            bloques.append(
                f"- Para **{sim_d['distancia']:g} {sim_d['unidad_dist_corta']}** con cero a **{sim_d['cero_dist']:g} {sim_d['unidad_dist_corta']}**, "
                f"viento de **{sim_d['viento_vel']:g} m/s** a **{sim_d['viento_ang']:g}°** y ángulo de tiro **{sim_d['angulo_tiro']:g}°**: "
                f"tiempo de vuelo **{sim_d['tiempo_vuelo_s']:.3f} s**, velocidad final **{sim_d['v_final_mps']:.1f} m/s**, "
                f"desviación vertical final **{sim_d['y_final_u']:.2f} {sim_d['unidad_tam_corta']}** y deriva lateral final "
                f"**{sim_d['z_final_u']:.2f} {sim_d['unidad_tam_corta']}**."
            )

            if sugerencia:
                bloques.append("\n**2. Parámetros realistas sugeridos:**")
                if "input_distancia" in sugerencia:
                    bloques.append(f"- **Distancia al objetivo:** ajustar a **{sugerencia['input_distancia']:g}** en **{TEXTOS['Español']['unidades_dist_opciones'][sugerencia['idx_dist']]}**.")
                if "input_angulo_tiro" in sugerencia:
                    bloques.append(f"- **Ángulo de tiro:** **{sugerencia['input_angulo_tiro']:+.3f}°** (calculado geométricamente con $\\text{{atan2}}$).")
                if "input_velocidad_ref" in sugerencia:
                    bloques.append(f"- **Velocidad inicial v0:** **{sugerencia['input_velocidad_ref']:g} m/s**.")
                if "input_bc" in sugerencia or "idx_drag" in sugerencia:
                    drag_txt = TEXTOS["Español"]["drag_opciones"][sugerencia.get("idx_drag", st.session_state["idx_drag"])]
                    bc_txt = sugerencia.get("input_bc", sim_d["bc"])
                    bloques.append(f"- **Proyectil y arrastre:** curva **{drag_txt}** con **BC {bc_txt:.3f}**.")
                if "input_temp" in sugerencia:
                    bloques.append(f"- **Temperatura:** **{sugerencia['input_temp']:g} °C**.")
                if "input_altitud" in sugerencia:
                    bloques.append(f"- **Altitud:** **{sugerencia['input_altitud']:g} m s.n.m.**.")
                if "input_viento_vel" in sugerencia or "input_viento_ang" in sugerencia:
                    bloques.append(
                        f"- **Viento:** **{sugerencia.get('input_viento_vel', sim_d['viento_vel']):g} m/s** a **{sugerencia.get('input_viento_ang', sim_d['viento_ang']):g}°**."
                    )
                if "input_cero_dist" in sugerencia:
                    bloques.append(f"- **Distancia de cero:** **{sugerencia['input_cero_dist']:g}**.")
                bloques.append("\nPuedes pulsar **Aplicar parámetros sugeridos por la IA** justo debajo para cargar estos valores automáticamente.")
            elif not any([pide_clics_mrad_moa, pide_viento, pide_cero_mira, pide_atmosfera, pide_proyectil, pide_angulo]):
                bloques.append("\n**2. Resumen de tus parámetros activos:**")
                bloques.append(
                    f"- Objetivo a **{sim_d['distancia']:g} {sim_d['unidad_dist_corta']}**, cero a **{sim_d['cero_dist']:g} {sim_d['unidad_dist_corta']}**, "
                    f"v0 de **{sim_d['velocidad_ref']:g} m/s**, BC **{sim_d['bc']:.3f} ({sim_d['drag_tabla']})**, "
                    f"Elevación **{sim_d['mrad_elev']:.2f} MRAD / {sim_d['moa_elev']:.2f} MOA ({sim_d['dir_elev_real']})** y "
                    f"Deriva **{sim_d['mrad_deriva']:.2f} MRAD / {sim_d['moa_deriva']:.2f} MOA ({sim_d['dir_deriva_real']})**."
                )
    else:
        bloques.append("**1. Scenario & physics analysis (synchronized engine):**")
        bloques.append(
            f"- At **{sim_d['distancia']:g} {sim_d['unidad_dist_corta']}** (zero **{sim_d['cero_dist']:g} {sim_d['unidad_dist_corta']}**, "
            f"wind **{sim_d['viento_vel']:g} m/s** at **{sim_d['viento_ang']:g}°**, shot angle **{sim_d['angulo_tiro']:g}°**): "
            f"flight time **{sim_d['tiempo_vuelo_s']:.3f} s**, final velocity **{sim_d['v_final_mps']:.1f} m/s**, "
            f"final vertical offset **{sim_d['y_final_u']:.2f} {sim_d['unidad_tam_corta']}**, final lateral drift "
            f"**{sim_d['z_final_u']:.2f} {sim_d['unidad_tam_corta']}**, "
            f"Elevation **{sim_d['mrad_elev']:.3f} MRAD / {sim_d['moa_elev']:.3f} MOA ({sim_d['dir_elev_real']})**, "
            f"Windage **{sim_d['mrad_deriva']:.3f} MRAD / {sim_d['moa_deriva']:.3f} MOA ({sim_d['dir_deriva_real']})**, "
            f"Radial offset **{sim_d['mrad_radial']:.3f} MRAD / {sim_d['moa_radial']:.3f} MOA**."
        )
        if sugerencia:
            bloques.append("\n**2. Realistic suggested parameter adjustments:**")
            for k_s, v_s in sugerencia.items():
                bloques.append(f"- `{k_s}` -> **{v_s}**")
            bloques.append("\nClick **Apply AI-suggested parameters** below to apply them right away.")

    return "\n\n".join(bloques), sugerencia


def aplicar_sugerencia_ia():
    sug = st.session_state.get("ai_sugerencia_params")
    if not sug:
        return
    for clave, valor in sug.items():
        st.session_state[clave] = valor
    st.session_state["ai_aviso_aplicado"] = TEXTOS[st.session_state["idioma"]]["ai_applied_msg"]
    st.session_state["bot_estado"] = "locked"


def generar_resumen_robot(d: dict) -> str:
    """Genera un resumen corto en lenguaje natural sincronizado con los resultados activos."""
    clics_e = round(d["clics_elev_sel"])
    clics_d = round(d["clics_deriva_sel"])
    if d["idioma"] == "Español":
        return (
            f"Objetivo fijado a {d['distancia']:g} {d['unidad_dist_corta']}: "
            f"gira {clics_e} clics {d['dir_elev_real']} y {clics_d} {d['dir_deriva_real']} "
            f"({d['y_final_u']:.1f} / {d['z_final_u']:.1f} {d['unidad_tam_corta']})."
        )
    return (
        f"Target locked at {d['distancia']:g} {d['unidad_dist_corta']}: "
        f"dial {clics_e} clicks {d['dir_elev_real']} and {clics_d} {d['dir_deriva_real']} "
        f"({d['y_final_u']:.1f} / {d['z_final_u']:.1f} {d['unidad_tam_corta']})."
    )


def toggle_bot_minimizado():
    st.session_state["bot_minimizado"] = not st.session_state.get("bot_minimizado", False)


def toggle_bot_voz():
    st.session_state["bot_voz_activa"] = not st.session_state.get("bot_voz_activa", True)


def activar_copiloto_desde_bot():
    st.session_state["bot_minimizado"] = False
    st.session_state["bot_focus_chat"] = True
    if not st.session_state.get("ai_respuesta"):
        d_actual = obtener_calculos()
        resp, sug = responder_asistente_avanzado("Resumen del cálculo actual", d_actual)
        st.session_state["ai_respuesta"] = resp
        st.session_state["ai_sugerencia_params"] = sug if sug else None
        st.session_state["bot_estado"] = "locked"


def _calcular_offset_optico(d: dict):
    """Calcula desplazamientos sutiles (-4.5 px a +4.5 px) del lente según deriva/viento y caída vertical."""
    signo_z = -1.0 if d["dir_deriva_real"] == "Izquierda" else 1.0
    mag_z = min(1.0, abs(d["z_final_u"]) / max(abs(d["distancia"]) * 0.4, 25.0))
    dx = round(signo_z * mag_z * 4.2, 2)

    signo_y = -1.0 if d["y_final_u"] >= 0.0 else 1.0
    mag_y = min(1.0, abs(d["y_final_u"]) / max(abs(d["distancia"]) * 0.6, 35.0))
    dy = round(signo_y * mag_y * 3.2, 2)
    return dx, dy


def render_robot_spotter_flotante(d: dict):
    """Renderiza un dron/robot táctico spotter SVG + CSS de grado óptico/sci-fi conectado al Copiloto y resultados."""
    resumen_corto = generar_resumen_robot(d)
    estado = st.session_state.get("bot_estado", "locked")
    if st.session_state.get("ai_respuesta") and estado not in ("thinking", "locked"):
        estado = "locked"

    minimizado = bool(st.session_state.get("bot_minimizado", False))
    voz_activa = bool(st.session_state.get("bot_voz_activa", True))
    es = (d["idioma"] == "Español")
    lens_dx, lens_dy = _calcular_offset_optico(d)

    firma_calc = (
        f"{d['distancia']}|{d['cero_dist']}|{d['velocidad_ref']}|{d['bc']}|"
        f"{d['viento_vel']}|{d['viento_ang']}|{d['angulo_tiro']}|{round(d['y_final_u'], 2)}|{round(d['z_final_u'], 2)}"
    )

    payload = {
        "speechText": resumen_corto,
        "voiceEnabled": voz_activa,
        "state": estado,
        "sig": firma_calc,
        "isEs": es,
        "lensDx": lens_dx,
        "lensDy": lens_dy,
    }
    data_json = json.dumps(payload)

    estado_txt = (
        ("OBJETIVO FIJADO" if estado == "locked" else ("CALCULANDO" if estado == "thinking" else "EN ESPERA"))
        if es
        else ("TARGET LOCKED" if estado == "locked" else ("COMPUTING" if estado == "thinking" else "STANDBY"))
    )

    with st.container(border=True):
        c_hdr, c_min, c_voz, c_chat = st.columns([5.2, 1.35, 1.35, 2.1], gap="small")
        with c_hdr:
            st.markdown(
                f"<div style='display:flex;align-items:center;gap:8px;padding-top:4px;'>"
                f"<svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='#38bdf8' stroke-width='2'>"
                f"<circle cx='12' cy='12' r='7'/><circle cx='12' cy='12' r='2'/><path d='M12 2v3M12 19v3M2 12h3M19 12h3'/></svg>"
                f"<span style='font-size:0.84rem;font-weight:600;letter-spacing:0.03em;'>"
                f"{'SPOTTER TÁCTICO IA' if es else 'TACTICAL SPOTTER AI'}</span>"
                f"<span style='font-size:0.74rem;color:#94a3b8;'>· {estado_txt}</span></div>",
                unsafe_allow_html=True
            )
        with c_min:
            st.button(
                "⤢" if minimizado else "⤡",
                key="btn_bot_min",
                help=("Expandir dron spotter" if minimizado else "Minimizar dron spotter") if es else ("Expand spotter drone" if minimizado else "Minimize spotter drone"),
                use_container_width=True,
                on_click=toggle_bot_minimizado
            )
        with c_voz:
            st.button(
                "🔊" if voz_activa else "🔇",
                key="btn_bot_voz",
                help=("Silenciar voz" if voz_activa else "Activar voz") if es else ("Mute voice" if voz_activa else "Unmute voice"),
                use_container_width=True,
                on_click=toggle_bot_voz
            )
        with c_chat:
            st.button(
                "💬 Copiloto IA",
                key="btn_bot_chat",
                help="Abrir y sincronizar Copiloto Balístico IA" if es else "Open and sync Ballistic AI Copilot",
                use_container_width=True,
                on_click=activar_copiloto_desde_bot
            )

        if not minimizado:
            html_robot = f"""
            <!DOCTYPE html>
            <html>
            <head>
              <meta charset="utf-8" />
              <style>
                * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
                body {{ background: transparent; color: #ffffff; overflow: hidden; }}

                :root {{
                  --accent: #38bdf8;
                  --accent-soft: rgba(56, 189, 248, 0.28);
                  --border-glass: rgba(56, 189, 248, 0.34);
                }}
                .state-thinking {{
                  --accent: #f59e0b;
                  --accent-soft: rgba(245, 158, 11, 0.30);
                  --border-glass: rgba(245, 158, 11, 0.42);
                }}
                .state-locked {{
                  --accent: #34d399;
                  --accent-soft: rgba(52, 211, 153, 0.28);
                  --border-glass: rgba(52, 211, 153, 0.40);
                }}

                .spotter-dock {{
                  position: fixed;
                  right: 12px;
                  bottom: 6px;
                  display: flex;
                  align-items: flex-end;
                  gap: 10px;
                  z-index: 9999;
                }}

                .speech-bubble {{
                  max-width: 325px;
                  background: rgba(11, 16, 26, 0.76);
                  backdrop-filter: blur(10px);
                  -webkit-backdrop-filter: blur(10px);
                  border: 1px solid var(--border-glass);
                  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.08);
                  border-radius: 12px 12px 3px 12px;
                  padding: 9px 12px;
                  font-size: 11.5px;
                  line-height: 1.4;
                  color: #f1f5f9;
                  cursor: pointer;
                  transition: border-color 0.25s ease, transform 0.25s ease, box-shadow 0.25s ease;
                }}
                .speech-bubble:hover {{
                  border-color: var(--accent);
                  transform: translateY(-1.5px);
                  box-shadow: 0 14px 30px rgba(0, 0, 0, 0.72), 0 0 14px var(--accent-soft);
                }}
                .bubble-meta {{
                  display: flex;
                  justify-content: space-between;
                  align-items: center;
                  font-size: 9.5px;
                  letter-spacing: 0.04em;
                  color: var(--accent);
                  margin-bottom: 4px;
                  font-weight: 700;
                }}
                .bubble-action {{
                  display: inline-flex;
                  align-items: center;
                  gap: 4px;
                  font-size: 9.5px;
                  color: #cbd5e1;
                  font-weight: 500;
                }}

                .drone-stage {{
                  position: relative;
                  width: 84px;
                  height: 94px;
                  display: flex;
                  flex-direction: column;
                  align-items: center;
                  justify-content: flex-start;
                  cursor: pointer;
                  flex-shrink: 0;
                }}

                .drone-wrap {{
                  width: 82px;
                  height: 82px;
                  animation: floatOrganic 3.2s ease-in-out infinite;
                  filter: drop-shadow(0 8px 14px rgba(0, 0, 0, 0.78));
                  transition: transform 0.25s ease;
                }}
                .drone-stage:hover .drone-wrap {{
                  transform: scale(1.04);
                }}

                @keyframes floatOrganic {{
                  0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
                  35% {{ transform: translateY(-4px) rotate(-0.8deg); }}
                  70% {{ transform: translateY(-1.5px) rotate(0.7deg); }}
                }}

                .ground-shadow {{
                  width: 42px;
                  height: 6px;
                  margin-top: 2px;
                  border-radius: 50%;
                  background: radial-gradient(ellipse at center, rgba(0, 0, 0, 0.72) 0%, rgba(0, 0, 0, 0) 75%);
                  animation: shadowBreath 3.2s ease-in-out infinite;
                }}
                @keyframes shadowBreath {{
                  0%, 100% {{ transform: scale(1); opacity: 0.75; }}
                  35% {{ transform: scale(0.78); opacity: 0.42; }}
                  70% {{ transform: scale(0.92); opacity: 0.62; }}
                }}

                .ant-beacon {{
                  fill: var(--accent);
                  transition: fill 0.25s ease;
                }}
                .state-idle .ant-beacon {{
                  animation: beaconIdle 2.6s ease-in-out infinite;
                }}
                .state-thinking .ant-beacon {{
                  animation: beaconFast 0.45s ease-in-out infinite alternate;
                }}
                .state-locked .ant-beacon {{
                  animation: beaconLock 1.2s ease-out 2;
                }}
                @keyframes beaconIdle {{
                  0%, 100% {{ opacity: 0.55; }}
                  50% {{ opacity: 1; }}
                }}
                @keyframes beaconFast {{
                  0% {{ opacity: 0.25; }}
                  100% {{ opacity: 1; }}
                }}
                @keyframes beaconLock {{
                  0% {{ opacity: 0.4; }}
                  50% {{ opacity: 1; }}
                  100% {{ opacity: 0.85; }}
                }}

                .visor-glass {{
                  stroke: var(--accent);
                  transition: stroke 0.25s ease;
                }}
                .state-idle .visor-glass {{
                  animation: visorBreath 3.2s ease-in-out infinite;
                }}
                @keyframes visorBreath {{
                  0%, 100% {{ opacity: 0.82; }}
                  50% {{ opacity: 1; }}
                }}

                .optic-aim {{
                  transform: translate(var(--lens-dx, 0px), var(--lens-dy, 0px));
                  transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
                }}

                .eye-lid {{
                  transform-box: fill-box;
                  transform-origin: center;
                }}
                .state-idle .eye-lid {{
                  animation: eyeBlinkOccasional 5.2s infinite;
                }}
                @keyframes eyeBlinkOccasional {{
                  0%, 93%, 100% {{ transform: scaleY(1); }}
                  95.5%, 97% {{ transform: scaleY(0.1); }}
                }}

                .scan-ring {{
                  transform-box: fill-box;
                  transform-origin: center;
                  opacity: 0;
                }}
                .state-thinking .scan-ring {{
                  opacity: 0.9;
                  stroke: #f59e0b;
                  animation: ringSpin 1.1s linear infinite;
                }}
                @keyframes ringSpin {{
                  from {{ transform: rotate(0deg); }}
                  to {{ transform: rotate(360deg); }}
                }}

                .lock-flash {{
                  opacity: 0;
                  stroke: #34d399;
                }}
                .state-locked .lock-flash {{
                  animation: confirmFlash 1.1s ease-out 1;
                }}
                @keyframes confirmFlash {{
                  0% {{ opacity: 0.95; }}
                  100% {{ opacity: 0; }}
                }}

                .rotor-arc {{
                  transform-box: fill-box;
                  transform-origin: center;
                  animation: rotorBlur 0.24s linear infinite;
                }}
                @keyframes rotorBlur {{
                  0%, 100% {{ transform: scaleX(1); opacity: 0.85; }}
                  50% {{ transform: scaleX(0.32); opacity: 0.45; }}
                }}
              </style>
            </head>
            <body>
              <div class="spotter-dock state-{estado}" id="spotterDock" style="--lens-dx:{lens_dx}px; --lens-dy:{lens_dy}px;">
                <div class="speech-bubble" id="speechBubble" title="{'Clic para escuchar en voz alta' if es else 'Click to read aloud'}">
                  <div class="bubble-meta">
                    <span>SPOTTER · {estado_txt}</span>
                    <span class="bubble-action" id="speakBadge">
                      <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                        {"<polygon points='11 5 6 9 2 9 2 15 6 15 11 19 11 5'/><path d='M15.54 8.46a5 5 0 0 1 0 7.07'/>" if voz_activa else "<polygon points='11 5 6 9 2 9 2 15 6 15 11 19 11 5'/><line x1='23' y1='9' x2='17' y2='15'/><line x1='17' y1='9' x2='23' y2='15'/>"}
                      </svg>
                      <span>{("Voz" if es else "Voice") if voz_activa else ("Silencio" if es else "Muted")}</span>
                    </span>
                  </div>
                  <div id="bubbleText">{resumen_corto}</div>
                </div>

                <div class="drone-stage" id="droneBtn" title="{'Clic para hablar el resumen' if es else 'Click to speak summary'}">
                  <div class="drone-wrap">
                    <svg viewBox="0 0 82 82" width="82" height="82" xmlns="http://www.w3.org/2000/svg">
                      <defs>
                        <linearGradient id="hullMetal" x1="0%" y1="0%" x2="100%" y2="100%">
                          <stop offset="0%" stop-color="#273244"/>
                          <stop offset="50%" stop-color="#141b26"/>
                          <stop offset="100%" stop-color="#0b0f17"/>
                        </linearGradient>
                        <linearGradient id="trimMetal" x1="0%" y1="0%" x2="0%" y2="100%">
                          <stop offset="0%" stop-color="#64748b"/>
                          <stop offset="100%" stop-color="#1e293b"/>
                        </linearGradient>
                        <radialGradient id="lensGlass" cx="35%" cy="30%" r="70%">
                          <stop offset="0%" stop-color="#1e3a5f"/>
                          <stop offset="65%" stop-color="#070d17"/>
                          <stop offset="100%" stop-color="#03060b"/>
                        </radialGradient>
                      </defs>

                      <!-- Brazos y rotores tácticos -->
                      <line x1="21" y1="25" x2="9" y2="17" stroke="url(#trimMetal)" stroke-width="2.4" stroke-linecap="round"/>
                      <line x1="61" y1="25" x2="73" y2="17" stroke="url(#trimMetal)" stroke-width="2.4" stroke-linecap="round"/>
                      <circle cx="9" cy="17" r="2.2" fill="#475569"/>
                      <circle cx="73" cy="17" r="2.2" fill="#475569"/>
                      <ellipse class="rotor-arc" cx="9" cy="17" rx="7.5" ry="1.8" fill="none" stroke="#94a3b8" stroke-width="1.3"/>
                      <ellipse class="rotor-arc" cx="73" cy="17" rx="7.5" ry="1.8" fill="none" stroke="#94a3b8" stroke-width="1.3"/>

                      <!-- Antena y baliza LED -->
                      <line x1="41" y1="22" x2="41" y2="9" stroke="url(#trimMetal)" stroke-width="2.2" stroke-linecap="round"/>
                      <rect x="39.2" y="15" width="3.6" height="2.4" rx="0.8" fill="#475569"/>
                      <circle class="ant-beacon" cx="41" cy="7.5" r="3.4"/>

                      <!-- Chasis principal con degradado metálico y junta -->
                      <path d="M20 34 C20 22, 62 22, 62 34 L66 47 C66 53, 60 57, 51 57 L31 57 C22 57, 16 53, 16 47 Z"
                            fill="url(#hullMetal)" stroke="#475569" stroke-width="1.6"/>
                      <path d="M22 45 L60 45" stroke="#334155" stroke-width="1.1" stroke-dasharray="4 3"/>

                      <!-- Indicadores LED laterales -->
                      <circle cx="19.5" cy="40" r="1.5" fill="#34d399"/>
                      <circle cx="62.5" cy="40" r="1.5" fill="#38bdf8"/>

                      <!-- Visor óptico con anillo de enfoque y retícula mil-dot -->
                      <rect class="visor-glass" x="23" y="29" width="36" height="18" rx="8"
                            fill="url(#lensGlass)" stroke-width="1.6"/>
                      <rect class="lock-flash" x="21.5" y="27.5" width="39" height="21" rx="9"
                            fill="none" stroke-width="1.6"/>

                      <g class="optic-aim">
                        <g class="eye-lid">
                          <!-- Retícula mil-dot sutil -->
                          <line x1="27" y1="38" x2="55" y2="38" stroke="rgba(148,163,184,0.28)" stroke-width="0.7"/>
                          <line x1="41" y1="31" x2="41" y2="45" stroke="rgba(148,163,184,0.28)" stroke-width="0.7"/>
                          <circle cx="35" cy="38" r="0.7" fill="rgba(226,232,240,0.45)"/>
                          <circle cx="47" cy="38" r="0.7" fill="rgba(226,232,240,0.45)"/>

                          <!-- Anillo de escaneo y núcleo óptico -->
                          <circle class="scan-ring" cx="41" cy="38" r="6.2" fill="none" stroke-width="1.2" stroke-dasharray="5 3"/>
                          <circle cx="41" cy="38" r="4.3" fill="none" stroke="rgba(56,189,248,0.38)" stroke-width="1"/>
                          <circle class="ant-beacon" cx="41" cy="38" r="2.7"/>
                          <!-- Reflejo especular del lente -->
                          <ellipse cx="38.8" cy="35.6" rx="1.4" ry="0.9" transform="rotate(-25 38.8 35.6)" fill="rgba(255,255,255,0.75)"/>
                        </g>
                      </g>

                      <!-- Patines de aterrizaje -->
                      <path d="M28 57 L24 66 M54 57 L58 66 M21 66 L61 66"
                            stroke="url(#trimMetal)" stroke-width="1.8" stroke-linecap="round"/>
                    </svg>
                  </div>
                  <div class="ground-shadow"></div>
                </div>
              </div>

              <script>
                const P = {data_json};
                let lastSpokenSig = sessionStorage.getItem("spotter_last_sig") || "";

                function speakSummary(force) {{
                  if (!P.voiceEnabled) return;
                  if (!("speechSynthesis" in window)) return;
                  try {{
                    if (force) window.speechSynthesis.cancel();
                    const utter = new SpeechSynthesisUtterance(P.speechText);
                    utter.lang = P.isEs ? "es-ES" : "en-US";
                    utter.rate = 1.03;
                    window.speechSynthesis.speak(utter);
                  }} catch (e) {{}}
                }}

                if (P.voiceEnabled && P.sig !== lastSpokenSig) {{
                  sessionStorage.setItem("spotter_last_sig", P.sig);
                  lastSpokenSig = P.sig;
                  speakSummary(true);
                }}

                document.getElementById("droneBtn").addEventListener("click", () => {{
                  if (P.voiceEnabled) {{
                    speakSummary(true);
                  }}
                }});

                document.getElementById("speechBubble").addEventListener("click", () => {{
                  if (P.voiceEnabled) {{
                    speakSummary(true);
                  }}
                }});
              </script>
            </body>
            </html>
            """
            components.html(html_robot, height=114, scrolling=False)


def generar_texto_flotante_grafica(tipo_grafica: str, d: dict) -> str:
    es = (d["idioma"] == "Español")
    if tipo_grafica == "perfil":
        if es:
            return (
                f"**Lectura de perfil con valores activos:**\n"
                f"- **Cero y mira:** Cero configurado a **{d['cero_dist']:g} {d['unidad_dist_corta']}** (elevación **{d['elevacion_cero_moa']:.2f} MOA**) "
                f"con altura de mira de **{d['altura_mira']:g} {d['unidad_tam_corta']}**.\n"
                f"- **Trayectoria y caída:** A **{d['distancia']:g} {d['unidad_dist_corta']}** (tiempo de vuelo **{d['tiempo_vuelo_s']:.3f} s**, "
                f"velocidad final **{d['v_final_mps']:.1f} m/s** desde **{d['velocidad_ref']:g} m/s**), la desviación vertical final es "
                f"**{d['y_final_u']:.2f} {d['unidad_tam_corta']}**.\n"
                f"- **Elevación independiente:** **{d['mrad_elev']:.3f} MRAD** / **{d['moa_elev']:.3f} MOA** → "
                f"**{d['clics_elev_01_mrad']:.1f} clics** (0.1 MRAD) / **{d['clics_elev_025_moa']:.1f} clics** (1/4 MOA) "
                f"hacia **{d['dir_elev_real']}** (ángulo de tiro **{d['angulo_tiro']:g}°**)."
            )
        return (
            f"**Side profile reading with active values:**\n"
            f"- **Zero & sight:** Zero at **{d['cero_dist']:g} {d['unidad_dist_corta']}** (**{d['elevacion_cero_moa']:.2f} MOA** elevation) "
            f"and sight height **{d['altura_mira']:g} {d['unidad_tam_corta']}**.\n"
            f"- **Trajectory & drop:** At **{d['distancia']:g} {d['unidad_dist_corta']}** (flight time **{d['tiempo_vuelo_s']:.3f} s**, "
            f"final speed **{d['v_final_mps']:.1f} m/s** from **{d['velocidad_ref']:g} m/s**), final vertical offset is "
            f"**{d['y_final_u']:.2f} {d['unidad_tam_corta']}**.\n"
            f"- **Independent elevation:** **{d['mrad_elev']:.3f} MRAD** / **{d['moa_elev']:.3f} MOA** → "
            f"**{d['clics_elev_01_mrad']:.1f} clicks** (0.1 MRAD) / **{d['clics_elev_025_moa']:.1f} clicks** (1/4 MOA) "
            f"toward **{d['dir_elev_real']}**, shot angle **{d['angulo_tiro']:g}°**."
        )
    else:
        if es:
            return (
                f"**Lectura superior (deriva por viento) con valores activos:**\n"
                f"- **Viento y atmósfera:** Viento de **{d['viento_vel']:g} m/s** en ángulo **{d['viento_ang']:g}°**, "
                f"temperatura **{d['temp_c']:g} °C**, altitud **{d['altitud_m']:g} m s.n.m.** y densidad de aire **{d['densidad_aire']:.3f} kg/m³**.\n"
                f"- **Proyectil:** Coeficiente **{d['bc']:.3f}** bajo curva **{d['drag_tabla']}**.\n"
                f"- **Deriva independiente:** A **{d['distancia']:g} {d['unidad_dist_corta']}**, la deriva lateral es "
                f"**{d['z_final_u']:.2f} {d['unidad_tam_corta']}** → **{d['mrad_deriva']:.3f} MRAD** / **{d['moa_deriva']:.3f} MOA** "
                f"(**{d['clics_deriva_01_mrad']:.1f} clics** a 0.1 MRAD / **{d['clics_deriva_025_moa']:.1f} clics** a 1/4 MOA hacia **{d['dir_deriva_real']}**)."
            )
        return (
            f"**Top-down wind drift reading with active values:**\n"
            f"- **Wind & atmosphere:** Wind **{d['viento_vel']:g} m/s** at **{d['viento_ang']:g}°**, "
            f"temperature **{d['temp_c']:g} °C**, altitude **{d['altitud_m']:g} m ASL**, air density **{d['densidad_aire']:.3f} kg/m³**.\n"
            f"- **Projectile:** BC **{d['bc']:.3f}** with **{d['drag_tabla']}** drag function.\n"
            f"- **Independent windage:** At **{d['distancia']:g} {d['unidad_dist_corta']}**, lateral drift is "
            f"**{d['z_final_u']:.2f} {d['unidad_tam_corta']}** → **{d['mrad_deriva']:.3f} MRAD** / **{d['moa_deriva']:.3f} MOA** "
            f"(**{d['clics_deriva_01_mrad']:.1f} clicks** at 0.1 MRAD / **{d['clics_deriva_025_moa']:.1f} clicks** at 1/4 MOA toward **{d['dir_deriva_real']}**)."
        )


def render_texto_flotante_grafica(clave_estado: str, tipo_grafica: str, d: dict):
    t = d["t"]
    activa = st.session_state.get(clave_estado, False)
    etiqueta_btn = t["btn_ocultar_grafica"] if activa else t["btn_explicar_grafica"]
    st.button(
        etiqueta_btn,
        key=f"btn_{clave_estado}",
        use_container_width=True,
        on_click=toggle_flotante,
        args=(clave_estado,)
    )
    if activa:
        texto_md = generar_texto_flotante_grafica(tipo_grafica, d)
        st.markdown(
            f'<div class="floating-chart-note"><div class="floating-chart-badge">{t["flotante_badge"]}</div></div>',
            unsafe_allow_html=True
        )
        st.markdown(texto_md)


def render_buscador_ia_superior(d: dict):
    t = d["t"]
    st.markdown('<div class="ai-topbar">', unsafe_allow_html=True)
    st.caption(f"**{t['ai_badge']}**")
    c_in, c_ask, c_clr = st.columns([6.3, 2.0, 1.2], gap="small")
    with c_in:
        pregunta = st.text_input(
            t["ai_badge"],
            value=st.session_state["ai_query"],
            placeholder=t["ai_placeholder"],
            label_visibility="collapsed",
            key="input_buscador_ia"
        )
    with c_ask:
        enviar = st.button(t["ai_btn"], use_container_width=True, key="btn_enviar_ia")
    with c_clr:
        limpiar = st.button(t["ai_clear"], use_container_width=True, key="btn_limpiar_ia")
    st.markdown('</div>', unsafe_allow_html=True)

    if limpiar:
        st.session_state["ai_query"] = ""
        st.session_state["ai_respuesta"] = ""
        st.session_state["ai_historial"] = []
        st.session_state["ai_sugerencia_params"] = None
        st.session_state["ai_aviso_aplicado"] = ""
        st.session_state["bot_estado"] = "idle"
        st.rerun()

    if enviar and pregunta.strip():
        st.session_state["bot_estado"] = "thinking"
        st.session_state["ai_query"] = pregunta.strip()
        st.session_state["ai_aviso_aplicado"] = ""
        resp, sug = responder_asistente_avanzado(pregunta.strip(), d)
        st.session_state["ai_respuesta"] = resp
        st.session_state["ai_historial"].append({
            "pregunta": pregunta.strip(),
            "respuesta": resp
        })
        st.session_state["ai_sugerencia_params"] = sug if sug else None
        st.session_state["bot_estado"] = "locked"

    if st.session_state.get("bot_focus_chat"):
        st.session_state["bot_focus_chat"] = False
        st.info(
            "Copiloto Balístico IA conectado con el Dron Spotter. Escribe tu consulta arriba o aplica los parámetros sugeridos."
            if d["idioma"] == "Español"
            else "Ballistic AI Copilot connected to Spotter Drone. Enter your query above or apply suggested parameters."
        )

    if st.session_state["ai_respuesta"]:
        st.markdown(
            f'<div class="ai-answer-box"><div class="floating-chart-badge">{t["ai_badge"]}</div></div>',
            unsafe_allow_html=True
        )
        st.markdown(st.session_state["ai_respuesta"])

        if len(st.session_state["ai_historial"]) > 1:
            with st.expander(f"Historial de consultas ({len(st.session_state['ai_historial'])})"):
                for item in reversed(st.session_state["ai_historial"][:-1]):
                    st.markdown(f"**Pregunta:** {item['pregunta']}")
                    st.markdown(item["respuesta"])
                    st.divider()

        if st.session_state.get("ai_sugerencia_params") and st.session_state.get("pagina") == "principal":
            st.button(
                t["ai_apply"],
                key="btn_aplicar_sugerencia_ia",
                on_click=aplicar_sugerencia_ia
            )

    if st.session_state.get("ai_aviso_aplicado"):
        st.success(st.session_state["ai_aviso_aplicado"])


def render_simulacion_instantanea_html(d):
    """Renderiza vista de perfil + vista superior con cámara lenta, narración en tiempo real y marca roja de cruce."""
    t = d["t"]
    es = (d["idioma"] == "Español")

    if d["unidad_tam_corta"] == "in":
        y_narr_vals = d["y_proyectil_vals"]
        z_narr_vals = d["z_aire_vals"]
        u_narr_alt = "in"
    elif d["unidad_tam_corta"] == "mm":
        y_narr_vals = [v / 10.0 for v in d["y_proyectil_vals"]]
        z_narr_vals = [v / 10.0 for v in d["z_aire_vals"]]
        u_narr_alt = "cm"
    else:
        y_narr_vals = d["y_proyectil_vals"]
        z_narr_vals = d["z_aire_vals"]
        u_narr_alt = "cm"

    payload = {
        "xVals": d["x_vals"],
        "yVals": d["y_proyectil_vals"],
        "zVals": d["z_aire_vals"],
        "yNarrVals": y_narr_vals,
        "zNarrVals": z_narr_vals,
        "uNarrAlt": u_narr_alt,
        "isEs": es,
        "distancia": d["distancia"],
        "yFinal": d["y_final_u"],
        "zFinal": d["z_final_u"],
        "alturaMira": d["altura_mira"],
        "minY": d["min_y"],
        "maxY": d["max_y"],
        "minZ": d["min_z"],
        "maxZ": d["max_z"],
        "mradElev": round(d["mrad_elev"], 2),
        "moaElev": round(d["moa_elev"], 2),
        "mradDeriva": round(d["mrad_deriva"], 2),
        "moaDeriva": round(d["moa_deriva"], 2),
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
          height: 255px;
          display: block;
          background: #070709;
          border-radius: 6px;
        }}
        .controls {{
          display: flex;
          align-items: center;
          gap: 10px;
          margin-top: 12px;
          flex-wrap: wrap;
        }}
        .btn {{
          background: #18181f;
          color: #ffffff;
          border: 1px solid #3f3f4e;
          border-radius: 6px;
          padding: 7px 14px;
          font-size: 12px;
          cursor: pointer;
          transition: background 0.15s ease, border-color 0.15s ease;
        }}
        .btn:hover {{ background: #262632; border-color: #6b7280; }}
        .btn-primary {{ background: #1e293b; border-color: #38bdf8; }}
        .btn-primary:hover {{ background: #0f3a52; }}
        .btn-slow {{ background: #17202a; border-color: #facc15; color: #fef08a; }}
        .btn-slow:hover {{ background: #263018; }}
        .narration-box {{
          margin-top: 12px;
          background: #0d1118;
          border: 1px solid #263244;
          border-left: 3px solid #38bdf8;
          border-radius: 7px;
          padding: 10px 14px;
          font-size: 12px;
          color: #e4e4e7;
          line-height: 1.45;
        }}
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
          <div class="legend-item"><span class="swatch" style="background:#ef4444; height:3px;"></span>{"Cruce / Coincidencia" if es else "Cross / Match"}</div>
          <div class="legend-item"><span class="target-dot"></span>{t["objetivo_label"]}</div>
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
          <button class="btn btn-slow" id="btnSlow">🐢 {t["camara_lenta_label"]} (0.5x)</button>
          <button class="btn" id="btnPause">⏸ {t["pausa_label"]}</button>
          <button class="btn" id="btnReset">↺ {t["reiniciar_label"]}</button>
          <span class="progress-text" id="progText">0%</span>
        </div>

        <div class="narration-box" id="narrationText"></div>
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
          <div class="metric-caption">{t["dist_recorrida_desc"]} {d["cero_dist"]:g} {d["unidad_dist_corta"]} ({d["elevacion_cero_moa"]:.2f} MOA) · {t["dir_ajuste_label"]}: {d["dir_elev_real"]} / {d["dir_deriva_real"]}</div>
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
        const narrationText = document.getElementById("narrationText");

        let progress = 0;
        let playing = false;
        let slowMode = false;
        let lastTime = null;
        const normalDurationMs = 1800;
        const slowDurationMs = 3600;

        function findSharedCrossings() {{
          const crossings = [];
          const n = Math.min(D.yVals.length, D.zVals.length);
          const spanY = Math.max(D.maxY - D.minY, 1.0);
          const spanZ = Math.max(D.maxZ - D.minZ, 1.0);
          const tolNorm = 0.035;

          for (let i = 0; i < n; i++) {{
            const diffNorm = Math.abs(D.yVals[i] - D.zVals[i]) / Math.max(spanY, spanZ);
            if (diffNorm <= tolNorm) {{
              crossings.push({{ idx: i, x: D.xVals[i], y: D.yVals[i], z: D.zVals[i] }});
            }} else if (i > 0) {{
              const prevDiff = D.yVals[i - 1] - D.zVals[i - 1];
              const currDiff = D.yVals[i] - D.zVals[i];
              if ((prevDiff <= 0 && currDiff >= 0) || (prevDiff >= 0 && currDiff <= 0)) {{
                const denom = (currDiff - prevDiff);
                const tFrac = Math.abs(denom) > 1e-9 ? Math.min(1, Math.max(0, -prevDiff / denom)) : 0.5;
                const xC = D.xVals[i - 1] + (D.xVals[i] - D.xVals[i - 1]) * tFrac;
                const yC = D.yVals[i - 1] + (D.yVals[i] - D.yVals[i - 1]) * tFrac;
                const zC = D.zVals[i - 1] + (D.zVals[i] - D.zVals[i - 1]) * tFrac;
                crossings.push({{ idx: i, x: xC, y: yC, z: zC }});
              }}
            }}
          }}

          const lastIdx = n - 1;
          crossings.push({{ idx: lastIdx, x: D.xVals[lastIdx], y: D.yVals[lastIdx], z: D.zVals[lastIdx] }});

          const filtered = [];
          const minGapX = Math.max(D.distancia * 0.04, 0.5);
          for (const c of crossings) {{
            const last = filtered[filtered.length - 1];
            if (!last || Math.abs(c.x - last.x) >= minGapX) {{
              filtered.push(c);
            }}
          }}
          return filtered;
        }}

        const sharedCrossings = findSharedCrossings();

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

        function drawSingleView(ctx, w, h, seriesVals, minVal, maxVal, yAxisLabel, originVal, targetVal, targetBadge, crossSeriesVals) {{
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

          for (const c of sharedCrossings) {{
            const cx = mapX(c.x);
            const valAtCross = crossSeriesVals[c.idx] !== undefined ? crossSeriesVals[c.idx] : targetVal;
            const cy = mapV(valAtCross);
            ctx.save();
            ctx.strokeStyle = "#ef4444";
            ctx.lineWidth = 2.2;
            ctx.beginPath();
            ctx.moveTo(cx, padT);
            ctx.lineTo(cx, padT + plotH);
            ctx.stroke();

            ctx.fillStyle = "#ef4444";
            ctx.beginPath();
            ctx.arc(cx, cy, 4, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
          }}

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

        function updateNarration() {{
          const maxIdx = D.xVals.length - 1;
          const exactIdx = progress * maxIdx;
          const idx = Math.min(maxIdx, Math.floor(exactIdx));
          const frac = idx >= maxIdx ? 0 : (exactIdx - idx);

          const currX = idx >= maxIdx ? D.xVals[maxIdx] : D.xVals[idx] + (D.xVals[idx + 1] - D.xVals[idx]) * frac;
          const currYNarr = idx >= maxIdx ? D.yNarrVals[maxIdx] : D.yNarrVals[idx] + (D.yNarrVals[idx + 1] - D.yNarrVals[idx]) * frac;
          const currZNarr = idx >= maxIdx ? D.zNarrVals[maxIdx] : D.zNarrVals[idx] + (D.zNarrVals[idx + 1] - D.zNarrVals[idx]) * frac;

          const modoVel = slowMode
            ? (D.isEs ? "Cámara lenta (0.5x)" : "Slow motion (0.5x)")
            : (D.isEs ? "Velocidad normal (1.0x)" : "Normal speed (1.0x)");

          const cruceInfo = sharedCrossings.length > 0
            ? (D.isEs
                ? ` · Línea roja en cruce/llegada: ${{sharedCrossings.map(c => c.x.toFixed(1) + " " + D.uDist).join(", ")}}`
                : ` · Red line at cross/arrival: ${{sharedCrossings.map(c => c.x.toFixed(1) + " " + D.uDist).join(", ")}}`)
            : "";

          if (D.isEs) {{
            const posRel = currYNarr >= 0 ? "encima de la línea de mira" : "debajo de la línea de mira";
            narrationText.innerHTML =
              `<strong>Narración en tiempo real [${{modoVel}}]:</strong> El proyectil ha recorrido horizontalmente ` +
              `<strong>${{currX.toFixed(1)}} ${{D.uDist}}</strong> de ${{D.distancia}} ${{D.uDist}} y su altitud/desviación vertical es de ` +
              `<strong>${{currYNarr.toFixed(2)}} ${{D.uNarrAlt}}</strong> (${{posRel}}), con deriva lateral de <strong>${{currZNarr.toFixed(2)}} ${{D.uNarrAlt}}</strong>${{cruceInfo}}.`;
          }} else {{
            const posRel = currYNarr >= 0 ? "above line of sight" : "below line of sight";
            narrationText.innerHTML =
              `<strong>Real-time narration [${{modoVel}}]:</strong> Projectile has traveled horizontally ` +
              `<strong>${{currX.toFixed(1)}} ${{D.uDist}}</strong> of ${{D.distancia}} ${{D.uDist}} and its vertical altitude/offset is ` +
              `<strong>${{currYNarr.toFixed(2)}} ${{D.uNarrAlt}}</strong> (${{posRel}}), with lateral drift of <strong>${{currZNarr.toFixed(2)}} ${{D.uNarrAlt}}</strong>${{cruceInfo}}.`;
          }}
        }}

        function drawAll() {{
          const s = setupCanvas(sideCanvas);
          const tView = setupCanvas(topCanvas);
          const sideBadge = `Elev: ${{D.moaElev}} MOA / ${{D.mradElev}} MRAD`;
          const topBadge = `Deriva: ${{D.moaDeriva}} MOA / ${{D.mradDeriva}} MRAD`;
          drawSingleView(s.ctx, s.w, s.h, D.yVals, D.minY, D.maxY, D.lblY, -D.alturaMira, D.yFinal, sideBadge, D.yVals);
          drawSingleView(tView.ctx, tView.w, tView.h, D.zVals, D.minZ, D.maxZ, D.lblZ, 0, D.zFinal, topBadge, D.zVals);
          progText.textContent = `${{Math.round(progress * 100)}}%`;
          updateNarration();
        }}

        function step(ts) {{
          if (!playing) return;
          if (lastTime === null) lastTime = ts;
          const dt = ts - lastTime;
          lastTime = ts;
          const activeDuration = slowMode ? slowDurationMs : normalDurationMs;
          progress = Math.min(1, progress + dt / activeDuration);
          drawAll();
          if (progress < 1) {{
            requestAnimationFrame(step);
          }} else {{
            playing = false;
            lastTime = null;
          }}
        }}

        document.getElementById("btnPlay").addEventListener("click", () => {{
          slowMode = false;
          if (progress >= 1) progress = 0;
          if (!playing) {{
            playing = true;
            lastTime = null;
            requestAnimationFrame(step);
          }} else {{
            drawAll();
          }}
        }});

        document.getElementById("btnSlow").addEventListener("click", () => {{
          slowMode = true;
          if (progress >= 1) progress = 0;
          if (!playing) {{
            playing = true;
            lastTime = null;
            requestAnimationFrame(step);
          }} else {{
            drawAll();
          }}
        }});

        document.getElementById("btnPause").addEventListener("click", () => {{
          playing = false;
          lastTime = null;
          drawAll();
        }});

        document.getElementById("btnReset").addEventListener("click", () => {{
          playing = false;
          slowMode = false;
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
            f"{d['y_final_u']:.1f} {d['unidad_tam_corta']} ({d['mrad_elev']:.2f} MRAD / {d['moa_elev']:.2f} MOA · {d['dir_elev_real']})"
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
            f"{d['z_final_u']:.1f} {d['unidad_tam_corta']} ({d['mrad_deriva']:.2f} MRAD / {d['moa_deriva']:.2f} MOA · {d['dir_deriva_real']})"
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
        st.markdown("### 2. Unidades angulares y clics por eje")
        st.markdown(
            "- **MRAD (milirradianes):** $1\\text{ mrad} \\approx 0.1\\text{ m}$ a $1000\\text{ m}$ ($\\approx 1\\text{ cm}$ a $100\\text{ m}$). Paso estándar: **1 clic = 0.1 MRAD**.\n"
            "- **MOA (minutos de arco):** $1\\text{ MOA} = \\frac{1}{60}^{\\circ}$ ($\\approx 2.9089\\text{ cm}$ a $100\\text{ m}$, o $\\approx 1.047\\text{ in}$ a $100\\text{ yd}$). Paso estándar: **1 clic = 1/4 MOA = 0.25 MOA**.\n"
            "- **Ejes independientes:** Elevación y Deriva se calculan por separado con su propio sentido para llevar el impacto al centro del blanco; la hipotenusa se informa aparte como **Desviación radial total** sin convertirla a clics."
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
        st.markdown("### 2. Angular Units & Turret Clicks per Axis")
        st.markdown(
            "- **MRAD (milliradians):** $1\\text{ mrad} \\approx 0.1\\text{ m}$ at $1000\\text{ m}$ ($\\approx 1\\text{ cm}$ at $100\\text{ m}$). Standard step: **1 click = 0.1 MRAD**.\n"
            "- **MOA (minutes of angle):** $1\\text{ MOA} = \\frac{1}{60}^{\\circ}$ ($\\approx 2.9089\\text{ cm}$ at $100\\text{ m}$, or $\\approx 1.047\\text{ in}$ at $100\\text{ yd}$). Standard step: **1 click = 1/4 MOA = 0.25 MOA**.\n"
            "- **Independent Axes:** Elevation and Windage are computed separately with their true direction toward target center; the hypotenuse is shown separately as **Desviación radial total** without click conversion."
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
                # 3. Atmósfera y viento
                st.caption(f"**{t['sec_atmosfera']}**")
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
            render_buscador_ia_superior(d)

            col_titulo, col_botones = st.columns([3.2, 1.8])
            with col_titulo:
                st.title(t["titulo"])
                st.caption(
                    f"{t['subtitulo']} · {t['dir_ajuste_label']}: **{d['dir_ajuste']}** "
                    f"(Real: **{d['dir_elev_real']} / {d['dir_deriva_real']}**) · "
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
                    render_texto_flotante_grafica("flotante_perfil", "perfil", d)
            with g_col2:
                with st.container(border=True):
                    st.caption(f"**{t['vista_superior']}**")
                    st.plotly_chart(
                        construir_grafica_superior(d),
                        use_container_width=True,
                        config={"displayModeBar": False},
                        key="grafica_principal_superior"
                    )
                    render_texto_flotante_grafica("flotante_superior", "superior", d)

            e_col1, e_col2 = st.columns(2, gap="medium")
            with e_col1:
                with st.container(border=True):
                    st.subheader(t["elev_titulo"])
                    st.markdown(f"**Dirección real al centro:** `{d['dir_elev_real']}` · *Entrada vertical: `{d['vert_sel']}`*")
                    c_m1, c_m2 = st.columns(2)
                    with c_m1:
                        st.metric(
                            label=f"MRAD · {d['dir_elev_real']}",
                            value=f"{d['mrad_elev']:.3f} MRAD"
                        )
                        st.caption(
                            f"{t['clics_01_mrad']} **{round(d['clics_elev_01_mrad'])}** {t['clics_unidad']} "
                            f"({t['clics_exacto']} {d['clics_elev_01_mrad']:.2f}) · {t['equiv_mrad']} {d['valor_1_mrad_cm']:.2f} cm"
                        )
                    with c_m2:
                        st.metric(
                            label=f"MOA · {d['dir_elev_real']}",
                            value=f"{d['moa_elev']:.3f} MOA"
                        )
                        st.caption(
                            f"{t['clics_025_moa']} **{round(d['clics_elev_025_moa'])}** {t['clics_unidad']} "
                            f"({t['clics_exacto']} {d['clics_elev_025_moa']:.2f}) · {t['equiv_moa']} {d['valor_1_moa_cm']:.2f} cm"
                        )
                    st.caption(
                        f"Torreta seleccionada ({d['torreta_label']}): **{round(d['clics_elev_sel'])}** {t['clics_unidad']} "
                        f"({t['clics_exacto']} {d['clics_elev_sel']:.2f}) · Desviación Y: **{d['y_final_u']:.2f} {d['unidad_tam_corta']}**"
                    )

            with e_col2:
                with st.container(border=True):
                    st.subheader(t["deriva_titulo"])
                    st.markdown(f"**Dirección real al centro:** `{d['dir_deriva_real']}` · *Entrada horizontal: `{d['horiz_sel']}`*")
                    c_d1, c_d2 = st.columns(2)
                    with c_d1:
                        st.metric(
                            label=f"MRAD · {d['dir_deriva_real']}",
                            value=f"{d['mrad_deriva']:.3f} MRAD"
                        )
                        st.caption(
                            f"{t['clics_01_mrad']} **{round(d['clics_deriva_01_mrad'])}** {t['clics_unidad']} "
                            f"({t['clics_exacto']} {d['clics_deriva_01_mrad']:.2f}) · {t['equiv_mrad']} {d['valor_1_mrad_cm']:.2f} cm"
                        )
                    with c_d2:
                        st.metric(
                            label=f"MOA · {d['dir_deriva_real']}",
                            value=f"{d['moa_deriva']:.3f} MOA"
                        )
                        st.caption(
                            f"{t['clics_025_moa']} **{round(d['clics_deriva_025_moa'])}** {t['clics_unidad']} "
                            f"({t['clics_exacto']} {d['clics_deriva_025_moa']:.2f}) · {t['equiv_moa']} {d['valor_1_moa_cm']:.2f} cm"
                        )
                    st.caption(
                        f"Torreta seleccionada ({d['torreta_label']}): **{round(d['clics_deriva_sel'])}** {t['clics_unidad']} "
                        f"({t['clics_exacto']} {d['clics_deriva_sel']:.2f}) · Desviación Z: **{d['z_final_u']:.2f} {d['unidad_tam_corta']}**"
                    )

            with st.container(border=True):
                st.markdown(f"**{t['desv_radial_label']}**")
                st.caption(t["desv_radial_nota"])
                rad_c1, rad_c2, rad_c3 = st.columns(3)
                with rad_c1:
                    st.metric(label="Magnitud radial", value=f"{d['desv_radial_u']:.2f} {d['unidad_tam_corta']}")
                with rad_c2:
                    st.metric(label="MRAD (radial)", value=f"{d['mrad_radial']:.3f} MRAD")
                with rad_c3:
                    st.metric(label="MOA (radial)", value=f"{d['moa_radial']:.3f} MOA")

            render_robot_spotter_flotante(d)

elif st.session_state["pagina"] == "simulacion":
    d = obtener_calculos()
    t = d["t"]
    with pagina_slot.container():
        render_buscador_ia_superior(d)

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
            height=665,
            scrolling=False
        )

        f_col1, f_col2 = st.columns(2, gap="medium")
        with f_col1:
            render_texto_flotante_grafica("flotante_sim_perfil", "perfil", d)
        with f_col2:
            render_texto_flotante_grafica("flotante_sim_superior", "superior", d)

        render_robot_spotter_flotante(d)

else:
    d = obtener_calculos()
    t = TEXTOS[st.session_state["idioma"]]
    with pagina_slot.container():
        render_buscador_ia_superior(d)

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
        render_robot_spotter_flotante(d)
