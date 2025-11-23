"""
Funciones de visualización reutilizables para matrices de turnos y comparaciones.

Cada helper devuelve la figura de Matplotlib para integrarla fácilmente en
Streamlit y, opcionalmente, permite guardarla como archivo PNG.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def _finalizar_figura(fig, save_path: Optional[Path], show: bool) -> None:
    fig.tight_layout()
    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    if show:
        plt.show()


def matriz_enfermera_turno(
    df: pd.DataFrame,
    save_path: Optional[Path] = None,
    show: bool = False,
):
    """Heatmap binario verde/rojo de la matriz enfermera-turno."""
    turnos_df = df.iloc[:, 1:]
    matriz = turnos_df.to_numpy()

    fig, ax = plt.subplots(figsize=(12, 7))
    cmap = plt.get_cmap("Greens")
    cax = ax.imshow(matriz, cmap=cmap, aspect="auto", vmin=0, vmax=1)

    ax.set_title("Matriz enfermera-turno (1 en verde)")
    ax.set_xlabel("Turnos")
    ax.set_ylabel("Enfermeras")
    ax.set_xticks(np.arange(turnos_df.shape[1]))
    ax.set_xticklabels(turnos_df.columns, rotation=45, ha="right")
    ax.set_yticks(np.arange(df.shape[0]))
    ax.set_yticklabels(df["Enfermera"])

    fig.colorbar(cax, ax=ax, ticks=[0, 1], label="Asignación")
    _finalizar_figura(fig, save_path, show)
    return fig


def barras_turnos_por_enfermera(
    df: pd.DataFrame,
    save_path: Optional[Path] = None,
    show: bool = False,
):
    """Barras con el número de turnos asignados por enfermera."""
    turnos_por_enfermera = df.iloc[:, 1:].sum(axis=1)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(df["Enfermera"], turnos_por_enfermera, color="#219ebc")
    ax.set_xlabel("Enfermera")
    ax.set_ylabel("Número de turnos")
    ax.set_title("Distribución de turnos por enfermera")
    _finalizar_figura(fig, save_path, show)
    return fig


def barras_cobertura_por_turno(
    df: pd.DataFrame,
    save_path: Optional[Path] = None,
    show: bool = False,
):
    """Barras con la cobertura conseguida por turno."""
    cobertura_por_turno = df.iloc[:, 1:].sum(axis=0)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(cobertura_por_turno.index, cobertura_por_turno.values, color="#fb8500")
    ax.set_xlabel("Turno")
    ax.set_ylabel("Número de enfermeras")
    ax.set_title("Cobertura real por turno")
    ax.tick_params(axis="x", rotation=45)
    _finalizar_figura(fig, save_path, show)
    return fig


def pie_enfermeras_activas(
    df: pd.DataFrame,
    save_path: Optional[Path] = None,
    show: bool = False,
):
    """Pastel: enfermeras con al menos un turno vs sin asignación."""
    turnos_por_enfermera = df.iloc[:, 1:].sum(axis=1)
    activas = int((turnos_por_enfermera > 0).sum())
    inactivas = int((turnos_por_enfermera == 0).sum())

    fig, ax = plt.subplots(figsize=(5, 5))
    ax.pie(
        [activas, inactivas],
        labels=["Con ≥1 turno", "Sin turnos"],
        autopct="%1.1f%%",
        startangle=90,
        colors=["#219ebc", "#ffb703"],
    )
    ax.set_title("Participación de enfermeras")
    _finalizar_figura(fig, save_path, show)
    return fig


def barras_balance_asignaciones(
    resumen: dict,
    save_path: Optional[Path] = None,
    show: bool = False,
):
    """Barras que muestran turnos utilizados vs capacidad total."""
    total_asignaciones = resumen["total_asignaciones"]
    max_posible = resumen["total_enfermeras"] * resumen["total_turnos"]
    ocioso = max(0, max_posible - total_asignaciones)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(["Utilizado", "Disponible"], [total_asignaciones, ocioso],
           color=["#2a9d8f", "#e76f51"])
    ax.set_ylabel("Número de turnos")
    ax.set_title("Uso de turnos vs capacidad semanal")

    for i, val in enumerate([total_asignaciones, ocioso]):
        ax.text(i, val + max_posible * 0.01, f"{val}", ha="center", va="bottom")

    _finalizar_figura(fig, save_path, show)
    return fig


def barras_comparacion_metricas(
    resumen_a: dict,
    resumen_b: dict,
    etiqueta_a: str,
    etiqueta_b: str,
    save_path: Optional[Path] = None,
    show: bool = False,
):
    """Compara total de asignaciones, enfermeras sin turno y promedio por enfermera."""
    categorias = ["Asignaciones", "Sin turnos", "Promedio turnos"]
    valores_a = [
        resumen_a["total_asignaciones"],
        resumen_a["enfermeras_sin_turnos"],
        resumen_a["promedio_turnos_por_enfermera"],
    ]
    valores_b = [
        resumen_b["total_asignaciones"],
        resumen_b["enfermeras_sin_turnos"],
        resumen_b["promedio_turnos_por_enfermera"],
    ]

    x = np.arange(len(categorias))
    ancho = 0.35

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(x - ancho / 2, valores_a, width=ancho, label=etiqueta_a, color="#8ecae6")
    ax.bar(x + ancho / 2, valores_b, width=ancho, label=etiqueta_b, color="#ffb703")
    ax.set_xticks(x)
    ax.set_xticklabels(categorias)
    ax.set_ylabel("Valor")
    ax.set_title("Comparación de escenarios")
    ax.legend()

    _finalizar_figura(fig, save_path, show)
    return fig
