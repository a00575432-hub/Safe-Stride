"""Carga de datos base con la biblioteca estándar csv."""
from pathlib import Path
import csv


def cargar_csv(ruta: str | Path) -> list[dict]:
    ruta = Path(ruta)
    with ruta.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


CAMPOS_REPORTE = ["zona", "tipo", "fecha", "hora", "calificacion", "video"]


def cargar_reportes(ruta: str | Path) -> list[dict]:
    """Carga data/reportes.csv; si el archivo aún no existe devuelve una lista vacía."""
    ruta = Path(ruta)
    if not ruta.exists():
        return []
    return cargar_csv(ruta)


def guardar_reporte(ruta: str | Path, reporte: dict) -> None:
    """Agrega un reporte al final del CSV (crea el archivo con encabezado si hace falta)."""
    ruta = Path(ruta)
    nuevo = not ruta.exists() or ruta.stat().st_size == 0
    with ruta.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_REPORTE)
        if nuevo:
            w.writeheader()
        w.writerow({c: reporte.get(c, "") for c in CAMPOS_REPORTE})
