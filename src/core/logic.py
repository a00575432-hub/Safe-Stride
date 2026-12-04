"""Lógica base del proyecto TC1038.

Personaliza estas funciones para que representen las reglas de negocio de tu solución.
"""

def clasificar_riesgo(flujo: int, velocidad_promedio: float, incidentes: int) -> str:
    """Clasifica un registro de movilidad con reglas simples editables por el equipo."""
    if incidentes > 0:
        return "ALTO"
    if flujo >= 60 and velocidad_promedio < 35:
        return "MEDIO"
    return "BAJO"


def promedio(valores: list[float]) -> float:
    """Calcula el promedio sin depender de pandas; sirve para practicar fundamentos."""
    if not valores:
        return 0.0
    acumulado = 0.0
    for valor in valores:
        acumulado += valor
    return acumulado / len(valores)


def resumir_registros(registros: list[dict]) -> dict:
    """Ejemplo de procesamiento que el equipo debe comprender y adaptar."""
    flujos = []
    velocidades = []
    incidentes = 0
    for r in registros:
        flujos.append(int(r["flujo"]))
        velocidades.append(float(r["velocidad_promedio"]))
        incidentes += int(r["incidentes"])
    return {
        "flujo_promedio": round(promedio(flujos), 2),
        "velocidad_promedio": round(promedio(velocidades), 2),
        "incidentes": incidentes,
    }


# ---------------------------------------------------------------------------
# SafeStride: reportes de riesgo (formulario, tabla y dashboard)
# ---------------------------------------------------------------------------
from collections import Counter
from datetime import datetime, timedelta

TIPOS_RIESGO = ["Casi accidente", "Auto que no respeta el paso", "Cruce sin semáforo", "Banqueta dañada"]

# Reportes necesarios para considerar una zona de riesgo alto / medio (editable por el equipo)
UMBRAL_ALTO = 9
UMBRAL_MEDIO = 5


def validar_reporte(zona: str, tipo: str, fecha: str, hora, calificacion) -> tuple[str, int, int]:
    """Valida los campos del formulario.

    Devuelve (fecha_normalizada, hora, calificacion) o lanza ValueError con el mensaje a mostrar.
    """
    if not zona.strip():
        raise ValueError("La zona o colonia no puede estar vacía.")
    if not tipo.strip():
        raise ValueError("Selecciona un tipo de riesgo.")
    try:
        fecha_dt = datetime.strptime(fecha.strip(), "%d/%m/%Y")
    except ValueError:
        raise ValueError("La fecha debe tener el formato dd/mm/aaaa.")
    try:
        hora_n = int(str(hora).strip())
    except ValueError:
        raise ValueError("La hora debe ser un número entero de 0 a 23.")
    if not 0 <= hora_n <= 23:
        raise ValueError("La hora debe estar entre 0 y 23.")
    try:
        cal_n = int(calificacion)
    except (TypeError, ValueError):
        raise ValueError("La calificación debe ser un número de 1 a 5.")
    if not 1 <= cal_n <= 5:
        raise ValueError("La calificación debe estar entre 1 y 5.")
    return fecha_dt.strftime("%d/%m/%Y"), hora_n, cal_n


def nivel_riesgo_zona(total_reportes: int) -> str:
    """Nivel de riesgo de una zona según su número de reportes: 'Alto', 'Medio' o 'Bajo'."""
    if total_reportes >= UMBRAL_ALTO:
        return "Alto"
    if total_reportes >= UMBRAL_MEDIO:
        return "Medio"
    return "Bajo"


def _fecha(r: dict) -> datetime:
    try:
        return datetime.strptime(r["fecha"], "%d/%m/%Y")
    except (KeyError, ValueError):
        return datetime.min


def ordenar_reportes(reportes: list[dict]) -> list[dict]:
    """Más recientes primero (fecha y luego hora)."""
    return sorted(reportes, key=lambda r: (_fecha(r), int(r.get("hora") or 0)), reverse=True)


def reportes_por_zona(reportes: list[dict]) -> list[tuple[str, int]]:
    """[(zona, total)] ordenado de mayor a menor."""
    return Counter(r["zona"] for r in reportes).most_common()


def reportes_por_hora(reportes: list[dict]) -> dict[int, int]:
    """{hora: total} solo para las horas que tienen reportes."""
    return dict(Counter(int(r["hora"]) for r in reportes))


def franjas_mayor_riesgo(reportes: list[dict], zona: str | None = None, n: int = 3) -> list[tuple[int, int]]:
    """Las n horas con más reportes como [(hora, total)], opcionalmente solo de una zona."""
    if zona:
        reportes = [r for r in reportes if r["zona"] == zona]
    return Counter(int(r["hora"]) for r in reportes).most_common(n)


def reportes_recientes(reportes: list[dict], dias: int = 30) -> int:
    """Reportes dentro de los últimos `dias` días contados desde el reporte más reciente."""
    fechas = [_fecha(r) for r in reportes if _fecha(r) != datetime.min]
    if not fechas:
        return 0
    limite = max(fechas) - timedelta(days=dias)
    return sum(1 for f in fechas if f > limite)


def resumen_zona(reportes: list[dict], zona: str) -> dict:
    """Total de reportes, calificación promedio y nivel de una zona (sin distinguir mayúsculas)."""
    de_zona = [r for r in reportes if r["zona"].strip().lower() == zona.strip().lower()]
    total = len(de_zona)
    prom = round(promedio([int(r["calificacion"]) for r in de_zona]), 1)
    return {"total": total, "promedio": prom, "nivel": nivel_riesgo_zona(total) if total else "Sin datos"}
