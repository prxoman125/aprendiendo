import streamlit as st
import math
import time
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

# --- CSS PARA ESTILOS, MODO OSCURO, TRANSICIÓN SUAVE Y BOTONES ---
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
        /* Evitar salto visual (layout shift) mientras Plotly monta el gráfico */
        div[data-testid="stPlotlyChart"] {
            min-height: 290px;
        }
        /* Pantalla negra suave de transición (0.75s) */
        @keyframes fadeBlackTransition {
            0% { opacity: 0; }
            25% { opacity: 1; }
            75% { opacity: 1; }
            100% { opacity: 0; }
        }
        .black-transition-overlay {
            position: fixed;
            inset: 0;
            background-color: #000000;
            z-index: 99999;
            pointer-events: none;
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
        "linea_mira": "Línea de mira",
        "trayectoria_proyectil": "Trayectoria proyectada",
        "trayectoria_relativa": "Desviación relativa",
        "trayectoria_corregida": "Ajuste estimado por clic",
        "proyectil_movil": "Proyectil en vuelo",
        "punto_origen": "Origen",
        "punto_impacto": "Impacto",
        "ir_simulacion": "Ir a simulación",
        "ir_simulacion_help": "Abre la vista dedicada a la animación sin mostrar los parámetros.",
        "volver_principal": "Volver a parámetros",
        "sim_titulo": "Simulación de Trayectoria",
        "sim_subtitulo": "Usa los botones inferiores para reproducir o pausar la animación en el navegador.",
        "play_label": "Reproducir",
        "pausa_label": "Pausar",
        "tiempo_vuelo_label": "Tiempo estimado de vuelo",
        "tiempo_vuelo_desc": "Basado en distancia y velocidad de referencia",
        "dist_recorrida_label": "Distancia total",
        "dist_recorrida_desc": "Equivalente en metros:",
        "desv_final_label": "Desviación final",
        "desv_final_desc": "Altura de mira incluida:"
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
        "linea_mira": "Line of sight",
        "trayectoria_proyectil": "Projected trajectory",
        "trayectoria_relativa": "Relative offset",
        "trayectoria_corregida": "Estimated click adjustment",
        "proyectil_movil": "Projectile in flight",
        "punto_origen": "Origin",
        "punto_impacto": "Impact",
        "ir_simulacion": "Go to simulation",
        "ir_simulacion_help": "Opens the dedicated animation view without showing parameters.",
        "volver_principal": "Back to parameters",
        "sim_titulo": "Trajectory Simulation",
        "sim_subtitulo": "Use the buttons below to play or pause the animation in your browser.",
        "play_label": "Play",
        "pausa_label": "Pause",
        "tiempo_vuelo_label": "Estimated flight time",
        "tiempo_vuelo_desc": "Based on distance and reference velocity",
        "dist_recorrida_label": "Total distance",
        "dist_recorrida_desc": "Equivalent in meters:",
        "desv_final_label": "Final offset",
        "desv_final_desc": "Including sight height:"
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
    "input_velocidad_ref": 800.0,
    "idx_torreta": 0,
    "mostrar_transicion": False,
    "transicion_id": 0,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def ir_a_simulacion():
    st.session_state["pagina"] = "simulacion"
    st.session_state["mostrar_transicion"] = True
    st.session_state["transicion_id"] += 1


def volver_a_principal():
    st.session_state["pagina"] = "principal"
    st.session_state["mostrar_transicion"] = True
    st.session_state["transicion_id"] += 1


# Overlay con ID único por transición para que CSS reinicie la animación siempre
if st.session_state.get("mostrar_transicion", False):
    tid = st.session_state["transicion_id"]
    st.markdown(
        f"""
        <div id="overlay-{tid}" class="black-transition-overlay"
             style="animation: fadeBlackTransition 0.75s ease-in-out forwards;">
        </div>
        """,
        unsafe_allow_html=True
    )
    st.session_state["mostrar_transicion"] = False
    time.sleep(0.75)

idioma = st.session_state["idioma"]
t = TEXTOS[idioma]

# --- LECTURA DE PARÁMETROS EN VISTA PRINCIPAL ---
if st.session_state["pagina"] == "principal":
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

            distancia = st.number_input(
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

            tamano = st.number_input(
                t["tamano"],
                min_value=0.0,
                step=0.5,
                key="input_tamano",
                help=t["tamano_help"]
            )

            altura_mira = st.number_input(
                t["altura_mira"],
                min_value=0.0,
                step=0.5,
                key="input_altura_mira",
                help=t["altura_mira_help"]
            )

            velocidad_ref = st.number_input(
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
else:
    idx_dist = st.session_state["idx_dist"]
    distancia = float(st.session_state["input_distancia"])
    idx_tam = st.session_state["idx_tam"]
    tamano = float(st.session_state["input_tamano"])
    altura_mira = float(st.session_state["input_altura_mira"])
    velocidad_ref = float(st.session_state["input_velocidad_ref"])
    idx_torreta = st.session_state["idx_torreta"]

# --- LÓGICA DE CÁLCULO ---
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

# --- CÁLCULO DE SERIES ---
num_puntos = 120
x_vals = [distancia * (i / (num_puntos - 1)) for i in range(num_puntos)]
y_rel_vals = []
y_proyectil_vals = []
y_ajuste_vals = []

elevacion_pico = max(abs(tamano) * 0.35, 1.5)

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

max_y = max([tamano] + y_proyectil_vals + y_ajuste_vals + [1.0])
min_y = min([-altura_mira] + y_proyectil_vals + y_ajuste_vals + [-1.0])


def aplicar_estilo_ejes(fig, altura=300):
    rango_y = max(max_y - min_y, 2.0)
    margen_inf = min_y - rango_y * 0.2
    margen_sup = max_y + rango_y * 0.25

    fig.update_layout(
        paper_bgcolor="#000000",
        plot_bgcolor="#000000",
        font=dict(color="#aaaaaa", family="sans-serif", size=11),
        xaxis_title=dict(text=f"{t['eje_x']} ({unidad_dist_corta})", font=dict(size=11, color="#ffffff")),
        yaxis_title=dict(text=f"{t['eje_y']} ({unidad_tam_corta})", font=dict(size=11, color="#ffffff")),
        yaxis=dict(
            range=[margen_inf, margen_sup],
            gridcolor="#141414",
            zerolinecolor="#2e2e2e",
            showspikes=False
        ),
        xaxis=dict(
            range=[-distancia * 0.02, distancia * 1.06],
            gridcolor="#141414",
            showspikes=False
        ),
        height=altura,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=10, color="#cccccc")
        ),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#121212", font=dict(color="#ffffff", size=12))
    )
    return fig


def construir_grafica_principal():
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=[0, distancia],
        y=[0, 0],
        mode="lines",
        name=t["linea_mira"],
        line=dict(color="#555555", width=1.5, dash="dot")
    ))

    fig.add_trace(go.Scatter(
        x=x_vals,
        y=y_proyectil_vals,
        mode="lines",
        name=t["trayectoria_proyectil"],
        line=dict(color="#38bdf8", width=2.4, shape="spline")
    ))

    fig.add_trace(go.Scatter(
        x=x_vals,
        y=y_rel_vals,
        mode="lines",
        name=t["trayectoria_relativa"],
        line=dict(color="#ffffff", width=2.2, shape="spline"),
        fill="tonexty",
        fillcolor="rgba(255, 255, 255, 0.03)"
    ))

    fig.add_trace(go.Scatter(
        x=x_vals,
        y=y_ajuste_vals,
        mode="lines",
        name=t["trayectoria_corregida"],
        line=dict(color="#9ca3af", width=1.6, dash="dash", shape="spline")
    ))

    fig.add_trace(go.Scatter(
        x=[0, distancia],
        y=[-altura_mira, tamano],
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
            f"{tamano:g} {unidad_tam_corta} ({mrad_exacto:.2f} MRAD / {moa_exacto:.2f} MOA)"
        ],
        textposition=["top right", "top left"],
        textfont=dict(size=11, color="#ffffff"),
        showlegend=False
    ))

    return aplicar_estilo_ejes(fig, altura=290)


