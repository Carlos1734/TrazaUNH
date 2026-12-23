"""TrazaUNH: interfaz visual del modelo de simulación de expedientes.
Ejecutar: python -m streamlit run app.py
modelo.py conserva toda la lógica de tiempos, etapas y colas."""
import base64
import csv
import io
from html import escape
import streamlit as st
from modelo import (ETAPAS, TIEMPOS, ALERTA, iniciar, registrar, avanzar_varios,
                    indicadores, escenario)

st.set_page_config(page_title="TrazaUNH · Simulador", page_icon="📋", layout="wide")
if "modelo" not in st.session_state:
    st.session_state.modelo = iniciar()
m = st.session_state.modelo
if "reproduciendo" not in st.session_state:
    st.session_state.reproduciendo = False
    st.session_state.pasos_restantes = None


# Diseño: la información es dinámica; los dibujos son figuras SVG reutilizables.
CSS = """
<style>
.stApp, [data-testid="stAppViewContainer"] {background:#fbf7ef;color:#152443;}
[data-testid="stHeader"] {background:rgba(251,247,239,.92);}
.block-container {padding-top:2.7rem; padding-bottom:1.5rem; max-width:1600px;}
[data-testid="stSidebar"] {background:#101947; color:white;}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {color:#fff!important;}
[data-testid="stSidebar"] [role="radiogroup"] {gap:.6rem;}
[data-testid="stSidebar"] label:has(input:checked) {background:#1749d4;border-radius:10px;padding:10px;}
[data-testid="stSidebar"] label:has(input:not(:checked)) {padding:10px;}
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3 {color:#101947;}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p {color:#253650;}
[data-testid="stMain"] label p{color:#152443!important;}
[data-testid="stMain"] button[kind="primary"] p{color:white!important;}
[data-testid="stMain"] button[kind="secondary"] p{color:#152443!important;}
[data-testid="stMain"] [data-testid="stCaptionContainer"] p{color:#536482!important;}
[data-testid="stMain"] [data-testid="stSelectbox"] [data-baseweb="select"]>div{background:#fffdf8;color:#152443;}
[data-testid="stMetric"] {background:#fffdf8;border:1px solid #dfdfdf;border-radius:10px;padding:8px 12px;color:#101947;}
[data-testid="stMetricLabel"] p,[data-testid="stMetricValue"]{color:#101947!important;}
.stButton button[kind="primary"],.stFormSubmitButton button[kind="primary"]{background:#1749d4;color:white;border:0;border-radius:9px;}
.stButton button[kind="secondary"] {border-color:#1e3565;color:#152443;background:#fffdf9;border-radius:9px;}
.stButton button {min-height:42px;}
.traza-kicker {font-size:12px; font-weight:800; color:#2356c7;letter-spacing:1px;}
.traza-header{font-size:clamp(25px,3vw,40px);font-weight:850;color:#101947;line-height:1.08;margin:6px 0 10px;}
.traza-kpis {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:6px 0 10px;}
.traza-kpi {background:#fffdf9;border:1px solid #e1e4eb;border-radius:12px;padding:10px 14px;color:#152443;display:flex;align-items:center;gap:12px;}
.traza-kpi .num{font-size:32px;font-weight:800;line-height:1.05;}
.traza-kpi .icon{font-size:25px}.traza-kpi small{display:block;font-size:13px;font-weight:650;}
.traza-alert {padding:8px 12px;background:#ffebc7;border:1px solid #f3c777;color:#734200;border-radius:8px;font-size:14px;font-weight:750;margin-bottom:11px;}
.traza-alert.ok {background:#e8f1ec;color:#245e47;border-color:#bedbc8;}
.traza-board {background:#fffdf8;border:1px solid #a7b7dd;border-radius:14px;padding:15px;color:#142247;}
.traza-title {font-size:23px;font-weight:820;margin-bottom:10px;}
.traza-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:13px;}
.traza-card {background:#f6f2ea;border:1px solid #dfd9cd;border-radius:12px;text-align:center;padding:8px;min-width:0;position:relative;}
.traza-card.active {background:#e4f5e9;border-color:#acd9bc;}
.traza-card.congestion {background:#fff0d1;border:2px solid #e99723;padding:7px;}
.traza-card:not(:last-child):after {content:'➜';position:absolute;right:-16px;top:45%;z-index:2;font-size:21px;font-weight:bold;color:#244379;}
.traza-card h4 {font-size:clamp(13px,1.2vw,19px);margin:3px 0 8px;color:#101947;line-height:1.1;}
.traza-puestos {display:flex;justify-content:center;align-items:flex-end;gap:2px;height:106px;overflow:hidden;}
.traza-puesto {width:100%;max-width:157px;min-width:0;}
.traza-puesto img {width:100%;max-height:106px;object-fit:contain;display:block;}
.traza-puesto.ocupado{animation:entra .25s ease-out;}
@keyframes entra {from{opacity:.65;transform:translateX(-4px)}to{opacity:1;transform:translateX(0)}}
.traza-atencion{background:#ebe4d7;border-radius:8px;padding:4px;font-weight:750;font-size:13px;}
.traza-atencion.ocupada{background:#bdeac8;color:#14502d;}
.traza-id {font-size:11px;color:#18583b;font-weight:700;min-height:28px;padding-top:3px;}
.traza-queue{border-top:1px solid #d0d1d4;margin-top:3px;padding-top:5px;font-weight:750;font-size:13px;}
.traza-people{min-height:30px;display:flex;justify-content:center;align-items:center;gap:4px;flex-wrap:wrap;}
.traza-person{font-size:25px;color:#2165d8;display:inline-flex;line-height:1;}.traza-person.alerta{color:#cc790a;}
.traza-summary{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:10px;}
.traza-summary div{border-radius:8px;padding:8px 12px;font-size:13px;font-weight:700;}
.traza-observed{background:#ffebc7;color:#734200;}.traza-closed{background:#d8f1e0;color:#175b34;}
.traza-legend{font-size:12px;color:#536482;margin-top:9px;}
@media(max-width:850px){.traza-grid{grid-template-columns:repeat(2,minmax(0,1fr));}.traza-card:after{display:none;}.traza-kpis{grid-template-columns:repeat(2,minmax(0,1fr));}}

/* Estilos consistentes para descargas, controles y vistas secundarias. */
[data-testid="stDownloadButton"] button,
[data-testid="stDownloadButton"] button:hover {background:#1749d4!important;color:white!important;border:1px solid #1749d4!important;border-radius:9px;min-height:42px;}
[data-testid="stDownloadButton"] button p,[data-testid="stDownloadButton"] button span {color:white!important;}
[data-testid="stMain"] [data-testid="stWidgetLabel"] p,[data-testid="stMain"] [data-testid="stSlider"] p{color:#152443!important;}
[data-testid="stMain"] [data-testid="stSlider"] [data-testid="stTickBarMin"],[data-testid="stMain"] [data-testid="stSlider"] [data-testid="stTickBarMax"] {color:#364869!important;}
[data-testid="stMain"] [data-testid="stExpander"] summary{background:#fffdf8;color:#152443;}
[data-testid="stMain"] [data-testid="stExpander"] summary svg{fill:#152443;color:#152443;}
[data-testid="stMain"] [data-testid="stSelectbox"] [data-baseweb="select"]>div {border-color:#c5cce0!important;}
[data-testid="stMain"] [data-testid="stSelectbox"] [data-baseweb="select"] svg{fill:#152443;}
[data-testid="stMain"] [data-testid="stMetric"] {box-shadow:0 2px 9px #19285809;border-color:#dce1ec;}
[data-testid="stMain"] [data-testid="stMetricValue"] {font-size:clamp(18px,2.4vw,34px);}
[data-testid="stMain"] [data-testid="stAlert"] p {color:inherit;}
.traza-section{border:1px solid #d3d9e3;background:#fffdf8;color:#142247;border-radius:14px;padding:16px 18px;margin:6px 0 12px;}
.traza-section h3{margin:0 0 8px;font-size:21px;font-weight:800;color:#101947;}
.traza-section p{margin:5px 0 10px;color:#536482;font-size:13px;}
.traza-bars{display:flex;flex-direction:column;gap:12px;margin-top:12px;}
.traza-bar-row{display:grid;grid-template-columns:minmax(95px,155px) 1fr 75px;align-items:center;gap:10px;color:#243650;font-size:13px;font-weight:650;}
.traza-track{height:16px;background:#e7eaf2;border-radius:8px;overflow:hidden;}
.traza-bar{height:100%;border-radius:8px;background:#285dd8;}
.traza-bar.orange{background:#e49a25;}.traza-bar.green{background:#239968;}
.traza-chart-value{text-align:right;font-weight:750;}
.traza-table{width:100%;border-collapse:collapse;border:1px solid #dce2ed;font-size:13px;background:#fffdf8;color:#152443;}
.traza-table th{background:#e9effc;color:#142247;text-align:left;padding:9px 10px;border-bottom:1px solid #dce2ed;}
.traza-table td{padding:9px 10px;border-top:1px solid #e2e6ee;}
.traza-table tr:nth-child(even) td{background:#f7f9fd;}
.traza-table-wrap{overflow-x:auto;margin-top:8px;border-radius:9px;}
.traza-timeline{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:15px 0;}
.traza-step{background:#f0f2f8;border:1px solid #dce1ec;border-radius:10px;padding:10px 8px;text-align:center;color:#243650;font-size:13px;position:relative;font-weight:650;}
.traza-step b{display:block;font-size:17px;padding-bottom:4px;}
.traza-step small{display:block;font-size:12px;}
.traza-step.done{background:#e1f3e7;color:#175b34;border-color:#a8d5b5;}
.traza-step.current{background:#e1ebff;color:#1241a5;border:2px solid #295cda;}
.traza-step.observed{background:#ffebc7;color:#734200;border-color:#e7a544;}
.traza-info{background:#e9effc;color:#234385;padding:12px;border-radius:8px;font-size:14px;}
.traza-feature{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0;}
.traza-pill{background:#e7edfa;color:#184099;border:1px solid #cfdbf4;border-radius:9px;padding:8px 12px;font-size:13px;font-weight:700;}
@media(max-width:700px){.traza-timeline{grid-template-columns:repeat(2,minmax(0,1fr));}.traza-bar-row{grid-template-columns:95px 1fr 60px;gap:6px;}}

/* Contraste independiente del tema oscuro/claro del navegador. */
[data-testid="stDownloadButton"] button,
[data-testid="stDownloadButton"] button:hover,
[data-testid="stDownloadButton"] button:focus {
    background:#dbe8ff!important; border:1px solid #2860c7!important; color:#102d70!important;
}
[data-testid="stDownloadButton"] button *,
[data-testid="stMain"] [data-testid="stDownloadButton"] button * {
    color:#102d70!important; -webkit-text-fill-color:#102d70!important; font-weight:700!important;
}
[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
[data-testid="stMain"] [data-testid="stCaptionContainer"] * {color:#435575!important;}
/* Botones primarios: texto blanco aunque se aplique la regla de párrafos. */
.stButton button[kind="primary"] *, .stFormSubmitButton button[kind="primary"] * {
    color:#fff!important;-webkit-text-fill-color:#fff!important;
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# Cada dibujo se compone de un empleado, su mesa y, solo si está ocupado, un estudiante.
# SVG es una imagen de figuras geométricas; no controla el modelo ni ejecuta JavaScript.
def puesto_svg(ocupado, variante=0):
    pelo = ["#3b302c", "#302c36", "#513937", "#272535"][variante % 4]
    camisa = ["#2257aa", "#3152a8", "#164a91", "#3464c3"][variante % 4]
    extra = '<rect x="62" y="54" width="20" height="15" rx="2" fill="#546e9b" stroke="#182c49" stroke-width="1.6"/>' if variante != 3 else '<rect x="62" y="55" width="20" height="13" rx="2" fill="#fff" stroke="#24315b"/><path d="M62 55l10 8 10-8" fill="none" stroke="#24315b"/>'
    alumno = """
    <g stroke="#25314b" stroke-width="1.7" stroke-linejoin="round">
      <path d="M94 58q-10 2-12 11l-3 13 7 2 5-9 0 21 8 0 2-16 3 16 8 0-2-25q0-7-7-12" fill="#f1b83d"/>
      <path d="M91 92l-2 11h10l2-12m3 1 2 11h10l-5-12" fill="#365c84"/>
      <rect x="105" y="63" width="10" height="22" rx="5" fill="#2758b0"/>
      <circle cx="99" cy="47" r="10" fill="#efbc8a"/><path d="M88 50q-6-19 12-16 10 0 10 12l-7-6q-5 8-15 10" fill="#332b2a"/>
      <path d="M87 66l-13-8-6 7 18 12" fill="#f1b83d"/><rect x="66" y="53" width="12" height="16" rx="1" transform="rotate(-14 72 60)" fill="#fff"/>
    </g>""" if ocupado else ""
    dibujo = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 135 112">
    <ellipse cx="63" cy="103" rx="53" ry="4" fill="#c5c9cc" opacity=".55"/>
    <g stroke="#26354d" stroke-width="1.8" stroke-linejoin="round">
    <rect x="26" y="44" width="51" height="32" rx="8" fill="#a5b0bd"/>
    <path d="M29 70v-13q1-13 15-14l18 0q13 1 15 14v13" fill="{camisa}"/>
    <path d="M45 44l8 10 8-10" fill="#fff"/><path d="M51 53l4 0 2 15-5 0z" fill="#e4efff"/>
    <ellipse cx="53" cy="29" rx="15" ry="17" fill="#f0bd8f"/>
    <path d="M38 31q-7-19 10-22 18-5 22 12l-3 9-6-12q-8 9-23 10z" fill="{pelo}"/>
    <circle cx="48" cy="29" r="1.6" fill="#25314b" stroke="none"/><circle cx="59" cy="29" r="1.6" fill="#25314b" stroke="none"/>
    <path d="M49 36q4 4 9 0" fill="none" stroke="#934c37" stroke-width="1.3"/>
    <rect x="9" y="67" width="101" height="8" rx="3" fill="#ce8e4f"/>
    <rect x="15" y="75" width="89" height="25" rx="2" fill="#efc48b"/>
    <path d="M20 81h79M20 96h79" stroke="#dba96a" stroke-width="1"/>
    {extra}</g>{alumno}</svg>"""
    return "data:image/svg+xml;base64," + base64.b64encode(dibujo.encode()).decode()

