# graficos/matriz_turnos.py

"""
Script utilitario para generar todas las imágenes basadas en la matriz Excel.
Guarda automáticamente los archivos dentro de la carpeta `img/`.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from graficos.visualizaciones import (
    barras_balance_asignaciones,
    barras_cobertura_por_turno,
    barras_turnos_por_enfermera,
    matriz_enfermera_turno,
    pie_enfermeras_activas,
)
from utils.enfermeras_utils import (
    cargar_matriz_asignacion,
    resumen_asignacion,
)

IMG_DIR = Path(__file__).resolve().parent.parent / "img"
IMG_DIR.mkdir(parents=True, exist_ok=True)


def generar_reportes_graficos(mostrar: bool = False):
    """
    Carga la matriz de asignación y genera todos los gráficos:
    - Heatmap enfermera-turno
    - Barras: turnos por enfermera
    - Barras: cobertura por turno
    - Pie: enfermeras activas vs sin turnos
    - Barras: uso vs capacidad (balance)
    """
    df = cargar_matriz_asignacion()
    resumen = resumen_asignacion(df)

    print("=== RESUMEN MATRIZ ===")
    print(f"Total enfermeras      : {resumen['total_enfermeras']}")
    print(f"Total turnos          : {resumen['total_turnos']}")
    print(f"Total asignaciones (1): {resumen['total_asignaciones']}")
    print(f"Promedio turnos/enfermera: {resumen['promedio_turnos_por_enfermera']:.2f}")
    print(f"Enfermeras sin turnos : {resumen['enfermeras_sin_turnos']}")

    figuras = [
        matriz_enfermera_turno(df, save_path=IMG_DIR / "matriz_turnos.png", show=mostrar),
        barras_turnos_por_enfermera(df, save_path=IMG_DIR / "turnos_por_enfermera.png", show=mostrar),
        barras_cobertura_por_turno(df, save_path=IMG_DIR / "cobertura_por_turno.png", show=mostrar),
        pie_enfermeras_activas(df, save_path=IMG_DIR / "enfermeras_activas.png", show=mostrar),
        barras_balance_asignaciones(resumen, save_path=IMG_DIR / "balance_asignaciones.png", show=mostrar),
    ]
    for fig in figuras:
        plt.close(fig)

    print("✅ Gráficos actualizados en la carpeta img/")


if __name__ == "__main__":
    generar_reportes_graficos(mostrar=False)