@st.cache_data(show_spinner=False)
def construir_grafica_simulacion_fluida(
    distancia_val,
    tamano_val,
    altura_mira_val,
    unidad_dist_corta_val,
    unidad_tam_corta_val,
    eje_x_lbl,
    eje_y_lbl,
    linea_mira_lbl,
    trayectoria_lbl,
    proyectil_lbl,
    play_lbl,
    pausa_lbl,
    x_list,
    y_proy_list,
    min_y_val,
    max_y_val
):
    total_frames = 60
    n_pts = len(x_list)

    trace_mira = go.Scatter(
        x=[0, distancia_val],
        y=[0, 0],
        mode="lines",
        name=linea_mira_lbl,
        line=dict(color="#4a4a55", width=1.2, dash="dash")
    )

    trace_guia = go.Scatter(
        x=x_list,
        y=y_proy_list,
        mode="lines",
        name=trayectoria_lbl,
        line=dict(color="rgba(56, 189, 248, 0.22)", width=2.0, shape="spline")
    )

    trace_rastro_halo = go.Scatter(
        x=[x_list[0]],
        y=[y_proy_list[0]],
        mode="lines",
        name="halo",
        line=dict(color="rgba(250, 204, 21, 0.22)", width=8.0),
        hoverinfo="skip",
        showlegend=False
    )

    trace_rastro = go.Scatter(
        x=[x_list[0]],
        y=[y_proy_list[0]],
        mode="lines",
        name=proyectil_lbl,
        line=dict(color="#facc15", width=2.6)
    )

    trace_bala_halo = go.Scatter(
        x=[x_list[0]],
        y=[y_proy_list[0]],
        mode="markers",
        name="bala_halo",
        marker=dict(
            size=22,
            color="rgba(250, 204, 21, 0.20)",
            symbol="circle"
        ),
        hoverinfo="skip",
        showlegend=False
    )

    trace_bala = go.Scatter(
        x=[x_list[0]],
        y=[y_proy_list[0]],
        mode="markers",
        name="bala",
        marker=dict(
            size=10,
            color="#fef08a",
            symbol="circle",
            line=dict(width=2, color="#facc15")
        ),
        showlegend=False
    )

    trace_extremos = go.Scatter(
        x=[0, distancia_val],
        y=[-altura_mira_val, tamano_val],
        mode="markers",
        name="extremos",
        marker=dict(
            size=[8, 14],
            color=["#71717a", "#ffffff"],
            symbol=["circle-open", "x-thin"],
            line=dict(width=2.5, color="#ffffff")
        ),
        showlegend=False
    )

    frames = []
    for f_idx in range(1, total_frames + 1):
        frac = f_idx / total_frames
        idx_fin = min(max(int(frac * (n_pts - 1)), 1), n_pts - 1)
        x_seg = x_list[: idx_fin + 1]
        y_seg = y_proy_list[: idx_fin + 1]
        xb = [x_list[idx_fin]]
        yb = [y_proy_list[idx_fin]]

        frames.append(
            go.Frame(
                name=f"frame_{f_idx}",
                data=[
                    trace_mira,
                    trace_guia,
                    go.Scatter(x=x_seg, y=y_seg, mode="lines", line=dict(color="rgba(250, 204, 21, 0.22)", width=8.0)),
                    go.Scatter(x=x_seg, y=y_seg, mode="lines", line=dict(color="#facc15", width=2.6)),
                    go.Scatter(x=xb, y=yb, mode="markers", marker=dict(size=22, color="rgba(250, 204, 21, 0.20)", symbol="circle")),
                    go.Scatter(x=xb, y=yb, mode="markers", marker=dict(size=10, color="#fef08a", symbol="circle", line=dict(width=2, color="#facc15"))),
                    trace_extremos
                ]
            )
        )

    fig = go.Figure(
        data=[trace_mira, trace_guia, trace_rastro_halo, trace_rastro, trace_bala_halo, trace_bala, trace_extremos],
        frames=frames
    )

    rango_y = max(max_y_val - min_y_val, 2.0)
    margen_inf = min_y_val - rango_y * 0.22
    margen_sup = max_y_val + rango_y * 0.28

    fig.update_layout(
        paper_bgcolor="#0b0b0e",
        plot_bgcolor="#070709",
        font=dict(color="#a1a1aa", family="sans-serif", size=11),
        xaxis_title=dict(text=f"{eje_x_lbl} ({unidad_dist_corta_val})", font=dict(size=11, color="#e4e4e7")),
        yaxis_title=dict(text=f"{eje_y_lbl} ({unidad_tam_corta_val})", font=dict(size=11, color="#e4e4e7")),
        yaxis=dict(
            range=[margen_inf, margen_sup],
            gridcolor="#1a1a22",
            zerolinecolor="#32323e",
            showline=True,
            linecolor="#27272f",
            showspikes=False
        ),
        xaxis=dict(
            range=[-distancia_val * 0.025, distancia_val * 1.06],
            gridcolor="#1a1a22",
            showline=True,
            linecolor="#27272f",
            showspikes=False
        ),
        shapes=[
            dict(
                type="line",
                x0=distancia_val,
                x1=distancia_val,
                y0=margen_inf,
                y1=margen_sup,
                line=dict(color="rgba(255, 255, 255, 0.14)", width=1, dash="dot")
            )
        ],
        height=370,
        margin=dict(l=18, r=18, t=22, b=72),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=10, color="#d4d4d8")
        ),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#121216", bordercolor="#32323e", font=dict(color="#ffffff", size=12)),
        updatemenus=[
            dict(
                type="buttons",
                showactive=False,
                x=0.0,
                y=-0.20,
                xanchor="left",
                yanchor="top",
                pad=dict(r=12, t=4, b=4),
                bgcolor="#18181f",
                bordercolor="#3f3f4e",
                font=dict(color="#ffffff", size=12),
                buttons=[
                    dict(
                        label=f"  ▶  {play_lbl}  ",
                        method="animate",
                        args=[
                            None,
                            dict(
                                frame=dict(duration=20, redraw=False),
                                transition=dict(duration=0),
                                fromcurrent=True,
                                mode="immediate"
                            )
                        ]
                    )
                ]
            ),
            dict(
                type="buttons",
                showactive=False,
                x=0.14,
                y=-0.20,
                xanchor="left",
                yanchor="top",
                pad=dict(l=12, t=4, b=4),
                bgcolor="#18181f",
                bordercolor="#3f3f4e",
                font=dict(color="#ffffff", size=12),
                buttons=[
                    dict(
                        label=f"  ⏸  {pausa_lbl}  ",
                        method="animate",
                        args=[
                            [None],
                            dict(
                                frame=dict(duration=0, redraw=False),
                                transition=dict(duration=0),
                                mode="immediate"
                            )
                        ]
                    )
                ]
            )
        ]
    )
    return fig