PERSONA = '<svg width="23" height="25" viewBox="0 0 24 26" aria-hidden="true"><circle cx="12" cy="7" r="5" fill="currentColor"/><path d="M2 24v-4a10 10 0 0120 0v4z" fill="currentColor"/></svg>'

def tablero(modelo):
    """Genera las estaciones usando estados reales, no datos fijos del boceto."""
    k = indicadores(modelo)
    reloj = modelo["reloj"]
    tarjetas = []
    for i, etapa in enumerate(ETAPAS):
        activos = [e for e in modelo["expedientes"] if e["etapa"] == i and e["estado"] == "En atención"]
        cola = [e for e in modelo["expedientes"] if e["etapa"] == i and e["estado"] == "En cola"]
        capacidad = modelo["capacidades"][i]
        congestion = k["cuello"] == etapa and bool(cola)
        estilo = "congestion" if congestion else ("active" if activos else "")
        puestos = []
        for j in range(capacidad):
            ocupado = j < len(activos)
            clases = "traza-puesto ocupado" if ocupado else "traza-puesto"
            dibujo = puesto_svg(ocupado, i+j)
            puestos.append(f'<div class="{clases}"><img src="{dibujo}" alt="Puesto {"ocupado" if ocupado else "libre"}"></div>')
        personas = []
        for e in cola[:3]:
            espera = reloj - e["entrada"]
            clase = "alerta" if es_alerta(espera, congestion) else ""
            personas.append(f'<span class="traza-person {clase}" title="{e["id"]}: {espera} min">{PERSONA}</span>')
        if len(cola) > 3:
            personas.append(f'<span title="{len(cola)-3} más">+{len(cola)-3}</span>')
        ids = " · ".join(f'{e["id"]} ({e["restante"]} min)' for e in activos)
        ocupado = "ocupada" if activos else ""
        tarjetas.append(f"""<section class="traza-card {estilo}">
        <div class="traza-puestos">{"".join(puestos)}</div>
        <h4>{i+1:02d} {etapa}</h4>
        <div class="traza-atencion {ocupado}">{len(activos)}/{capacidad} en atención</div>
        <div class="traza-id">{ids if ids else "Puesto libre"}</div>
        <div class="traza-queue">{len(cola)} en cola</div>
        <div class="traza-people">{"".join(personas)}</div>
        </section>""")
    obs = [e["id"] for e in modelo["expedientes"] if e["estado"] == "Observado"]
    observados = ", ".join(obs[:5]) + (f" +{len(obs)-5}" if len(obs)>5 else "")
    alerta = k["cuello"] != "Sin espera registrada"
    texto_alerta = f'⚠ Cuello de botella estimado: {k["cuello"]}' if alerta else "✓ Sin espera registrada"
    kpis = "".join(f'<div class="traza-kpi"><span class="icon">{icono}</span><div><small>{nombre}</small><span class="num">{valor}</span></div></div>' for icono,nombre,valor in [
        ("⏱","Minuto",reloj),("📋","Registrados",k["ingresados"]),("⌛","Pendientes",k["pendientes"]),("✅","Cerrados",k["cerrados"])])
    return f"""<div class="traza-kpis">{kpis}</div>
    <div class="traza-alert {'' if alerta else 'ok'}">{texto_alerta}</div>
    <div class="traza-board"><div class="traza-title">Flujo de atención</div>
    <div class="traza-grid">{"".join(tarjetas)}</div>
    <div class="traza-summary"><div class="traza-observed">↻ Subsanación ({len(obs)}) · {observados or "Ninguno"}</div>
    <div class="traza-closed">✓ Cerrados ({k["cerrados"]})</div></div>
    <div class="traza-legend">Verde: en atención · Azul: esperando turno · Naranja: congestión o espera ≥ {ALERTA} min · Gris: puesto libre · Cada persona es un expediente ficticio.</div>
    </div>"""

