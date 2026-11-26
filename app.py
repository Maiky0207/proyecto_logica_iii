import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.minhash_synthesizer import generar_datos_desde_minhash, similitud_jaccard_minhash
from src.mapreduce_engine import ejecutar_mapreduce
from src.markov_transition import construir_playlist_markov, MATRICES_MARKOV
from src.music_model import (
    diagnosticar_estudiante,
    clasificar_dimension_music,
    interpretar_trayectoria_markov,
    generar_narrativa_completa,
    TABLA_MODELO_MUSIC
)

st.set_page_config(
    page_title="Lógica y Rep. III | Sistema Musical Universitario",
    page_icon="🎵",
    layout="wide"
)

st.title("🎵 Sistema Inteligente de Regulación y Recomendación Musical")
st.markdown("**Lógica y Representación III** • Universidad de Antioquia (Medellín, 2026)")
st.divider()

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("🎛️ Controles de Simulación")
    st.subheader("1. Base de Datos (MinHash)")
    n_pistas = st.slider("Cantidad de canciones sintéticas", 1000, 12000, 4000, step=1000)
    if st.button("⚡ Generar Nuevo Catálogo", use_container_width=True) or "df_minhash" not in st.session_state:
        with st.spinner("Creando canciones desde firmas MinHash..."):
            st.session_state["df_minhash"] = generar_datos_desde_minhash(cantidad=n_pistas)

    st.divider()
    st.subheader("2. Situación del Estudiante")
    hora = st.slider("Hora del día (0 - 23h)", 0, 23, 23)
    min_dormir = st.slider("Minutos para ir a dormir", 15, 240, 45, step=15)
    horas_sueno = st.slider("Horas que durmió anoche", 2.0, 10.0, 5.5, step=0.5)
    skips = st.slider("Canciones saltadas en la última hora", 0, 20, 11)
    largo_lista = st.slider("Cantidad de canciones a recomendar", 5, 12, 8)

df_catalogo = st.session_state["df_minhash"]

# --- EJECUCIÓN DEL PIPELINE ---
diagnostico = diagnosticar_estudiante(hora, skips, min_dormir, horas_sueno)
res_mr = ejecutar_mapreduce(df_catalogo.to_dict("records"), diagnostico["escenario"])

estado_inicial = "A" if diagnostico["nivel_estres"] == "Alto" else ("B" if diagnostico["nivel_estres"] == "Moderado" else "C")
playlist = construir_playlist_markov(res_mr["candidatas"], diagnostico["escenario"], estado_inicial, largo_lista)
df_playlist = pd.DataFrame(playlist)

if not df_playlist.empty:
    df_playlist["Dimension_MUSIC"] = df_playlist.apply(clasificar_dimension_music, axis=1)
    interpretacion = interpretar_trayectoria_markov(df_playlist, diagnostico["escenario"], estado_inicial)
else:
    interpretacion = {"delta_bpm": 0, "delta_ener": 0, "dim_dominante": "N/A", "detalles": []}

narrativa = generar_narrativa_completa(
    hora=hora,
    min_dormir=min_dormir,
    horas_sueno=horas_sueno,
    skips=skips,
    total_catalogo=len(df_catalogo),
    total_candidatas=len(res_mr["candidatas"]),
    tiempo_mr=res_mr["tiempo_ms"],
    diagnostico=diagnostico,
    df_playlist=df_playlist,
    estado_inicial=estado_inicial
)

# --- INDICADORES RÁPIDOS ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Catálogo Analizado", f"{len(df_catalogo):,} canciones")
c2.metric("Estado Emocional", f"Estrés {diagnostico['nivel_estres']}", f"Objetivo: {diagnostico['escenario']}")
c3.metric("Canciones Compatibles", f"{len(res_mr['candidatas']):,} pistas")
c4.metric("Cambio de Ritmo", f"{interpretacion['delta_bpm']:+} BPM", f"Perfil: {interpretacion['dim_dominante']}")

st.write("")

# --- PESTAÑAS (PRIMERA PESTAÑA: EXPLICACIÓN EN LENGUAJE NATURAL) ---
tab_relato, tab_mh, tab_mr, tab_mk, tab_mu = st.tabs([
    "🗣️ Explicación en Lenguaje Natural",
    "1️⃣ Detalle MinHash & Spotify",
    "2️⃣ Detalle MapReduce",
    "3️⃣ Detalle Cadena de Markov",
    "4️⃣ Detalle Modelo MUSIC"
])

# === PESTAÑA PRINCIPAL: LENGUAJE NATURAL ===
with tab_relato:
    st.subheader("¿Qué está pasando en este momento con el estudiante y el sistema?")
    st.caption("Esta lectura traduce automáticamente todos los cálculos matemáticos y gráficas a una explicación directa para la sustentación.")

    with st.container(border=True):
        st.markdown("### 🎓 1. Diagnóstico de la Situación del Estudiante")
        st.markdown(narrativa["estudiante"])

    with st.container(border=True):
        st.markdown("### ⚙️ 2. ¿Cómo filtró el sistema las canciones? (MinHash + MapReduce)")
        st.markdown(narrativa["proceso"])

    with st.container(border=True):
        st.markdown("### 🎶 3. ¿Qué música le recomendó y por qué? (Markov + Modelo MUSIC)")
        st.markdown(narrativa["resultado"])

    if not df_playlist.empty:
        st.markdown("#### 📋 Lista Final de Canciones Recomendadas (En orden de reproducción)")
        tabla_simple = df_playlist[[
            "Paso", "track_name", "genre", "bpm", "energy", "Dimension_MUSIC", "Nombre_Estado"
        ]].rename(columns={
            "Paso": "Orden",
            "track_name": "Canción",
            "genre": "Género",
            "bpm": "Ritmo (BPM)",
            "energy": "Energía (0-1)",
            "Dimension_MUSIC": "Perfil Psicológico (MUSIC)",
            "Nombre_Estado": "Etapa de Transición"
        })
        st.dataframe(tabla_simple, use_container_width=True, hide_index=True)

