import streamlit as st
import streamlit.components.v1 as components
import math
import json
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
        "unidad_dist": "Unidad de distancia",
        "unidad_dist_help": "Elige si la distancia al objetivo se mide en metros (m) o yardas (yd).",
        "unidades_dist_opciones": ["Metros (m)", "Yardas (yd)"],
        "distancia": "Distancia al objetivo",
        "distancia_help": "Distancia en línea recta desde el punto de disparo hasta el objetivo.",
        "unidad_tam": "Unidad de desviación",
        "unidad_tam_help": "Unidad de medida usada para la desviación del impacto, tamaño o altura de mira.",
        "unidades_tam_opciones": ["Centímetros (cm)", "Milímetros (mm)", "Pulgadas (in)"],
        "tamano": "Desviación o tamaño",
        "tamano_help": "Separación entre el punto de impacto y el punto de mira, o tamaño total del objetivo/grupo.",
        "altura_mira": "Altura de la mira",
        "altura_mira_help": "Distancia vertical entre el eje del cañón y el centro de la mira (en la unidad de desviación elegida).",
        "desv_aire": "Desviación por aire",
        "desv_aire_help": "Desviación lateral estimada causada por el viento en el objetivo (en la unidad de desviación elegida).",
        "factor_gravedad": "Factor de caída / gravedad",
        "factor_gravedad_help": "Multiplicador de curvatura vertical (1.0 = referencia estándar) para explorar el arco en la vista de perfil.",
        "velocidad_ref": "Velocidad de referencia (m/s)",
        "velocidad_ref_help": "Velocidad inicial aproximada usada para estimar el tiempo de recorrido de la distancia.",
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
        "eje_y": "Desviación",
        "eje_z": "Desv. lateral",
        "vista_perfil": "Vista de perfil (elevación / caída)",
        "vista_superior": "Vista superior (desviación lateral por aire)",
        "linea_mira": "Línea de mira",
        "trayectoria_proyectil": "Trayectoria proyectada",
        "trayectoria_relativa": "Desviación relativa",
        "trayectoria_corregida": "Ajuste estimado por clic",
        "desviacion_lateral_serie": "Deriva lateral por aire",
        "proyectil_movil": "Proyectil en vuelo",
        "objetivo_label": "Objetivo",
        "punto_origen": "Origen",
        "punto_impacto": "Impacto",
        "ir_simulacion": "Ir a simulación",
        "ir_simulacion_help": "Abre la vista dedicada a la animación sin mostrar los parámetros.",
        "volver_principal": "Volver a parámetros",
        "sim_titulo": "Simulación de Trayectoria",
        "sim_subtitulo": "Vista dual sincronizada (perfil y superior) en Canvas a 60 FPS.",
        "play_label": "Reproducir",
        "pausa_label": "Pausar",
        "reiniciar_label": "Reiniciar",
        "tiempo_vuelo_label": "Tiempo estimado de vuelo",
        "tiempo_vuelo_desc": "Basado en distancia y velocidad de referencia",
        "dist_recorrida_label": "Distancia total",
        "dist_recorrida_desc": "Equivalente en metros:",
        "desv_final_label": "Desviación final (Y / Aire)",
        "desv_final_desc": "Caída/mira + aire:"
    },
    "English": {
        "idioma_label": "Idioma / Language",
        "idioma_help": "Select the language for the interface and parameter descriptions.",
        "titulo": "MOA & MRAD Precision Calculator",
        "subtitulo": "Exact trigonometric calculation and trajectory simulation.",
        "panel_entrada": "Parameters",
        "unidad_dist": "Distance unit",
        "unidad_dist_help": "Choose whether target distance is measured in meters (m) or yards (yd).",
        "unidades_dist_opciones": ["Meters (m)", "Yards (yd)"],
        "distancia": "Target distance",
        "distancia_help": "Straight-line distance from the firing position to the target.",
        "unidad_tam": "Offset unit",
        "unidad_tam_help": "Unit of measurement used for impact offset, size, or sight height.",
        "unidades_tam_opciones": ["Centimeters (cm)", "Millimeters (mm)", "Inches (in)"],
        "tamano": "Impact offset or size",
        "tamano_help": "Distance between the point of impact and point of aim, or the target/group size.",
        "altura_mira": "Sight height",
        "altura_mira_help": "Vertical distance between the bore centerline and the optic centerline (in the selected offset unit).",
        "desv_aire": "Wind / air deflection",
        "desv_aire_help": "Estimated lateral deflection caused by wind at the target (in the selected offset unit).",
        "factor_gravedad": "Drop / gravity factor",
        "factor_gravedad_help": "Vertical arc multiplier (1.0 = baseline reference) to inspect profile curvature.",
        "velocidad_ref": "Reference velocity (m/s)",
        "velocidad_ref_help": "Approximate muzzle/reference speed used to estimate travel time over the distance.",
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
        "eje_y": "Offset",
        "eje_z": "Lateral drift",
        "vista_perfil": "Side profile (elevation / drop)",
        "vista_superior": "Top-down view (lateral wind deflection)",
        "linea_mira": "Line of sight",
        "trayectoria_proyectil": "Projected trajectory",
        "trayectoria_relativa": "Relative offset",
        "trayectoria_corregida": "Estimated click adjustment",
        "desviacion_lateral_serie": "Lateral wind drift",
        "proyectil_movil": "Projectile in flight",
        "objetivo_label": "Target",
        "punto_origen": "Origin",
        "punto_impacto": "Impact",
        "ir_simulacion": "Go to simulation",
        "ir_simulacion_help": "Opens the dedicated animation view without showing parameters.",
        "volver_principal": "Back to parameters",
        "sim_titulo": "Trajectory Simulation",
        "sim_subtitulo": "Synchronized dual view (side & top-down) in Canvas at 60 FPS.",
        "play_label": "Play",
        "pausa_label": "Pause",
        "reiniciar_label": "Reset",
        "tiempo_vuelo_label": "Estimated flight time",
        "tiempo_vuelo_desc": "Based on distance and reference velocity",
        "dist_recorrida_label": "Total distance",
        "dist_recorrida_desc": "Equivalent in meters:",
        "desv_final_label": "Final offset (Y / Wind)",
        "desv_final_desc": "Drop/sight + wind:"
    }
}