def es_alerta(espera, congestion):
    return espera >= ALERTA or congestion

# Un menú en la barra lateral, no cuatro páginas independientes: el estado se conserva.
with st.sidebar:
    st.markdown("# ◈ TrazaUNH")
    st.caption("UNH · Ingeniería de Sistemas")
    vista = st.radio("Menú", ["▶ Simulación", "⌕ Seguimiento", "▥ Resultados", "⚙ Configuración"],
                    label_visibility="collapsed")
    st.divider()
    st.caption("ⓘ Prototipo académico · Datos y tiempos ficticios; no es un trámite real.")

def encabezado(titulo):
    st.markdown(f'<div class="traza-kicker">UNH / INGENIERÍA DE SISTEMAS</div><div class="traza-header">{titulo}</div>', unsafe_allow_html=True)

@st.dialog("Registrar trámite")
def dialogo_registro():
    with st.form("form_registro"):
        tipo = st.selectbox("Tipo de trámite", list(TIEMPOS))
        cantidad = st.number_input("Estudiantes", min_value=1, max_value=10, value=1)
        incompleto = st.checkbox("Documentación incompleta")
        a, b = st.columns(2)
        cancelar = a.form_submit_button("Cancelar", use_container_width=True)
        guardar = b.form_submit_button("Registrar", type="primary", use_container_width=True)
        if cancelar:
            st.rerun()
        if guardar:
            for _ in range(cantidad):
                registrar(st.session_state.modelo, tipo, incompleto)
            st.rerun()

@st.dialog("Reiniciar simulación")
def dialogo_reset():
    st.write("Se eliminarán los trámites y los tiempos de esta ejecución.")
    a, b = st.columns(2)
    if a.button("Cancelar", use_container_width=True):
        st.rerun()
    if b.button("Confirmar reinicio", type="primary", use_container_width=True):
        st.session_state.modelo = iniciar(st.session_state.modelo["capacidades"][1])
        st.rerun()


def tarjeta_texto(titulo, subtitulo, contenido):
    return f'<div class="traza-section"><h3>{escape(titulo)}</h3><p>{escape(subtitulo)}</p>{contenido}</div>'

def tabla_clara(headers, filas):
    """Tabla HTML de lectura: legible aunque el navegador use tema oscuro."""
    columnas = "".join(f"<th>{escape(str(x))}</th>" for x in headers)
    cuerpo = "".join("<tr>" + "".join(f"<td>{escape(str(x))}</td>" for x in fila) + "</tr>" for fila in filas)
    return f'<div class="traza-table-wrap"><table class="traza-table"><thead><tr>{columnas}</tr></thead><tbody>{cuerpo}</tbody></table></div>'

def barras(titulo, explicacion, datos):
    """Barras proporcionales, con etiquetas y números incluso si todos valen cero."""
    maximo = max([d[1] for d in datos] + [1])
    filas = []
    for nombre, valor, color in datos:
        porcentaje = 100 * valor / maximo
        filas.append(f'<div class="traza-bar-row"><div>{escape(nombre)}</div><div class="traza-track"><div class="traza-bar {color}" style="width:{porcentaje:.2f}%"></div></div><div class="traza-chart-value">{valor:g} min</div></div>')
    return tarjeta_texto(titulo, explicacion, '<div class="traza-bars">'+"".join(filas)+"</div>")

