# utils/enfermeras_utils.py

from pathlib import Path
from typing import Dict, Optional, Tuple, Union

import pandas as pd

from data.modelo_nurses import NurseModelResult, solve_nurse_model

# =========================
#  CARGA DE DATOS
# =========================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PathLike = Union[Path, str]


def get_default_excel_path() -> Path:
    """
    Devuelve la mejor ruta disponible para la matriz Excel.
    Busca primero asignacion_turnos.xlsx y luego resultados_modelo.xlsx.
    """
    candidatos = [
        PROJECT_ROOT / "data" / "asignacion_turnos.xlsx",
        PROJECT_ROOT / "data" / "resultados_modelo.xlsx",
        PROJECT_ROOT / "resultados_modelo.xlsx",
    ]
    for ruta in candidatos:
        if ruta.exists():
            return ruta
    raise FileNotFoundError(
        "No se encontró un archivo de asignación en data/. "
        "Asegúrate de subir asignacion_turnos.xlsx o resultados_modelo.xlsx."
    )


def cargar_matriz_asignacion(excel_path: Optional[PathLike] = None) -> pd.DataFrame:
    """
    Lee el archivo Excel con la matriz de asignación.
    Espera columnas: 'Enfermera', 'Turno 1', ..., 'Turno 21'.
    """
    if excel_path is None:
        excel_path = get_default_excel_path()
    excel_path = Path(excel_path)

    df = pd.read_excel(excel_path)

    # Aseguramos que la primera columna se llame exactamente 'Enfermera'
    if df.columns[0] != "Enfermera":
        df.rename(columns={df.columns[0]: "Enfermera"}, inplace=True)

    return df


# =========================
#  CÁLCULO DE RESÚMENES
# =========================

def resumen_asignacion(df: pd.DataFrame) -> dict:
    """
    Calcula métricas básicas de la asignación:
    - total_enfermeras
    - total_turnos (columnas de turnos)
    - total_asignaciones (cantidad de 1)
    - promedio_turnos_por_enfermera
    - enfermeras_sin_turnos
    - cobertura_por_turno (serie por columna)
    """
    turnos_df = df.iloc[:, 1:]  # todas menos 'Enfermera'

    total_enfermeras = df.shape[0]
    total_turnos = turnos_df.shape[1]
    total_asignaciones = int(turnos_df.to_numpy().sum())
    turnos_por_enfermera = turnos_df.sum(axis=1)
    promedio_turnos_enfermera = float(turnos_por_enfermera.mean())
    enfermeras_sin_turnos = int((turnos_por_enfermera == 0).sum())

    resumen = {
        "total_enfermeras": total_enfermeras,
        "total_turnos": total_turnos,
        "total_asignaciones": total_asignaciones,
        "promedio_turnos_por_enfermera": promedio_turnos_enfermera,
        "enfermeras_sin_turnos": enfermeras_sin_turnos,
        "turnos_por_enfermera": turnos_por_enfermera,
        "cobertura_por_turno": turnos_df.sum(axis=0),
    }
    return resumen


# =========================
#  MODEL HELPER FUNCTIONS
# =========================

def resolver_modelo_enfermeras(
    num_enfermeras: int,
    num_turnos: int,
    usar_restriccion_min_turno: bool,
    exportar_excel: bool = False,
    ruta_excel: Optional[PathLike] = None,
) -> Dict[str, object]:
    """
    Punto de entrada para la app: invoca el modelo Python y retorna artefactos listos.

    Regresa un diccionario con:
        - exito (bool)
        - mensaje y estado del solver
        - dataframe (pd.DataFrame) con la matriz si es factible
        - resumen (dict) con métricas extendidas
        - detalles (dict) con datos crudos del solver
    """
    ruta_excel_path: Optional[Path] = None
    if ruta_excel is not None:
        ruta_excel_path = Path(ruta_excel)

    resultado: NurseModelResult = solve_nurse_model(
        num_nurses=num_enfermeras,
        total_turns=num_turnos,
        usar_restriccion_min_turno=usar_restriccion_min_turno,
        exportar_excel=exportar_excel,
        ruta_excel=ruta_excel_path,
    )

    if not resultado.feasible or resultado.assignment_df is None:
        return {
            "exito": False,
            "mensaje": resultado.message,
            "estado": resultado.status,
            "dataframe": None,
            "resumen": None,
            "detalles": resultado.details,
        }

    resumen = resumen_asignacion(resultado.assignment_df)
    resumen.update(
        {
            "estado_solver": resultado.status,
            "valor_objetivo": resultado.objective_value,
            "total_horas": resultado.details.get("total_horas"),
        }
    )

    return {
        "exito": True,
        "mensaje": resultado.message,
        "estado": resultado.status,
        "dataframe": resultado.assignment_df,
        "resumen": resumen,
        "detalles": resultado.details,
    }


def comparar_escenarios_restriccion(
    num_enfermeras: int,
    num_turnos: int,
) -> Tuple[Dict[str, object], Dict[str, object], Dict[str, object]]:
    """
    Ejecuta dos escenarios:
        A) Sin restricción mínima de turno
        B) Con restricción activa
    Retorna (escenario_A, escenario_B, comparacion).
    """
    escenario_a = resolver_modelo_enfermeras(
        num_enfermeras=num_enfermeras,
        num_turnos=num_turnos,
        usar_restriccion_min_turno=False,
    )
    escenario_b = resolver_modelo_enfermeras(
        num_enfermeras=num_enfermeras,
        num_turnos=num_turnos,
        usar_restriccion_min_turno=True,
    )

    comparacion: Dict[str, object] = {}
    if escenario_a["exito"] and escenario_b["exito"]:
        resumen_a = escenario_a["resumen"]
        resumen_b = escenario_b["resumen"]
        comparacion = {
            "delta_asignaciones": resumen_b["total_asignaciones"] - resumen_a["total_asignaciones"],
            "delta_enfermeras_sin_turnos": resumen_b["enfermeras_sin_turnos"] - resumen_a["enfermeras_sin_turnos"],
            "delta_promedio_turnos": resumen_b["promedio_turnos_por_enfermera"] - resumen_a["promedio_turnos_por_enfermera"],
            "cobertura_por_turno": pd.DataFrame(
                {
                    "Turno": resumen_a["cobertura_por_turno"].index,
                    "Sin restricción": resumen_a["cobertura_por_turno"].values,
                    "Con restricción": resumen_b["cobertura_por_turno"].values,
                }
            ),
        }

    return escenario_a, escenario_b, comparacion