# === PESTAÑA 1: MINHASH ===
with tab_mh:
    st.subheader("Síntesis de Datos vía MinHash y Métricas Acústicas Spotify Web API")
    col_mh1, col_mh2 = st.columns([1.5, 1])

    with col_mh1:
        st.dataframe(
            df_catalogo[[
                "track_id", "minhash_preview", "lsh_banda_0",
                "genre", "bpm", "energy", "valence", "instrumentalness", "speechiness"
            ]].head(10),
            use_container_width=True
        )
        with st.container(border=True):
            st.markdown("#### 📖 Significado de las Métricas")
            st.markdown(
                "- **Firma MinHash & Banda LSH:** Huella numérica de 32 hashes que agrupa canciones parecidas para evitar monotonía.\n"
                "- **Valence:** Positividad emocional (`1` = alegre, `0` = melancólica).\n"
                "- **Energy:** Intensidad y ruido (`1` = muy intensa, `0` = muy suave).\n"
                "- **Instrumentalness:** Valores `> 0.5` indican música sin letra (ideal para estudiar).\n"
                "- **Speechiness:** Valores `> 0.66` indican exceso de voz hablada (distracción)."
            )

    with col_mh2:
        st.markdown("#### 🔬 Comparador de Similitud Jaccard (MinHash)")
        muestra_ids = df_catalogo["track_id"].head(40).tolist()
        sel_1 = st.selectbox("Canción A", muestra_ids, index=0)
        sel_2 = st.selectbox("Canción B", muestra_ids, index=1)

        p1 = df_catalogo[df_catalogo["track_id"] == sel_1].iloc[0]
        p2 = df_catalogo[df_catalogo["track_id"] == sel_2].iloc[0]
        jaccard = similitud_jaccard_minhash(p1["minhash_sig"], p2["minhash_sig"])

        st.metric("Similitud Estimada", f"{jaccard * 100:.1f}%")
        if jaccard >= 0.70:
            st.error("Demasiado parecidas: el sistema evita ponerlas seguidas para que el estudiante no se aburra ni salte la pista.")
        else:
            st.success("Similitud adecuada: mantienen coherencia sin ser repetitivas.")

# === PESTAÑA 2: MAPREDUCE ===
with tab_mr:
    st.subheader("Filtrado Paralelo MapReduce")
    df_nodos = pd.DataFrame(res_mr["nodos"])
    col_mr1, col_mr2 = st.columns([1.1, 1])
    with col_mr1:
        st.dataframe(df_nodos, use_container_width=True)
        st.info(f"**Regla aplicada:** `{res_mr['info_regla']['criterio']}`")
    with col_mr2:
        fig_nodos = px.bar(
            df_nodos, x="Nodo Map", y=["Pares (K,V) Emitidos", "Descartadas"],
            barmode="stack", title="Canciones Aceptadas vs. Descartadas por Nodo",
            color_discrete_sequence=["#1DB954", "#3A3F4B"]
        )
        st.plotly_chart(fig_nodos, use_container_width=True)

# === PESTAÑA 3: CADENA DE MARKOV ===
with tab_mk:
    st.subheader("Cadena de Markov: Transiciones Suaves")
    col_mk1, col_mk2 = st.columns([1, 1.5])
    with col_mk1:
        st.markdown(f"**Matriz de Probabilidades (`{diagnostico['escenario']}`)**")
        st.dataframe(pd.DataFrame(MATRICES_MARKOV[diagnostico["escenario"]]).T, use_container_width=True)
    with col_mk2:
        if not df_playlist.empty:
            fig_curva = go.Figure()
            fig_curva.add_trace(go.Scatter(
                x=df_playlist["Paso"], y=df_playlist["bpm"],
                mode="lines+markers+text", name="BPM",
                text=df_playlist["Estado"], textposition="top center",
                line=dict(color="#1DB954", width=3)
            ))
            fig_curva.add_trace(go.Scatter(
                x=df_playlist["Paso"], y=df_playlist["energy"] * 100,
                mode="lines+markers", name="Energía (x100)",
                line=dict(color="#FF595E", width=3, dash="dot")
            ))
            fig_curva.update_layout(title="Evolución del Ritmo y Energía", xaxis_title="Orden", yaxis_title="Valor")
            st.plotly_chart(fig_curva, use_container_width=True)

# === PESTAÑA 4: MODELO MUSIC ===
with tab_mu:
    st.subheader("Modelo MUSIC y Personalidad (Cinco Grandes / Big Five)")
    col_mu1, col_mu2 = st.columns([1.1, 1])
    with col_mu1:
        df_teoria = pd.DataFrame([
            {"Dimensión MUSIC": k, "Rasgos de Personalidad": v["personalidad"], "Tipo de Música": v["sonido"]}
            for k, v in TABLA_MODELO_MUSIC.items()
        ])
        st.table(df_teoria)
    with col_mu2:
        if not df_playlist.empty:
            conteo = df_playlist["Dimension_MUSIC"].value_counts().reset_index()
            conteo.columns = ["Dimensión MUSIC", "Cantidad"]
            fig_music = px.pie(conteo, names="Dimensión MUSIC", values="Cantidad", hole=0.45)
            st.plotly_chart(fig_music, use_container_width=True)