def desglose_tiempo(e, reloj):
    espera = sum(h["espera"] for h in e["historial"])
    atencion = sum(h["servicio"] for h in e["historial"] if h["etapa"] != "Subsanación")
    subsanacion = sum(h["servicio"] for h in e["historial"] if h["etapa"] == "Subsanación")
    if e["estado"] == "En cola":
        espera += reloj - e["entrada"]
    elif e["estado"] == "En atención":
        espera += e["inicio"] - e["entrada"]
        atencion += reloj - e["inicio"]
    elif e["estado"] == "Observado":
        subsanacion += reloj - e["entrada"]
    return espera, atencion, subsanacion

def duracion_etapas(modelo):
    # Solo visitas terminadas. Agrupamos las repeticiones de recepción por expediente.
    datos = []
    for etapa in ETAPAS + ["Subsanación"]:
        duraciones = []
        for e in modelo["expedientes"]:
            visitas = [h for h in e["historial"] if h["etapa"] == etapa]
            if visitas:
                duraciones.append(sum(h["espera"]+h["servicio"] for h in visitas))
        valor = round(sum(duraciones)/len(duraciones),1) if duraciones else 0
        datos.append((etapa, valor, "orange" if etapa=="Subsanación" else ""))
    return datos

def recorrido(e):
    pasos=[]
    for i,nombre in enumerate(ETAPAS):
        if e["estado"] == "Cerrado" or (i < e["etapa"] and e["estado"] != "Observado"):
            clase, etiqueta="done","✓ Completado"
        elif i == e["etapa"]:
            clase, etiqueta=("observed","↻ Subsanación") if e["estado"]=="Observado" else ("current",e["estado"])
        else:
            clase, etiqueta="","Pendiente"
        pasos.append(f'<div class="traza-step {clase}"><b>{i+1:02d}</b>{escape(nombre)}<small>{escape(etiqueta)}</small></div>')
    return '<div class="traza-timeline">'+"".join(pasos)+"</div>"

