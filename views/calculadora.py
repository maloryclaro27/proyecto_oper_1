# views/calculadora.py
from __future__ import annotations

from typing import Dict, Optional, Tuple

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from graficos import visualizaciones as viz
from utils.enfermeras_utils import (
    comparar_escenarios_restriccion,
    resolver_modelo_enfermeras,
)


def _style_assignment(df: pd.DataFrame) -> pd.io.formats.style.Styler:
    def style_cell(val):
        if val == 1:
            return "background-color: #d4edda; color: #111;"
        if val == 0:
            return "background-color: #f8d7da; color: #111;"
        return ""

    return df.style.applymap(style_cell, subset=df.columns[1:])


def _render_metricas(resumen: Dict[str, float]):
    metric_cols = st.columns(4)
    metric_cols[0].metric("Enfermeras", resumen["total_enfermeras"])
    metric_cols[1].metric("Turnos", resumen["total_turnos"])
    metric_cols[2].metric("Asignaciones", resumen["total_asignaciones"])
    metric_cols[3].metric(
        "Promedio turnos/enfermera",
        f"{resumen['promedio_turnos_por_enfermera']:.2f}",
    )


def _mostrar_graficos_basicos(df: pd.DataFrame):
    fig_heat = viz.matriz_enfermera_turno(df)
    st.pyplot(fig_heat)
    plt.close(fig_heat)

    col_a, col_b = st.columns(2)
    fig_a = viz.barras_turnos_por_enfermera(df)
    col_a.pyplot(fig_a)
    plt.close(fig_a)

    fig_b = viz.barras_cobertura_por_turno(df)
    col_b.pyplot(fig_b)
    plt.close(fig_b)


def _mostrar_comparacion(
    escenario_a: Dict[str, object],
    escenario_b: Dict[str, object],
    comparacion: Dict[str, object],
):
    st.subheader("Comparación: sin vs con restricción de mínimo turno")

    resumen_a = escenario_a["resumen"]
    resumen_b = escenario_b["resumen"]

    fig_comp = viz.barras_comparacion_metricas(
        resumen_a, resumen_b, "Sin restricción", "Con restricción"
    )
    st.pyplot(fig_comp)
    plt.close(fig_comp)

    cobertura_df = comparacion.get("cobertura_por_turno")
    if isinstance(cobertura_df, pd.DataFrame):
        cobertura_df["Diferencia"] = (
            cobertura_df["Con restricción"] - cobertura_df["Sin restricción"]
        )
        st.dataframe(cobertura_df, use_container_width=True)

    st.markdown(
        f"""
        - Cambio en asignaciones: **{comparacion.get('delta_asignaciones', 0):+d}**
        - Cambio en enfermeras sin turnos: **{comparacion.get('delta_enfermeras_sin_turnos', 0):+d}**
        - Variación promedio de turnos: **{comparacion.get('delta_promedio_turnos', 0):+.2f}**
        """
    )

    col1, col2 = st.columns(2)
    fig_sin = viz.matriz_enfermera_turno(escenario_a["dataframe"])
    col1.markdown("**Sin restricción**")
    col1.pyplot(fig_sin)
    plt.close(fig_sin)

    fig_con = viz.matriz_enfermera_turno(escenario_b["dataframe"])
    col2.markdown("**Con restricción**")
    col2.pyplot(fig_con)
    plt.close(fig_con)


def _resolver_escenario_principal(
    num_enfermeras: int,
    num_turnos: int,
    activar_restriccion: bool,
    comparar: bool,
) -> Tuple[
    Optional[Dict[str, object]],
    Optional[Tuple[Dict[str, object], Dict[str, object]]],
    Optional[Dict[str, object]],
]:
    if comparar:
        esc_sin, esc_con, comparacion = comparar_escenarios_restriccion(
            num_enfermeras=num_enfermeras, num_turnos=num_turnos
        )
        objetivo = esc_con if activar_restriccion else esc_sin
        return objetivo, (esc_sin, esc_con), comparacion
    resultado = resolver_modelo_enfermeras(
        num_enfermeras=num_enfermeras,
        num_turnos=num_turnos,
        usar_restriccion_min_turno=activar_restriccion,
    )
    return resultado, None, None


def render():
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
        unsafe_allow_html=True,
    )
    st.title("Calculadora de escenarios")
    st.caption(
        "Configura la cantidad de enfermeras, turnos y la restricción mínima "
        "para probar rápidamente diferentes combinaciones del modelo."
    )

    with st.expander("Parámetros del escenario", expanded=True):
        col_a, col_b = st.columns(2)
        num_enfermeras = col_a.number_input(
            "Número de enfermeras (TN)",
            min_value=5,
            max_value=500,
            value=25,
            step=1,
        )
        num_turnos = col_b.number_input(
            "Número total de turnos (T)",
            min_value=6,
            max_value=84,
            value=21,
            step=3,
            help="Para 7 días con 3 turnos por día utiliza 21.",
        )
        activar_restriccion = st.checkbox(
            "Activar restricción: cada enfermera debe tener al menos un turno",
            value=True,
        )
        comparar = st.checkbox(
            "Comparar contra el escenario opuesto (con vs sin restricción)",
            value=False,
        )
        ejecutar = st.button("Calcular asignación", type="primary")

    if not ejecutar:
        st.info("Ajusta los parámetros y presiona **Calcular asignación**.")
        return

    with st.spinner("Resolviendo modelo..."):
        resultado, escenarios, comparacion = _resolver_escenario_principal(
            int(num_enfermeras),
            int(num_turnos),
            bool(activar_restriccion),
            bool(comparar),
        )

    if resultado is None or not resultado.get("exito"):
        st.error(
            resultado.get("mensaje", "No se pudo obtener una solución.")
            if resultado
            else "No se pudo obtener una solución."
        )
        return

    df = resultado["dataframe"]
    resumen = resultado["resumen"]
    valor_obj = resumen.get("valor_objetivo")
    valor_texto = f"{valor_obj:.2f}" if valor_obj is not None else "N/D"
    st.success(f"Modelo resuelto ({resultado['estado']}). Valor objetivo: {valor_texto}")
    _render_metricas(resumen)

    st.markdown("### Matriz enfermera-turno")
    st.dataframe(_style_assignment(df), use_container_width=True, height=420)

    st.divider()
    st.markdown("### Visualizaciones del escenario")
    _mostrar_graficos_basicos(df)

    if escenarios and comparacion:
        esc_sin, esc_con = escenarios
        if esc_sin.get("exito") and esc_con.get("exito"):
            st.divider()
            _mostrar_comparacion(esc_sin, esc_con, comparacion)
        else:
            st.warning(
                "No se pudo generar la comparación porque uno de los escenarios es infactible."
            )
    elif escenarios:
        st.warning(
            "Se intentó comparar ambos escenarios, pero no se generó información suficiente."
        )
