# Programación de turnos de enfermeras

Aplicación Streamlit que ilustra y ejecuta un modelo de programación entera 0-1 para asignar turnos de enfermeras (basado en Yilmaz, 2012). La solución actual combina:

- Migración del modelo desde MATLAB (`data/modelo_nurses.m`) hacia una versión Python con PuLP (`data/modelo_nurses.py`).
- Helpers reutilizables en `utils/` para cargar matrices, calcular resúmenes y orquestar corridas del solver.
- Visualizaciones en `graficos/` y nuevas vistas Streamlit (`views/`) con una calculadora interactiva que permite comparar escenarios con/ sin la restricción “cada enfermera recibe al menos un turno”.

## Requisitos

- Python 3.8 o superior.
- Dependencias listadas en `requirements.txt`, incluyendo Streamlit, pandas, numpy, matplotlib, PuLP y openpyxl.
- (Opcional) MATLAB si se desea replicar la versión original del paper.

## Instalación y uso rápido

```bash
python -m venv .venv
source .venv/bin/activate          # En Windows usar .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Ejecutar la aplicación

1. Coloca en `data/` los archivos de entrada opcionales (`resultados_modelo.xlsx`, `asignacion_turnos.xlsx`, `diagrama_modelo.png`).
2. Corre Streamlit:

```bash
streamlit run app.py
```

3. Usa el panel lateral para navegar por las vistas:
   - **Presentación del problema**: contexto, métrica y gráficos de demanda.
   - **Resultados y descargas**: tabla binaria, gráficos, enlaces a los scripts MATLAB/Python y a los Excel.
   - **Calculadora de escenarios**: formulario para configurar TN, T y la restricción mínima; ejecuta el solver en vivo y permite comparar escenarios A/B.
   - **Manual de usuario**: guía paso a paso (resumen incluido abajo).

## Flujo del programa (alto nivel)

```mermaid
flowchart LR
    A[Usuario en Streamlit] -->|Selecciona vista| B[app.py]
    B --> C{Vista seleccionada}
    C -->|Calculadora| D[views/calculadora.py]
    C -->|Resultados/Manual/Problema| E[Otras vistas]
    D --> F[utils/resolver_modelo_enfermeras]
    F --> G[data/solve_nurse_model]
    G --> H{PuLP Solver}
    H -->|Matriz óptima| I[DataFrame asignación]
    I --> J[Resumen y métricas]
    J --> K[graficos/visualizaciones]
    K --> L[Streamlit: tablas y gráficos]
    I --> M[Exportación opcional Excel]