# El reloj avanza automáticamente en el panel principal, sin bloquear el menú.
# Si se cambia a otra pestaña, se pausa para poder revisar un estado estable.
if vista != "▶ Simulación":
    st.session_state.reproduciendo = False
    st.session_state.pasos_restantes = None

if vista == "▶ Simulación":
    a, b = st.columns([3,1], vertical_alignment="center")
    with a: encabezado("Simulador de trámites académicos")
    with b:
        if st.button("＋ Registrar trámite", type="primary", use_container_width=True):
            st.session_state.reproduciendo = False
            st.session_state.pasos_restantes = None
            dialogo_registro()

    # Streamlit llama a esta función aproximadamente cada 0.8 segundos:
    # representa un minuto del modelo, no un minuto real.
    @st.fragment(run_every=0.8 if st.session_state.reproduciendo else None)
    def reproducir_panel():
        modelo = st.session_state.modelo
        pendientes = any(e["estado"] != "Cerrado" for e in modelo["expedientes"])
        en_marcha = st.session_state.reproduciendo
        panel = st.empty()
        a,b,c,d=st.columns([1.5,1,1,.9])
        # Reproducir y pausar comparten un único espacio. Solo cuatro controles.
        etiqueta = "⏸ Pausar" if en_marcha else "▶ Reproducir hasta terminar"
        auto_pausa=a.button(etiqueta,type="primary",use_container_width=True,
                           disabled=not pendientes)
        veinte=b.button("Simular 20 min",use_container_width=True,disabled=en_marcha or not pendientes)
        uno=c.button("Avanzar 1 min",use_container_width=True,disabled=en_marcha or not pendientes)
        reset=d.button("Reiniciar",use_container_width=True,disabled=en_marcha)
        if auto_pausa:
            st.session_state.reproduciendo = not en_marcha
            st.session_state.pasos_restantes = None
            st.rerun()
        if veinte:
            st.session_state.reproduciendo = True
            st.session_state.pasos_restantes = 20
            st.rerun()
        if reset:
            dialogo_reset()
        if uno:
            avanzar_varios(modelo,1)
            st.rerun()
        if en_marcha and pendientes:
            avanzar_varios(modelo,1)
            if st.session_state.pasos_restantes is not None:
                st.session_state.pasos_restantes -= 1
            pendientes = any(e["estado"] != "Cerrado" for e in modelo["expedientes"])
            if not pendientes or st.session_state.pasos_restantes == 0:
                st.session_state.reproduciendo = False
                st.session_state.pasos_restantes = None
                st.rerun()
        panel.html(tablero(modelo))
        if st.session_state.reproduciendo:
            st.caption("▶ Reproduciendo automáticamente · 1 minuto simulado cada 0,8 s aproximadamente.")
        elif not any(e["estado"] != "Cerrado" for e in modelo["expedientes"]) and modelo["expedientes"]:
            st.html('<div class="traza-alert ok">✓ Todos los trámites de esta ejecución han finalizado.</div>')
        else:
            st.caption("Reproduce automáticamente, pausa para explicar una etapa o avanza un minuto. Al cambiar de pestaña se pausa.")
    reproducir_panel()
