# views/manual.py
import streamlit as st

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
        unsafe_allow_html=True
    )
    st.title("Manual de usuario")
    st.caption("Consulta los pasos clave para preparar datos en MATLAB, cargar resultados y operar la interfaz en pocos clics.")

    st.markdown(
        """
        <div class="section-card">
            <h3>Descripción general</h3>
            <p>
                Esta aplicación organiza el flujo completo: definición del modelo, resolución en MATLAB,
                exportación de resultados y visualización dinámica en Streamlit.
                Usa esta guía como checklist viviente de referencia rápida.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    step_cols = st.columns(4)
    pasos = [
        ("🧮", "Modelo", "Define el modelo matemático con restricciones de turnos y cobertura."),
        ("⚙️", "Resolver", "Ejecuta el script en MATLAB para resolver el modelo."),
        ("📊", "Exportar", "Exporta los resultados a un archivo Excel."),
        ("🌐", "Visualizar", "Muestra los datos y gráficos en la interfaz.")
    ]
    for col, (icono, titulo, descripcion) in zip(step_cols, pasos):
        col.markdown(
            f"""
            <div class="section-card" style="padding:0.8rem; text-align:center;">
                <div style="font-size:1.5rem;">{icono}</div>
                <strong>{titulo}</strong>
                <p style="font-size:0.9rem; margin-top:0.5rem;">{descripcion}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    tabs = st.tabs(["Componentes", "Generar resultados", "Uso en Streamlit", "Calculadora interactiva", "Extensiones"])

    with tabs[0]:
        st.subheader("Elementos principales")
        st.markdown(
            """
            - **Modelo matemático (0-1)** con restricciones de horas, descansos y cobertura.
            - **Modelo Python `data/modelo_nurses.py`** basado en PuLP que resuelve el problema sin salir de la app.
            - **Script MATLAB `modelo_nurses.m`** (versión original) para trazabilidad.
            - **Archivo `resultados_modelo.xlsx`** con asignaciones y métricas resumidas.
            - **Interfaz Streamlit** con la nueva **Calculadora de escenarios**.
            - **`requirements.txt`** con todas las dependencias necesarias para ejecutar la app y el solver en Python.
            """
        )
        st.info("Usa nombres de archivo consistentes para que la app detecte automáticamente los artefactos.")

    with tabs[1]:
        st.subheader("Pasos para MATLAB")
        bullet_cols = st.columns(2)
        bullet_cols[0].markdown(
            """
            1. Abre `modelo_nurses.m`.
            2. Ajusta TN, mínimos/máximos y horas límite según el escenario.
            3. Ejecuta el script y valida que haya solución.
            """)
        bullet_cols[1].markdown(
            """
            4. Exporta resultados a `resultados_modelo.xlsx`.
            5. Captura diagramas o gráficos relevantes como `diagrama_modelo.png`.
            6. Copia todo a la carpeta de la app.
            """)
        with st.expander("Checklist de exportación"):
            st.checkbox("Hoja Excel con asignación por turno", value=True)
            st.checkbox("Incluye métricas (horas, descansos)", value=True)
            st.checkbox("Diagrama PNG opcional", value=False)
        st.info(
            "Para correr el modelo desde la aplicación instala la dependencia PuLP: "
            "`pip install pulp`."
        )

    with tabs[2]:
        st.subheader("Navegación en la app")
        st.markdown(
            """
            1. Usa el panel izquierdo para escoger la sección.
            2. En **Resultados y descargas** revisa la tabla y el gráfico.
            3. Ejecuta la **Calculadora de escenarios** para simular dotaciones sin editar archivos externos.
            4. Descarga los archivos disponibles desde los botones negros.
            5. Vuelve a **Presentación del problema** cuando necesites recordar la lógica del modelo.
            """
        )
        st.success("Si los archivos están presentes, se habilitan automáticamente los botones de descarga.")
        st.code(
            "pip install -r requirements.txt\nstreamlit run app.py",
            language="bash"
        )
        st.info(
            "El archivo `requirements.txt` centraliza Streamlit, pandas, PuLP, matplotlib y otras librerías necesarias."
        )

    with tabs[3]:
        st.subheader("Calculadora interactiva")
        st.markdown(
            """
            Configura el número de enfermeras (TN), turnos totales (T) y decide si
            activar la restricción “cada enfermera debe tener mínimo un turno”.
            La vista invoca internamente `utils.resolver_modelo_enfermeras`, que a su vez llama a
            `data/modelo_nurses.py`.
            """
        )
        st.info(
            "Activa la casilla de comparación para resolver simultáneamente los escenarios "
            "con y sin la restricción y visualizar matrices y métricas lado a lado."
        )
        st.warning(
            "Si los parámetros no permiten una solución factible, la calculadora mostrará un aviso "
            "claramente indicando la infactibilidad."
        )
        st.markdown(
            """
            **Interpretación rápida**
            - Matriz verde/rojo: turnos asignados vs libres.
            - Barras: distribución por enfermera y por turno.
            - Comparación A/B: cambios en total de asignaciones, enfermeras sin turno y promedio.
            """
        )

    with tabs[4]:
        st.subheader("Ideas futuras")
        st.write(
            """
            - Conectar un solver Python (PuLP, OR-Tools, Pyomo) para resolver sin salir de la app.
            - Incluir formularios para capturar parámetros desde la interfaz.
            - Generar reportes PDF o dashboards interactivos automáticamente.
            """
        )

    st.success("El manual puede crecer a medida que el proyecto avance o el modelo se vuelva más complejo.")