```

## Estructura de carpetas

```text
.
├── app.py                     # Entrypoint Streamlit, define navegación
├── data/
│   ├── modelo_nurses.m        # Script MATLAB original
│   ├── modelo_nurses.py       # Versión Python con PuLP
│   └── resultados_modelo.xlsx # (Opcional) archivo Excel de asignaciones
├── graficos/
│   ├── __init__.py
│   ├── matriz_turnos.py       # Script CLI para regenerar imágenes
│   └── visualizaciones.py     # Funciones gráficas reutilizables
├── img/                       # Salida de imágenes generadas
├── utils/
│   ├── __init__.py
│   └── enfermeras_utils.py    # Carga, resúmenes y llamadas al solver
├── views/
│   ├── __init__.py
│   ├── calculadora.py         # Nueva calculadora interactiva
│   ├── manual.py              # Manual de usuario renderizado en Streamlit
│   ├── problema.py
│   └── resultados.py
├── requirements.txt
└── README.md
```

## Manual de usuario (resumen)

La vista `views/manual.py` actúa como tutorial embebido. Los puntos clave:

- **Componentes**: explica el modelo 0–1, la migración a Python, los scripts MATLAB, los Excel de resultados y la calculadora.
- **Generar resultados (MATLAB)**: instrucciones para ajustar parámetros, ejecutar el script y exportar `resultados_modelo.xlsx`. Incluye checklist y recordatorio de instalar PuLP para ejecutar el solver Python.
- **Navegación**: guía para alternar vistas desde el panel izquierdo, cómo revisar los gráficos en “Resultados y descargas” y cómo lanzar la calculadora.
- **Calculadora interactiva**: describe los formularios (TN, T, checkbox de restricción, opción de comparación), mensajes de infactibilidad y cómo interpretar matrices/ barras/ comparaciones A-B.
- **Extensiones**: ideas futuras como conectar OR-Tools/Pyomo, formularios adicionales o reportes automáticos.

## Guia de instalación, configuración y ejecución (detallada)

1. **Clonar el repositorio** y posicionarse en la raíz.
2. **Crear ambiente virtual** (`python -m venv .venv`) e instalar dependencias (`pip install -r requirements.txt`).
3. **Archivos de entrada**:
   - Si ya existe una matriz previa, colócala como `data/resultados_modelo.xlsx` o `data/asignacion_turnos.xlsx`.
   - Si no, usa la calculadora para generar una en vivo. Puedes exportarla con `exportar_excel=True` desde `utils.resolver_modelo_enfermeras` si deseas persistirla.
4. **Ejecutar**: `streamlit run app.py`. Streamlit abrirá el navegador y podrás navegar por las vistas.
5. **Comparar escenarios**: en la calculadora activa “Comparar contra el escenario opuesto” para resolver simultáneamente con y sin la restricción de mínimo un turno. Si uno de los escenarios es infactible, se mostrará un aviso claro.
6. **Descargas**: en la pestaña “Descargas” encontrarás los scripts MATLAB/Python, el Excel y (si existe) el diagrama PNG.

## Detalles del modelo Python

- **Entrada principal**: `solve_nurse_model(num_nurses, total_turns, usar_restriccion_min_turno, ...)`.
- **Restricciones**:
  - Máximo de 40h por enfermera (8h por turno).
  - Ventanas de descanso de tamaño 3 (no más de un turno en bloques consecutivos de tres).
  - Cobertura mínima/máxima por turno (basada en los vectores del paper, ajustados automáticamente al número de turnos solicitado).
  - Opcional: cada enfermera recibe al menos un turno.
- **Salidas**: DataFrame enfermera-turno, matriz numpy, valor objetivo y métricas (horas por enfermera, cobertura, etc.). Puede exportar directo a Excel.

## Diagrama de componentes (Mermaid)

```mermaid
graph TD
    subgraph Frontend
        A1[Streamlit: app.py]
        A2[views/problema.py]
        A3[views/resultados.py]
        A4[views/calculadora.py]
        A5[views/manual.py]
    end

    subgraph Backend Lógico
        B1[utils/enfermeras_utils.py]
        B2[graficos/visualizaciones.py]
    end

    subgraph Solver
        C1[data/modelo_nurses.py]
        C2[PuLP / CBC]
    end

    subgraph Datos
        D1[data/resultados_modelo.xlsx]
        D2[data/asignacion_turnos.xlsx]
        D3[img/*.png]
    end

    app.py --> A2
    app.py --> A3
    app.py --> A4
    app.py --> A5
    A4 --> B1
    A3 --> B1
    B1 --> C1
    C1 --> C2
    B1 --> B2
    B1 --> D1
    B1 --> D2
    B2 --> D3
```

## Buenas prácticas y tips

- Siempre revisar los mensajes de infactibilidad en la calculadora: permiten identificar si la combinación TN/T y las restricciones son coherentes con la demanda mínima.
- Cuando ejecutes fuera de Streamlit (por ejemplo, desde un script), puedes importar `solve_nurse_model` directamente para hacer batched runs o experimentar con distintos parámetros.
- Para regenerar las imágenes de la carpeta `img/`, usa `python graficos/matriz_turnos.py`.
- Mantén actualizado `requirements.txt` si agregas nuevos módulos a las vistas o funciones auxiliares para que otros puedan replicar el entorno.

¡Listo! Con estos pasos puedes clonar el repositorio, instalar dependencias, ejecutar la aplicación y entender el flujo completo desde la lógica matemática hasta la visualización interactiva.***