elif vista == "⌕ Seguimiento":
    encabezado("Seguimiento de expedientes")
    st.caption("Consulta en qué etapa está cada solicitud y su historial.")
    if not m["expedientes"]:
        st.html(tarjeta_texto("Consulta por código","No hay expedientes en esta ejecución.",
            '<div class="traza-info">Registra una solicitud en Simulación para ver su recorrido.</div>'))
    else:
        ids=[e["id"] for e in m["expedientes"]]
        codigo=st.selectbox("Selecciona el código del expediente",ids)
        e=next(e for e in m["expedientes"] if e["id"]==codigo)
        estado=e["estado"]
        ubicacion="Subsanación" if estado=="Observado" else ("Cerrado" if estado=="Cerrado" else ETAPAS[e["etapa"]])
        a,b,c=st.columns(3)
        a.metric("Estado",estado);b.metric("Ubicación",ubicacion)
        c.metric("Tiempo transcurrido (min)",(e["fin"] if estado=="Cerrado" else m["reloj"])-e["llegada"])
        st.html(tarjeta_texto(f'{codigo} · {e["tipo"]}',f'Registrado en el minuto {e["llegada"]}.',recorrido(e)))
        espera,atencion,subsanacion=desglose_tiempo(e,m["reloj"])
        a,b,c=st.columns(3)
        a.metric("Espera en cola (min)",espera)
        b.metric("Atención (min)",atencion)
        c.metric("Subsanación (min)",subsanacion)
        st.caption("El tiempo transcurrido es la suma de espera, atención y subsanación.")
        if estado=="Observado":
            st.html('<div class="traza-alert">↻ Documentación incompleta: volverá a Recepción tras la subsanación.</div>')
        if e["historial"]:
            filas=[[h["etapa"],h["entrada"],h["inicio"],h["salida"],h["espera"],h["servicio"]] for h in e["historial"]]
            st.html(tarjeta_texto("Historial del expediente","Tiempos en minutos simulados.",
                tabla_clara(["Etapa","Llegada","Inicio","Salida","Espera","Servicio"],filas)))
        else:
            st.html(tarjeta_texto("Historial del expediente","Todavía no hay etapas terminadas.",""))

def csv_expedientes(modelo):
    salida=io.StringIO()
    w=csv.writer(salida);w.writerow(["Codigo","Documento","Etapa","Estado","Llegada","Fin","Tiempo_total"])
    for e in modelo["expedientes"]:
        etapa="Subsanación" if e["estado"]=="Observado" else ("Finalizado" if e["estado"]=="Cerrado" else ETAPAS[e["etapa"]])
        fin=e["fin"] if e["fin"] is not None else modelo["reloj"]
        w.writerow([e["id"],e["tipo"],etapa,e["estado"],e["llegada"],e["fin"],fin-e["llegada"]])
    return "\ufeff"+salida.getvalue()