# --- ESTADO PERSISTENTE DE PÁGINA Y PARÁMETROS ---
defaults = {
    "pagina": "principal",
    "idioma": "Español",
    "idx_dist": 0,
    "input_distancia": 100.0,
    "idx_tam": 0,
    "input_tamano": 10.0,
    "input_altura_mira": 0.0,
    "input_desv_aire": 4.0,
    "input_factor_gravedad": 1.0,
    "input_velocidad_ref": 800.0,
    "idx_torreta": 0,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def ir_a_simulacion():
    st.session_state["pagina"] = "simulacion"


def volver_a_principal():
    st.session_state["pagina"] = "principal"


def obtener_calculos():
    idioma = st.session_state["idioma"]
    t = TEXTOS[idioma]
    idx_dist = st.session_state["idx_dist"]
    distancia = float(st.session_state["input_distancia"])
    idx_tam = st.session_state["idx_tam"]
    tamano = float(st.session_state["input_tamano"])
    altura_mira = float(st.session_state["input_altura_mira"])
    desv_aire = float(st.session_state["input_desv_aire"])
    factor_gravedad = float(st.session_state["input_factor_gravedad"])
    velocidad_ref = float(st.session_state["input_velocidad_ref"])
    idx_torreta = st.session_state["idx_torreta"]

    dist_m = distancia if idx_dist == 0 else distancia * 0.9144
    unidad_dist_corta = "m" if idx_dist == 0 else "yd"

    if idx_tam == 0:
        tam_m = tamano / 100.0
        altura_mira_m = altura_mira / 100.0
        factor_m_a_unidad_tam = 100.0
        unidad_tam_corta = "cm"
    elif idx_tam == 1:
        tam_m = tamano / 1000.0
        altura_mira_m = altura_mira / 1000.0
        factor_m_a_unidad_tam = 1000.0
        unidad_tam_corta = "mm"
    else:
        tam_m = tamano * 0.0254
        altura_mira_m = altura_mira * 0.0254
        factor_m_a_unidad_tam = 1.0 / 0.0254
        unidad_tam_corta = "in"

    desplazamiento_total_m = tam_m + altura_mira_m
    angulo_rad = math.atan(desplazamiento_total_m / dist_m)
    mrad_exacto = angulo_rad * 1000.0
    moa_exacto = math.degrees(angulo_rad) * 60.0

    valor_1_mrad_cm = (dist_m * math.tan(0.001)) * 100.0
    valor_1_moa_cm = (dist_m * math.tan(math.radians(1.0 / 60.0))) * 100.0

    if idx_torreta == 0:
        clics = mrad_exacto / 0.1
        angulo_clic_rad = round(clics) * 0.1 * 0.001
    elif idx_torreta == 1:
        clics = mrad_exacto / 0.05
        angulo_clic_rad = round(clics) * 0.05 * 0.001
    elif idx_torreta == 2:
        clics = moa_exacto / 0.25
        angulo_clic_rad = math.radians(round(clics) * 0.25 / 60.0)
    elif idx_torreta == 3:
        clics = moa_exacto / 0.125
        angulo_clic_rad = math.radians(round(clics) * 0.125 / 60.0)
    else:
        clics = moa_exacto / 0.50
        angulo_clic_rad = math.radians(round(clics) * 0.50 / 60.0)

    tiempo_vuelo_s = dist_m / velocidad_ref
    desv_total_unidad = tamano + altura_mira

    num_puntos = 120
    x_vals = [distancia * (i / (num_puntos - 1)) for i in range(num_puntos)]
    y_rel_vals = []
    y_proyectil_vals = []
    y_ajuste_vals = []
    z_aire_vals = []
    elevacion_pico = max(abs(tamano) * 0.35, 1.5) * factor_gravedad

    for i in range(num_puntos):
        frac = i / (num_puntos - 1)
        dist_m_actual = dist_m * frac
        desv_actual = tamano * (frac ** 1.35)
        y_rel_vals.append(desv_actual)
        trayectoria_actual = (
            -altura_mira * (1.0 - frac)
            + 4.0 * elevacion_pico * frac * (1.0 - frac)
            + tamano * (frac ** 1.2)
        )
        y_proyectil_vals.append(trayectoria_actual)
        ajuste_unidad_tam = (dist_m_actual * math.tan(angulo_clic_rad)) * factor_m_a_unidad_tam
        y_ajuste_vals.append(desv_actual - ajuste_unidad_tam)
        z_aire_vals.append(desv_aire * (frac ** 1.45))

    max_y = max([tamano] + y_proyectil_vals + y_ajuste_vals + [1.0])
    min_y = min([-altura_mira] + y_proyectil_vals + y_ajuste_vals + [-1.0])
    max_z = max([desv_aire, 0.0] + z_aire_vals + [1.0])
    min_z = min([desv_aire, 0.0] + z_aire_vals + [-1.0])

    return {
        "t": t,
        "distancia": distancia,
        "dist_m": dist_m,
        "unidad_dist_corta": unidad_dist_corta,
        "tamano": tamano,
        "altura_mira": altura_mira,
        "desv_aire": desv_aire,
        "factor_gravedad": factor_gravedad,
        "velocidad_ref": velocidad_ref,
        "unidad_tam_corta": unidad_tam_corta,
        "mrad_exacto": mrad_exacto,
        "moa_exacto": moa_exacto,
        "valor_1_mrad_cm": valor_1_mrad_cm,
        "valor_1_moa_cm": valor_1_moa_cm,
        "clics": clics,
        "tiempo_vuelo_s": tiempo_vuelo_s,
        "desv_total_unidad": desv_total_unidad,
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
        "tamano": d["tamano"],
        "alturaMira": d["altura_mira"],
        "desvAire": d["desv_aire"],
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
        "lblPerfil": t["vista_perfil"],
        "lblSuperior": t["vista_superior"],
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
          <div class="metric-caption">{t["tiempo_vuelo_desc"]} ({d["velocidad_ref"]:g} m/s)</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">{t["dist_recorrida_label"]}</div>
          <div class="metric-value">{d["distancia"]:g} {d["unidad_dist_corta"]}</div>
          <div class="metric-caption">{t["dist_recorrida_desc"]} {d["dist_m"]:.2f} m</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">{t["desv_final_label"]}</div>
          <div class="metric-value">{d["desv_total_unidad"]:g} / {d["desv_aire"]:g} {d["unidad_tam_corta"]}</div>
          <div class="metric-caption">{t["desv_final_desc"]} {d["tamano"]:g}+{d["altura_mira"]:g} / {d["desv_aire"]:g} {d["unidad_tam_corta"]}</div>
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

          // Cuadrícula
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

          // Títulos de ejes
          ctx.fillStyle = "#e4e4e7";
          ctx.textAlign = "center";
          ctx.fillText(`${{D.lblX}} (${{D.uDist}})`, padL + plotW / 2, h - 12);
          ctx.save();
          ctx.translate(13, padT + plotH / 2);
          ctx.rotate(-Math.PI / 2);
          ctx.fillText(`${{yAxisLabel}} (${{D.uTam}})`, 0, 0);
          ctx.restore();

          // Línea vertical del objetivo
          const tx = mapX(D.distancia);
          ctx.save();
          ctx.setLineDash([4, 4]);
          ctx.strokeStyle = "rgba(248, 113, 113, 0.28)";
          ctx.beginPath(); ctx.moveTo(tx, padT); ctx.lineTo(tx, padT + plotH); ctx.stroke();
          ctx.restore();

          // Línea central de referencia (0)
          const v0 = mapV(0);
          ctx.save();
          ctx.setLineDash([5, 4]);
          ctx.strokeStyle = "#4a4a55";
          ctx.lineWidth = 1.3;
          ctx.beginPath(); ctx.moveTo(mapX(0), v0); ctx.lineTo(tx, v0); ctx.stroke();
          ctx.restore();

          // Guía tenue de trayectoria
          ctx.strokeStyle = "rgba(56, 189, 248, 0.25)";
          ctx.lineWidth = 2;
          ctx.beginPath();
          for (let i = 0; i < D.xVals.length; i++) {{
            const px = mapX(D.xVals[i]), pv = mapV(seriesVals[i]);
            if (i === 0) ctx.moveTo(px, pv); else ctx.lineTo(px, pv);
          }}
          ctx.stroke();

          // Posición interpolada del proyectil
          const maxIdx = D.xVals.length - 1;
          const exactIdx = progress * maxIdx;
          const idx = Math.floor(exactIdx);
          const frac = exactIdx - idx;
          const currX = idx >= maxIdx ? D.xVals[maxIdx] : D.xVals[idx] + (D.xVals[idx + 1] - D.xVals[idx]) * frac;
          const currV = idx >= maxIdx ? seriesVals[maxIdx] : seriesVals[idx] + (seriesVals[idx + 1] - seriesVals[idx]) * frac;

          // Rastro animado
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

          // Marcador origen
          ctx.strokeStyle = "#71717a";
          ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(mapX(0), mapV(originVal), 4, 0, Math.PI * 2); ctx.stroke();

          // Símbolo de objetivo en el punto final
          drawTargetSymbol(ctx, tx, mapV(targetVal), targetBadge);

          // Proyectil en vuelo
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
          drawSingleView(s.ctx, s.w, s.h, D.yVals, D.minY, D.maxY, D.lblY, -D.alturaMira, D.tamano, badge);
          drawSingleView(tView.ctx, tView.w, tView.h, D.zVals, D.minZ, D.maxZ, D.lblZ, 0, D.desvAire, D.lblObj);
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
    """Gráfica interactiva estática de perfil (elevación / caída) con marcador de objetivo."""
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
        line=dict(color="#ffffff", width=2.2, shape="spline"),
        fill="tonexty",
        fillcolor="rgba(255, 255, 255, 0.03)"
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
        y=[d["tamano"]],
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
        y=[-d["altura_mira"], d["tamano"]],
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
            f"{d['tamano']:g} {d['unidad_tam_corta']} ({d['mrad_exacto']:.2f} MRAD / {d['moa_exacto']:.2f} MOA)"
        ],
        textposition=["top right", "top left"],
        textfont=dict(size=10, color="#ffffff"),
        showlegend=False
    ))

    rango_y = max(d["max_y"] - d["min_y"], 2.0)
    margen_inf = d["min_y"] - rango_y * 0.2
    margen_sup = d["max_y"] + rango_y * 0.25

    fig.update_layout(
        paper_bgcolor="#0b0b0e",
        plot_bgcolor="#070709",
        font=dict(color="#aaaaaa", family="sans-serif", size=11),
        xaxis_title=dict(text=f"{t['eje_x']} ({d['unidad_dist_corta']})", font=dict(size=11, color="#ffffff")),
        yaxis_title=dict(text=f"{t['eje_y']} ({d['unidad_tam_corta']})", font=dict(size=11, color="#ffffff")),
        yaxis=dict(range=[margen_inf, margen_sup], gridcolor="#1a1a22", zerolinecolor="#32323e", showspikes=False),
        xaxis=dict(range=[-d["distancia"] * 0.02, d["distancia"] * 1.06], gridcolor="#1a1a22", showspikes=False),
        height=275,
        margin=dict(l=12, r=12, t=12, b=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10, color="#cccccc")),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#121212", font=dict(color="#ffffff", size=12))
    )
    return fig


def construir_grafica_superior(d):
    """Gráfica interactiva estática de vista superior (desviación lateral por aire) con marcador de objetivo."""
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
        y=[d["desv_aire"]],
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
        y=[0, d["desv_aire"]],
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
            f"{d['desv_aire']:g} {d['unidad_tam_corta']}"
        ],
        textposition=["top right", "top left"],
        textfont=dict(size=10, color="#ffffff"),
        showlegend=False
    ))

    rango_z = max(d["max_z"] - d["min_z"], 2.0)
    margen_inf_z = d["min_z"] - rango_z * 0.22
    margen_sup_z = d["max_z"] + rango_z * 0.28

    fig.update_layout(
        paper_bgcolor="#0b0b0e",
        plot_bgcolor="#070709",
        font=dict(color="#aaaaaa", family="sans-serif", size=11),
        xaxis_title=dict(text=f"{t['eje_x']} ({d['unidad_dist_corta']})", font=dict(size=11, color="#ffffff")),
        yaxis_title=dict(text=f"{t['eje_z']} ({d['unidad_tam_corta']})", font=dict(size=11, color="#ffffff")),
        yaxis=dict(range=[margen_inf_z, margen_sup_z], gridcolor="#1a1a22", zerolinecolor="#32323e", showspikes=False),
        xaxis=dict(range=[-d["distancia"] * 0.02, d["distancia"] * 1.06], gridcolor="#1a1a22", showspikes=False),
        height=275,
        margin=dict(l=12, r=12, t=12, b=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10, color="#cccccc")),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#121212", font=dict(color="#ffffff", size=12))
    )
    return fig


