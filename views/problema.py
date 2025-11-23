# views/problema.py
from pathlib import Path
from typing import Any, Dict, Optional

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

def render(df: Optional[pd.DataFrame] = None, resumen: Optional[Dict[str, Any]] = None):
    st.markdown(
        """
        <style>
        .stMarkdown p, .stMarkdown li, .stMarkdown span, .stMarkdown strong,
        .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4,
        .stMarkdown h5, .stMarkdown h6 {
            color: #111 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    st.title("Presentación del problema")
    st.caption("Descubre por qué la planificación de turnos requiere un modelo matemático robusto y visualiza los puntos críticos de decisión.")

    st.markdown(
        """
        <div class="section-card">
            <h3>Contexto general</h3>
            <p>
                El hospital opera 24/7 y cada semana se deben coordinar múltiples enfermeras,
                asegurando continuidad asistencial, descansos y control de costos.
                El modelo analiza simultáneamente el número de personas por turno, las horas trabajadas
                y los tiempos de recuperación entre jornadas.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)
    col1.metric(
        "Enfermeras consideradas",
        resumen["total_enfermeras"] if resumen else "12",
        None if resumen else "+2 en reserva",
    )
    col2.metric("Horizonte", "7 días", "Turnos diarios")
    col3.metric(
        "Restricciones activas",
        "4",
        "Cobertura + descanso"
    )

    cobertura_pct = 100
    st.progress(cobertura_pct, text="Cobertura estimada de la demanda semanal")

    tabs = st.tabs(["Importancia y riesgos", "Tipo de problema", "Función objetivo"])

    with tabs[0]:
        st.markdown(
            """
            - Evitar fatiga y sobrecarga del personal en turnos críticos.
            - Reducir costos por asignaciones innecesarias.
            - Mantener disponibilidad constante para atenciones urgentes.
            - Registrar evidencia para auditorías de calidad y seguridad del paciente.
            """
        )
        st.warning("Cualquier quiebre de turno genera impacto directo en la atención y en los indicadores de acreditación.")

    with tabs[1]:
        st.markdown(
            """
            El caso se formula como un **modelo de programación entera lineal 0–1** (Nurse Rostering):
            - Variables binarias \\(x_{i,j}\\) determinan si la enfermera *i* cubre el turno *j*.
            - La función objetivo, restricciones y parámetros son lineales.
            - Permite evaluar escenarios hipotéticos variando demanda o dotaciones.
            """
        )

    with tabs[2]:
        st.markdown(
            """
            El objetivo busca **minimizar el tiempo ocioso** y aprovechar de forma eficiente las horas disponibles.
            """)
        st.code(
            "Min z = Σ(HorasDisponibles_i - HorasAsignadas_i)\n"
            "s.a.   Cobertura mínima ≤ Σ x_{i,j} ≤ Cobertura máxima\n"
            "       Descanso mínimo entre turnos\n"
            "       0 ≤ HorasAsignadas_i ≤ HorasMáximas",
            language="text"
        )
        with st.expander("Resumen conceptual"):
            st.write(
                """
                - Cada variable es binaria: en turno o en descanso.
                - Se mide el uso de horas frente al máximo permitido.
                - Se evita acumular huecos de cobertura.
                """
            )

    st.markdown("### Visualización rápida de demanda")
    fig, ax = plt.subplots(figsize=(12, 4))  # Increased width for better spacing
    if resumen and "cobertura_por_turno" in resumen:
        cobertura_series = resumen["cobertura_por_turno"]
        ax.bar(cobertura_series.index, cobertura_series.values, color="#fb8500")
        ax.set_ylabel("Cobertura real")
        ax.set_title("Cobertura registrada por turno")
        ax.tick_params(axis='x', rotation=90, labelsize=8)  # Rotate 90 degrees and smaller font
        ax.set_xticks(range(0, len(cobertura_series), max(1, len(cobertura_series)//10)))  # Show every 10th label or so
    else:
        turnos = ["Mañana", "Tarde", "Noche"]
        demanda_min = [4, 4, 3]
        demanda_max = [6, 5, 4]
        posiciones = list(range(len(turnos)))
        ax.bar([x - 0.2 for x in posiciones], demanda_min, width=0.4, label="Demanda mínima", color="#8ecae6")
        ax.bar([x + 0.2 for x in posiciones], demanda_max, width=0.4, label="Demanda máxima", color="#ffb703")
        ax.set_xticks(posiciones)
        ax.set_xticklabels(turnos)
        ax.set_ylabel("Enfermeras")
        ax.set_title("Demanda estimada por turno")
        ax.legend()
    ax.set_facecolor("white")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    st.pyplot(fig)

    st.divider()

    st.markdown("### Restricciones principales")
    left, right = st.columns(2)
    left.success("**Límite de horas:** cada enfermera ≤ 40h/semana.")
    left.info("**Descansos:** mínimo dos turnos de separación tras cada jornada.")
    if resumen:
        right.warning(f"**Cobertura real:** {resumen['total_asignaciones']} asignaciones en la semana.")
    else:
        right.warning("**Cobertura:** mantener entre Nmin y Nmax en cada franja.")
    right.error("**Variables binarias:** no se permiten asignaciones parciales.")

    st.markdown(
        """
        <div class="section-card">
            <h4>Resumen</h4>
            <p>
                El modelo asigna qué enfermera cubre cada turno equilibrando cobertura, descanso
                y uso eficiente de recursos. Se puede extender con preferencias personales,
                reglas sindicales o métricas de satisfacción.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Descargar artículo relacionado")
    pdf_path = Path("data/A-mathematical-programming-model-for-scheduling-of-nurses-labor-shiftsJournal-of-Medical-Systems.pdf")
    if pdf_path.exists():
        with open(pdf_path, "rb") as f:
            st.download_button(
                label="📥 Descargar artículo (PDF)",
                data=f,
                file_name=pdf_path.name,
                mime="application/pdf"
            )
    else:
        st.warning("PDF no encontrado.")