# =========================================================
# PÁGINA 1: PRINCIPAL (SIN ANIMACIÓN)
# =========================================================
if st.session_state["pagina"] == "principal":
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

        st.plotly_chart(
            construir_grafica_principal(),
            use_container_width=True,
            config={"displayModeBar": False},
            key="grafica_principal"
        )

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


# =========================================================
# PÁGINA 2: SIMULACIÓN DEDICADA (SIN PARÁMETROS)
# =========================================================
else:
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

    fig_sim = construir_grafica_simulacion_fluida(
        float(distancia),
        float(tamano),
        float(altura_mira),
        unidad_dist_corta,
        unidad_tam_corta,
        t["eje_x"],
        t["eje_y"],
        t["linea_mira"],
        t["trayectoria_proyectil"],
        t["proyectil_movil"],
        t["play_label"],
        t["pausa_label"],
        tuple(x_vals),
        tuple(y_proyectil_vals),
        float(min_y),
        float(max_y)
    )

    with st.container(border=True):
        st.plotly_chart(
            fig_sim,
            use_container_width=True,
            config={"displayModeBar": False},
            key="grafica_simulacion_nativa"
        )

    # --- DATOS DEBAJO DE LA SIMULACIÓN ---
    s_col1, s_col2, s_col3 = st.columns(3)

    with s_col1:
        with st.container(border=True):
            st.metric(
                label=t["tiempo_vuelo_label"],
                value=f"{tiempo_vuelo_s:.3f} s"
            )
            st.caption(f"{t['tiempo_vuelo_desc']} ({velocidad_ref:g} m/s)")

    with s_col2:
        with st.container(border=True):
            st.metric(
                label=t["dist_recorrida_label"],
                value=f"{distancia:g} {unidad_dist_corta}"
            )
            st.caption(f"{t['dist_recorrida_desc']} {dist_m:.2f} m")

    with s_col3:
        with st.container(border=True):
            st.metric(
                label=t["desv_final_label"],
                value=f"{desv_total_unidad:g} {unidad_tam_corta}"
            )
            st.caption(f"{t['desv_final_desc']} {tamano:g} + {altura_mira:g} {unidad_tam_corta}")