if vista == "▥ Resultados":
    encabezado("Resultados de la simulación")
    st.caption("Indicadores de la ejecución actual y comparación reproducible de alternativas.")
    k=indicadores(m)
    a,b,c=st.columns(3)
    a.metric("Cerrados",k["cerrados"]);b.metric("Tiempo medio (min)",k["tiempo_medio"] if k["tiempo_medio"] is not None else "—");c.metric("Mayor espera",k["cuello"])
    datos=[(r["Etapa"],r["Espera media (min)"], "orange" if r["Etapa"]==k["cuello"] else "") for r in k["etapas"]]
    st.html(barras("Tiempo promedio de espera en cola","No incluye atención ni subsanación. Naranja identifica la mayor espera.",datos))
    if all(r["Espera media (min)"]==0 for r in k["etapas"]):
        st.html('<div class="traza-alert ok">✓ No se ha registrado espera en esta ejecución.</div>')
    st.html(barras("Duración promedio por etapa","Suma de cola y atención de las visitas terminadas, agrupadas por expediente. Incluye subsanación si ocurrió.",duracion_etapas(m)))
    with st.expander("Ver datos por etapa"):
        st.html(tabla_clara(list(k["etapas"][0]),[list(r.values()) for r in k["etapas"]]))
    st.download_button("↓ Descargar CSV",csv_expedientes(m),"Expedientes.csv","text/csv")
    st.divider()
    encabezado("Comparación de escenarios")
    st.caption("Igual cantidad y tipo de trámites; únicamente cambia el número de revisores.")
    a,b=st.columns(2)
    n=a.slider("Solicitudes",5,40,20)
    intervalo=b.slider("Minutos entre llegadas",1,8,3)
    A=indicadores(escenario(n,intervalo,1));B=indicadores(escenario(n,intervalo,2))
    mejora=100*(A["tiempo_medio"]-B["tiempo_medio"])/A["tiempo_medio"] if A["tiempo_medio"] else 0
    a,b,c=st.columns(3)
    a.metric("A · 1 revisor",f'{A["tiempo_medio"]} min')
    b.metric("B · 2 revisores",f'{B["tiempo_medio"]} min')
    c.metric("Reducción simulada",f"{mejora:.1f}%")
    if mejora >= 0:
        st.html(f'<div class="traza-alert ok">✓ Con dos revisores, el tiempo promedio se reduce un {mejora:.1f}% en este escenario simulado.</div>')
    else:
        st.html(f'<div class="traza-alert">Con dos revisores, el tiempo promedio aumenta un {abs(mejora):.1f}% en este escenario simulado.</div>')
    st.html(barras("Tiempo total medio","Menor tiempo implica una atención más rápida.",
        [("A · 1 revisor",A["tiempo_medio"],""),("B · 2 revisores",B["tiempo_medio"],"green")]))
    st.html(tarjeta_texto("Cuello de botella por alternativa",f"Ambos escenarios finalizan {n} solicitudes.",
        tabla_clara(["Escenario","Mayor espera"],[["A · 1 revisor",A["cuello"]],["B · 2 revisores",B["cuello"]]])))
    reporte=(f"TRAZAUNH | REPORTE AUTOMÁTICO\nDATOS FICTICIOS - PROTOTIPO ACADÉMICO\n"
             f"Solicitudes: {n}; intervalo: {intervalo} min.\n"
             f"A (1 revisor): {A['tiempo_medio']} min, cuello: {A['cuello']}.\n"
             f"B (2 revisores): {B['tiempo_medio']} min, cuello: {B['cuello']}.\n"
             f"Reducción: {mejora:.1f}%. Resultados del modelo; no mediciones UNH.\n")
    st.download_button("↓ Descargar reporte TXT",reporte,"Resultados.txt","text/plain")

if vista == "⚙ Configuración":
    encabezado("Configuración")
    st.caption("Ajusta el personal de revisión y consulta las características del modelo.")
    st.html(tarjeta_texto("Personal disponible","Recepción, Resolución y Notificación siempre tienen una persona.",
         '<div class="traza-feature">'+"".join(f'<span class="traza-pill">{etapa} · {m["capacidades"][i]}</span>' for i,etapa in enumerate(ETAPAS))+"</div>"))
    a,b=st.columns([2,1],vertical_alignment="bottom")
    n=a.selectbox("Personal en Revisión", [1,2], index=m["capacidades"][1]-1)
    if b.button("Reiniciar y aplicar personal", type="primary",use_container_width=True):
        st.session_state.modelo = iniciar(n)
        st.rerun()
    st.html('<div class="traza-alert">Cambiar el personal reinicia la simulación actual.</div>')
    st.html(tarjeta_texto("Tiempos de atención","Minutos hipotéticos para demostrar el modelo; no corresponden a plazos oficiales.",
        tabla_clara(["Tipo de trámite"]+ETAPAS,[[tipo]+tiempos for tipo,tiempos in TIEMPOS.items()])))
