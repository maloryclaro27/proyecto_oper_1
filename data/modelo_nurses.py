"""
Implementación en Python del modelo de programación de turnos para enfermeras.

El módulo expone la función principal `solve_nurse_model`, la cual encapsula la
formulación MIP equivalente al script MATLAB original. Internamente utiliza PuLP
con el solver CBC (incluido por defecto) para resolver un problema de
maximización del número de turnos asignados, lo que equivale a minimizar el
tiempo ocioso semanal.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

try:
    import pulp
except ImportError:  # pragma: no cover - se evalúa en tiempo de ejecución
    pulp = None  # type: ignore[assignment]

# Parámetros base iguales al script de MATLAB
HOURS_PER_SHIFT = 8
MAX_WEEKLY_HOURS = 40
REST_WINDOW = 3  # cantidad de turnos consecutivos que no se pueden encadenar


def _flatten_by_day(matrix: Sequence[Sequence[int]]) -> List[int]:
    """Replica el comportamiento de reshape en MATLAB (orden columna a columna)."""
    np_matrix = np.array(matrix, dtype=int)
    return np_matrix.T.flatten(order="C").tolist()


BASE_NMIN_VECTOR = _flatten_by_day(
    [
        [3, 3, 4, 4, 3, 1, 1],
        [2, 3, 2, 2, 2, 1, 1],
        [1, 1, 1, 1, 1, 1, 1],
    ]
)

BASE_NMAX_VECTOR = _flatten_by_day(
    [
        [5, 4, 5, 5, 4, 2, 1],
        [3, 4, 3, 3, 4, 1, 1],
        [2, 2, 2, 2, 2, 1, 1],
    ]
)


@dataclass
class NurseModelResult:
    """
    Contenedor para el resultado del solver.

    Atributos
    ---------
    status:
        Estado reportado por PuLP (Optimal, Infeasible, etc.)
    feasible:
        Verdadero si se obtuvo una solución factible.
    objective_value:
        Valor de la función objetivo (máximo número de turnos asignados * h).
    assignment_df:
        DataFrame enfermera-turno, o None si no hay solución.
    decision_matrix:
        Matriz numpy con la asignación binaria.
    details:
        Métricas adicionales calculadas a partir de la solución.
    message:
        Texto adicional útil para diagnóstico.
    """

    status: str
    feasible: bool
    objective_value: Optional[float]
    assignment_df: Optional[pd.DataFrame]
    decision_matrix: Optional[np.ndarray]
    details: Dict[str, object]
    message: str = ""


def _cycle_vector(values: Sequence[int], target_length: int) -> List[int]:
    """
    Ajusta el vector base para que tenga la longitud solicitada.

    Si `target_length` es mayor que la longitud original, se repite el patrón.
    Si es menor, se recorta. Esto permite experimentar con diferentes números de
    turnos manteniendo la distribución del artículo como referencia.
    """
    base = list(values)
    if not base:
        raise ValueError("El vector base no puede estar vacío.")
    if target_length <= len(base):
        return base[:target_length]
    repeticiones = int(np.ceil(target_length / len(base)))
    extendido = (base * repeticiones)[:target_length]
    return extendido


def _default_demand_vectors(total_turns: int) -> Tuple[List[int], List[int]]:
    """Construye los vectores de demanda mínima y máxima con longitud T."""
    nmin = _cycle_vector(BASE_NMIN_VECTOR, total_turns)
    nmax = _cycle_vector(BASE_NMAX_VECTOR, total_turns)
    return nmin, nmax


def _build_assignment_dataframe(matrix: np.ndarray) -> pd.DataFrame:
    """Convierte la matriz binaria en un DataFrame con columnas Turno n."""
    num_nurses, num_turns = matrix.shape
    data = []
    for idx in range(num_nurses):
        fila = [idx + 1, *matrix[idx, :].tolist()]
        data.append(fila)
    columns = ["Enfermera"] + [f"Turno {j+1}" for j in range(num_turns)]
    return pd.DataFrame(data, columns=columns)


def solve_nurse_model(
    num_nurses: int,
    total_turns: int,
    usar_restriccion_min_turno: bool = False,
    demanda_minima: Optional[Sequence[int]] = None,
    demanda_maxima: Optional[Sequence[int]] = None,
    horas_por_turno: int = HOURS_PER_SHIFT,
    max_horas_semanales: int = MAX_WEEKLY_HOURS,
    exportar_excel: bool = False,
    ruta_excel: Optional[Path] = None,
) -> NurseModelResult:
    """
    Resuelve el modelo de turnos para los parámetros especificados.

    Parámetros
    ----------
    num_nurses:
        Cantidad total de enfermeras disponibles.
    total_turns:
        Número total de turnos en el horizonte (D * S).
    usar_restriccion_min_turno:
        Si es True cada enfermera debe recibir al menos un turno.
    demanda_minima / demanda_maxima:
        Secuencias del tamaño `total_turns` con los límites por turno. Si no se
        especifican se usa la distribución base del artículo, ajustada a T.
    horas_por_turno:
        Duración de cada turno. Default 8 horas.
    max_horas_semanales:
        Límite superior de horas trabajadas por enfermera (40 según el paper).
    exportar_excel:
        Si es True, se genera automáticamente un archivo Excel con la matriz.
    ruta_excel:
        Ruta opcional donde guardar el Excel. Por defecto en data/.

    Retorna
    -------
    NurseModelResult:
        Estructura con el estado del solver, matriz asignada y métricas.

    Comportamiento en caso infactible
    ---------------------------------
    El atributo `feasible` será False, `assignment_df` permanecerá None y el
    mensaje incluirá pistas para depuración.
    """
    if num_nurses <= 0 or total_turns <= 0:
        raise ValueError("num_nurses y total_turns deben ser positivos.")

    if pulp is None:  # pragma: no cover - depende del entorno
        raise ImportError(
            "El paquete 'pulp' es requerido para resolver el modelo en Python. "
            "Instálalo con `pip install pulp`."
        )

    if demanda_minima is None or demanda_maxima is None:
        demanda_minima, demanda_maxima = _default_demand_vectors(total_turns)

    if len(demanda_minima) != total_turns or len(demanda_maxima) != total_turns:
        raise ValueError("Los vectores de demanda deben tener longitud total_turns.")

    demanda_minima = list(demanda_minima)
    demanda_maxima = list(demanda_maxima)

    for idx, (min_v, max_v) in enumerate(zip(demanda_minima, demanda_maxima)):
        if min_v > max_v:
            raise ValueError(f"Demanda mínima mayor a la máxima en turno {idx + 1}.")

    modelo = pulp.LpProblem("NurseScheduling", pulp.LpMaximize)
    x = pulp.LpVariable.dicts(
        "x",
        (range(num_nurses), range(total_turns)),
        lowBound=0,
        upBound=1,
        cat=pulp.LpBinary,
    )

    # Objetivo: maximizar el número de turnos asignados (⇔ minimizar ocio).
    modelo += pulp.lpSum(x[i][j] for i in range(num_nurses) for j in range(total_turns))

    # Restricción de horas semanales.
    for i in range(num_nurses):
        modelo += (
            horas_por_turno * pulp.lpSum(x[i][j] for j in range(total_turns))
            <= max_horas_semanales
        )

    # Restricción de descanso en ventanas consecutivas.
    if total_turns >= REST_WINDOW:
        for i in range(num_nurses):
            for inicio in range(total_turns - REST_WINDOW + 1):
                modelo += (
                    pulp.lpSum(x[i][inicio + offset] for offset in range(REST_WINDOW))
                    <= 1
                )

    # Cobertura mínima y máxima por turno.
    for j in range(total_turns):
        modelo += pulp.lpSum(x[i][j] for i in range(num_nurses)) >= demanda_minima[j]
        modelo += pulp.lpSum(x[i][j] for i in range(num_nurses)) <= demanda_maxima[j]

    # Restricción opcional: cada enfermera recibe al menos un turno.
    if usar_restriccion_min_turno:
        for i in range(num_nurses):
            modelo += pulp.lpSum(x[i][j] for j in range(total_turns)) >= 1

    solver = pulp.PULP_CBC_CMD(msg=False)
    modelo.solve(solver)

    status = pulp.LpStatus.get(modelo.status, "Unknown")
    feasible = status in {"Optimal", "Feasible"}

    if not feasible:
        return NurseModelResult(
            status=status,
            feasible=False,
            objective_value=None,
            assignment_df=None,
            decision_matrix=None,
            details={"status": status},
            message="El modelo es infactible para los parámetros proporcionados.",
        )

    matrix = np.zeros((num_nurses, total_turns), dtype=int)
    for i in range(num_nurses):
        for j in range(total_turns):
            value = pulp.value(x[i][j])
            matrix[i, j] = 1 if value is not None and value >= 0.5 else 0

    assignment_df = _build_assignment_dataframe(matrix)
    total_assignments = int(matrix.sum())
    hours_per_nurse = (matrix.sum(axis=1) * horas_por_turno).tolist()
    coverage_per_shift = (matrix.sum(axis=0)).tolist()

    details: Dict[str, object] = {
        "total_asignaciones": total_assignments,
        "total_horas": total_assignments * horas_por_turno,
        "horas_por_enfermera": hours_per_nurse,
        "cobertura_por_turno": coverage_per_shift,
        "turnos_por_enfermera": matrix.sum(axis=1).tolist(),
        "horas_por_turno": horas_por_turno,
        "max_horas_semanales": max_horas_semanales,
    }

    if exportar_excel:
        destino = ruta_excel or Path(__file__).resolve().parent / "asignacion_turnos.xlsx"
        destino.parent.mkdir(parents=True, exist_ok=True)
        assignment_df.to_excel(destino, index=False)

    return NurseModelResult(
        status=status,
        feasible=True,
        objective_value=float(pulp.value(modelo.objective)),
        assignment_df=assignment_df,
        decision_matrix=matrix,
        details=details,
        message="Solución encontrada.",
    )


if __name__ == "__main__":  # pragma: no cover - utilidad manual
    resultado = solve_nurse_model(num_nurses=25, total_turns=21, usar_restriccion_min_turno=False)
    if resultado.feasible and resultado.assignment_df is not None:
        print("Asignación generada correctamente:")
        print(resultado.assignment_df.head())
        print(f"Total asignaciones: {resultado.details['total_asignaciones']}")
    else:
        print(f"El modelo no es factible ({resultado.status}).")