# --- CONTENEDOR ÚNICO AISLADO PARA EVITAR QUE LAS VISTAS SE COMBINEN ---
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

                idx_dist = st.selectbox(
                    t["unidad_dist"],
                    range(len(t["unidades_dist_opciones"])),
                    index=st.session_state["idx_dist"],
                    format_func=lambda x: t["unidades_dist_opciones"][x],
                    help=t["unidad_dist_help"]
                )
                st.session_state["idx_dist"] = idx_dist

                st.number_input(
                    t["distancia"],
                    min_value=1.0,
                    step=10.0,
                    key="input_distancia",
                    help=t["distancia_help"]
                )

                idx_tam = st.selectbox(
                    t["unidad_tam"],
                    range(len(t["unidades_tam_opciones"])),
                    index=st.session_state["idx_tam"],
                    format_func=lambda x: t["unidades_tam_opciones"][x],
                    help=t["unidad_tam_help"]
                )
                st.session_state["idx_tam"] = idx_tam

                st.number_input(
                    t["tamano"],
                    min_value=0.0,
                    step=0.5,
                    key="input_tamano",
                    help=t["tamano_help"]
                )

                st.number_input(
                    t["altura_mira"],
                    min_value=0.0,
                    step=0.5,
                    key="input_altura_mira",
                    help=t["altura_mira_help"]
                )

                st.number_input(
                    t["desv_aire"],
                    step=0.5,
                    key="input_desv_aire",
                    help=t["desv_aire_help"]
                )

                st.number_input(
                    t["factor_gravedad"],
                    min_value=0.1,
                    step=0.1,
                    key="input_factor_gravedad",
                    help=t["factor_gravedad_help"]
                )

                st.number_input(
                    t["velocidad_ref"],
                    min_value=1.0,
                    step=25.0,
                    key="input_velocidad_ref",
                    help=t["velocidad_ref_help"]
                )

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
            col_titulo, col_ir_sim = st.columns([4, 1])
            with col_titulo:
                st.title(t["titulo"])
                st.caption(t["subtitulo"])
            with col_ir_sim:
                st.write("")
                st.button(
                    t["ir_simulacion"],
                    help=t["ir_simulacion_help"],
                    use_container_width=True,
                    on_click=ir_a_simulacion
                )

            # Topología clara: dos gráficas interactivas estáticas lado a lado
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
                    st.caption(f"{t['equiv_mrad']} {d['valor_1_mrad_cm']:.2f} cm")
            with r_col2:
                with st.container(border=True):
                    st.metric(label=t["moa_label"], value=f"{d['moa_exacto']:.3f} MOA")
                    st.caption(f"{t['equiv_moa']} {d['valor_1_moa_cm']:.2f} cm")
            with r_col3:
                with st.container(border=True):
                    st.metric(label=t["clics_titulo"], value=f"{round(d['clics'])} {t['clics_unidad']}")
                    st.caption(f"{t['clics_exacto']} {d['clics']:.2f}")

else:
    d = obtener_calculos()
    t = d["t"]
    with pagina_slot.container():
        col_enc, col_volver = st.columns([4, 1])
        with col_enc:
            st.title(t["sim_titulo"])
            st.caption(t["sim_subtitulo"])
        with col_volver:
            st.write("")
            st.button(
                t["volver_principal"],
                use_container_width=True,
                on_click=volver_a_principal
            )

        components.html(
            render_simulacion_instantanea_html(d),
            height=620,
            scrolling=False
        )
