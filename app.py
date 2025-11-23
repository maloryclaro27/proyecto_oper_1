# app.py
import streamlit as st

# Importar vistas
from views import calculadora, manual, problema, resultados

# Importar utilidades
from utils.enfermeras_utils import (
    cargar_matriz_asignacion,
    resumen_asignacion,
)

def main():
    st.set_page_config(
        page_title="Programación de turnos de enfermeras",
        page_icon="🩺",
        layout="wide"
    )

    # ===========================
    # CARGA AUTOMÁTICA DEL EXCEL
    # ===========================
    try:
        df = cargar_matriz_asignacion()
        resumen = resumen_asignacion(df)
    except Exception as e:
        df = None
        resumen = None
        st.error(f"⚠️ No se pudo cargar la matriz desde /data/. Error: {e}")

    # ===========================
    # ESTILOS Y HERO SECTION
    # ===========================
    st.markdown(
        """
        <style>
            :root {
                --primary-color: #ffb703;
                --secondary-color: #fb8500;
                --soft-gradient: linear-gradient(135deg, #fff7e6, #f6f1ff);
            }
            .stApp {
                background: var(--soft-gradient);
            }
            .block-container {
                padding-top: 1rem;
                padding-bottom: 2rem;
            }
            body, p, label, span, h1, h2, h3, h4, h5, h6, li {
                color: #111 !important;
            }
            .section-card, .section-card * {
                color: #111 !important;
            }
            .hero-card {
                background: rgba(255, 255, 255, 0.75);
                border: 1px solid rgba(0,0,0,0.08);
                border-radius: 1.2rem;
                padding: 1.5rem 2rem;
                box-shadow: 0 10px 25px rgba(0,0,0,0.08);
            }
            .hero-badge {
                background: #fff4d6;
                color: #111;
                display: inline-flex;
                align-items: center;
                gap: 0.4rem;
                padding: 0.2rem 0.9rem;
                border-radius: 999px;
                font-size: 0.9rem;
                margin-bottom: 0.6rem;
                border: 1px solid rgba(255,183,3,0.4);
            }
            .section-card {
                background: rgba(255, 255, 255, 0.92);
                border: 1px solid rgba(0,0,0,0.05);
                border-radius: 1rem;
                padding: 1.2rem;
                box-shadow: 0 6px 15px rgba(0,0,0,0.05);
                margin-bottom: 1.25rem;
            }
            .nav-card .stRadio > div {
                gap: 0.5rem;
            }
            .nav-card label[data-testid="stMarkdown"] span, .nav-card label {
                color: #111 !important;
            }
            .stMetric label, .stMetric div[data-testid="stMetricValue"] {
                color: #111 !important;
            }
            .stDownloadButton button, .stButton button {
                background: #fff;
                color: #111;
                border-radius: 999px;
                border: 1px solid rgba(0,0,0,0.2);
            }
            .stDownloadButton button:hover, .stButton button:hover {
                border-color: var(--secondary-color);
            }
        </style>
        """,
        unsafe_allow_html=True
    )

    # HERO CARD
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">🚀 Planificación Inteligente</div>
            <h1 style="margin-bottom:0.4rem;">Programación de turnos de enfermeras</h1>
            <p style="font-size:1.05rem; margin-bottom:0.2rem;">
                Explora el modelo matemático, consulta resultados de optimización, simula nuevos escenarios en la calculadora interactiva y obtén una guía rápida para operar la herramienta.
            </p>
            <small>Todo el contenido utiliza tipografía negra para máxima legibilidad.</small>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ===========================
    # METRICAS DESDE utils
    # ===========================

    if resumen:
        metrics = st.columns(4)
        metrics[0].metric("Enfermeras", resumen["total_enfermeras"])
        metrics[1].metric("Turnos", resumen["total_turnos"])
        metrics[2].metric("Asignaciones", resumen["total_asignaciones"])
        metrics[3].metric(
            "Promedio turnos/enfermera",
            f"{resumen['promedio_turnos_por_enfermera']:.2f}"
        )
    else:
        st.info("Sube el archivo desde 'Resultados y descargas' si no se cargó automáticamente.")

    st.write("")
    col_nav, col_content = st.columns([1, 3.2])

    # ===========================
    # NAVEGACIÓN A VISTAS
    # ===========================
    with col_nav:
        with st.expander("Navegación", expanded=True):
            st.markdown('<div class="section-card nav-card">', unsafe_allow_html=True)
            st.caption("Selecciona la sección y oculta este panel cuando necesites más espacio.")
            pagina = st.radio(
                "Ir a:",
                (
                    "Presentación del problema",
                    "Resultados y descargas",
                    "Calculadora de escenarios",
                    "Manual de usuario"
                ),
                index=0,
            )
            st.markdown("</div>", unsafe_allow_html=True)

    with col_content:
        if pagina == "Presentación del problema":
            problema.render(df, resumen)

        elif pagina == "Resultados y descargas":
            resultados.render(df, resumen)

        elif pagina == "Calculadora de escenarios":
            calculadora.render()

        elif pagina == "Manual de usuario":
            manual.render()

if __name__ == "__main__":
    main()
