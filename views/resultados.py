# views/resultados.py
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from utils.enfermeras_utils import get_default_excel_path

def _build_download_button(path: Path, label: str, mime: str):
    if path.exists():
        with open(path, "rb") as file:
            st.download_button(label=label, data=file, file_name=path.name, mime=mime)
    else:
        st.warning(f"No se encontró `{path.name}` en la carpeta del proyecto.")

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
    st.title("Resultados y descargas")
    st.caption("Visualiza las salidas del modelo, consulta materiales auxiliares y descarga rápidamente los artefactos necesarios.")

    st.markdown(
        """
        <div class="section-card">
            <h3>Panel de seguimiento</h3>
            <p>
                Cada corrida en MATLAB alimenta esta sección. Aquí puedes validar la coherencia de los datos,
                revisar gráficos rápidos y descargar los archivos fuente para nuevas simulaciones.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    try:
        excel_path = get_default_excel_path()
    except FileNotFoundError:
        excel_path = None
    matlab_candidates = [
        Path("data/modelo_nurses.m"),
        Path("modelo_nurses.m"),
    ]
    matlab_path = next((p for p in matlab_candidates if p.exists()), matlab_candidates[0])
    python_candidates = [
        Path("data/modelo_nurses.py"),
        Path("modelo_nurses.py"),
    ]
    python_path = next((p for p in python_candidates if p.exists()), python_candidates[0])
    diagram_candidates = [
        Path("data/diagrama_modelo.png"),
        Path("diagrama_modelo.png"),
    ]
    diagram_path = next((p for p in diagram_candidates if p.exists()), diagram_candidates[0])

    df_local: Optional[pd.DataFrame]
    if df is not None:
        df_local = df
    elif excel_path and excel_path.exists():
        df_local = pd.read_excel(excel_path)
    else:
        df_local = None

    resumen_cols = st.columns(3)
    last_update = (
        datetime.fromtimestamp(excel_path.stat().st_mtime).strftime("%d %b %Y %H:%M")
        if excel_path and excel_path.exists()
        else "Sin datos"
    )
    archivos_disp = sum(
        p is not None and isinstance(p, Path) and p.exists()
        for p in [excel_path, matlab_path, python_path, diagram_path]
    )
    resumen_cols[0].metric("Archivos disponibles", archivos_disp, "3 esperados")
    resumen_cols[1].metric("Registros en matriz", len(df_local) if df_local is not None else 0)
    resumen_cols[2].metric("Última actualización", last_update)

    tabs = st.tabs(["Vista rápida", "Descargas", "Material visual"])

    with tabs[0]:
        st.subheader("Tablero de datos")
        st.markdown(
            """
            <div class="section-card">
                <p>
                    Aquí se muestra la matriz de asignación resultante del modelo de optimización.
                    Cada fila representa una enfermera, y cada columna un turno específico.
                    Los valores son binarios: <strong style="color: green;">1 (asignada)</strong> indica que la enfermera cubre ese turno,
                    mientras que <strong style="color: red;">0 (no asignada)</strong> significa que no.
                    Revisa la cobertura por turno y la participación de enfermeras en los gráficos a continuación.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        if df_local is not None:
            # Apply styling to the dataframe: green for 1, red for 0
            def style_matrix(val):
                if val == 1:
                    return 'background-color: #d4edda; color: black;'  # Light green
                elif val == 0:
                    return 'background-color: #f8d7da; color: black;'  # Light red
                return ''

            styled_df = df_local.style.applymap(style_matrix, subset=df_local.columns[1:])
            st.dataframe(styled_df, use_container_width=True, height=400)

            turnos_df = df_local.iloc[:, 1:]
            cobertura_por_turno = turnos_df.sum(axis=0)
            asignaciones_por_enfermera = turnos_df.sum(axis=1)

            chart_cols = st.columns(2)
            fig_bar, ax_bar = plt.subplots(figsize=(6, 3.5))
            ax_bar.bar(cobertura_por_turno.index, cobertura_por_turno.values, color="#219ebc")
            ax_bar.set_ylabel("Asignaciones")
            ax_bar.set_title("Cobertura por turno (barras)")
            ax_bar.tick_params(axis="x", rotation=45)
            fig_bar.tight_layout()
            chart_cols[0].pyplot(fig_bar)

            activas = int((asignaciones_por_enfermera > 0).sum())
            inactivas = int((asignaciones_por_enfermera == 0).sum())
            fig_pie, ax_pie = plt.subplots(figsize=(4.5, 4.5))
            ax_pie.pie(
                [activas, inactivas],
                labels=["Activas", "Sin turnos"],
                autopct="%1.1f%%",
                colors=["#8ecae6", "#ffb703"],
                startangle=90,
            )
            ax_pie.set_title("Participación de enfermeras")
            chart_cols[1].pyplot(fig_pie)
        else:
            st.info(
                "Aún no se ha encontrado el archivo `resultados_modelo.xlsx`. "
                "Cuando generes los resultados en MATLAB y los guardes como Excel "
                "en la carpeta del proyecto, aparecerán aquí."
            )

    with tabs[1]:
        st.subheader("Centro de descargas")
        _build_download_button(matlab_path, "📥 Descargar código MATLAB", "text/plain")
        _build_download_button(python_path, "📥 Descargar modelo Python", "text/x-python")
        if excel_path and excel_path.exists():
            with open(excel_path, "rb") as f:
                st.download_button(
                    label="📥 Descargar resultados en Excel",
                    data=f,
                    file_name=excel_path.name,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
        elif df_local is not None:
            st.download_button(
                label="⬇️ Descargar datos actuales (CSV)",
                data=df_local.to_csv(index=False).encode("utf-8"),
                file_name="matriz_turnos.csv",
                mime="text/csv"
            )
        else:
            st.warning("No se encontró `resultados_modelo.xlsx` en la carpeta del proyecto.")

        if diagram_path.exists():
            with open(diagram_path, "rb") as f:
                st.download_button(
                    label="📥 Descargar diagrama del modelo",
                    data=f,
                    file_name=diagram_path.name,
                    mime="image/png"
                )
        else:
            st.markdown(
                '<p style="color: black;">Cuando tengas el diagrama del modelo, guárdalo como `diagrama_modelo.png` en la carpeta del proyecto.</p>',
                unsafe_allow_html=True
            )

    with tabs[2]:
        st.subheader("Visuales de referencia")
        if diagram_path.exists():
            st.image(str(diagram_path), caption="Diagrama del modelo", use_container_width=True)
        else:
            st.write("Puedes añadir diagramas de flujo, mapas de calor u otras visualizaciones exportadas desde MATLAB.")
        st.markdown(
            """
            <div class="section-card">
                <h4>Tips de interpretación</h4>
                <ul>
                    <li>Revisa la consistencia entre cobertura mínima/máxima en la tabla.</li>
                    <li>Valida que las enfermeras no sobrepasen el máximo semanal.</li>
                    <li>Si la Excel tiene varias hojas, considera subir la más relevante con totales agregados.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )
