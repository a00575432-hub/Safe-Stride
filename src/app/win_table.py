import tkinter as tk
from tkinter import ttk
from pathlib import Path

from src.app import theme as t
from src.core.data_io import cargar_reportes
from src.core.logic import TIPOS_RIESGO, nivel_riesgo_zona, ordenar_reportes, reportes_por_zona

ROOT = Path(__file__).resolve().parents[2]
RUTA_REPORTES = ROOT / "data" / "reportes.csv"

# (encabezado, ancho en píxeles)
COLUMNAS = [("Zona", 82), ("Tipo de riesgo", 148), ("Fecha", 52), ("Hora", 40), ("Cal.", 58)]
ALTO_FILA = 46


def _celda(fila, ancho, alto, bg):
    c = tk.Frame(fila, width=ancho, height=alto, bg=bg)
    c.pack_propagate(False)
    c.pack(side="left")
    return c


def open_win_table(parent: tk.Tk):
    win, body = t.crear_ventana(parent, "Datos de movilidad", activa="tabla",
                                header=("Reportes", "reportes.csv · Datos de ejemplo"))
    todos = ordenar_reportes(cargar_reportes(RUTA_REPORTES))
    conteo_global = dict(reportes_por_zona(todos))
    zonas = list(conteo_global)
    tipos = list(dict.fromkeys(TIPOS_RIESGO + [r["tipo"] for r in todos]))

    cont = tk.Frame(body, bg=t.FONDO)
    cont.pack(fill="x", padx=16, pady=12)

    # --- Filtros ------------------------------------------------------------
    filtros = tk.Frame(cont, bg=t.FONDO)
    filtros.pack(fill="x")
    cb_zona = ttk.Combobox(filtros, values=["Zona: Todas"] + [f"Zona: {z}" for z in zonas], state="readonly",
                           width=14, font=t.f(10), style="SS.TCombobox")
    cb_tipo = ttk.Combobox(filtros, values=["Tipo: Todos"] + [f"Tipo: {x}" for x in tipos], state="readonly",
                           width=14, font=t.f(10), style="SS.TCombobox")
    cb_zona.set("Zona: Todas"); cb_tipo.set("Tipo: Todos")
    cb_zona.pack(side="left"); cb_tipo.pack(side="left", padx=8)
    lbl_total = tk.Label(filtros, font=t.f(11, True), fg=t.AZUL, bg=t.FONDO)
    lbl_total.pack(side="right")

    # --- Tabla --------------------------------------------------------------
    tabla = tk.Frame(cont, bg=t.FONDO)
    tabla.pack(fill="x", pady=12)

    # --- Reportes por zona --------------------------------------------------
    card = t.tarjeta(cont)
    card.pack(fill="x")
    tk.Label(card, text="Reportes por zona", font=t.f(13, True), bg=t.BLANCO, fg=t.TEXTO).pack(anchor="w", padx=14, pady=(12, 4))
    zona_graf = tk.Frame(card, bg=t.BLANCO)
    zona_graf.pack(padx=14, pady=(0, 12))

    def filtrar():
        z = cb_zona.get().replace("Zona: ", "")
        x = cb_tipo.get().replace("Tipo: ", "")
        return [r for r in todos
                if z in ("Todas", r["zona"]) and x in ("Todos", r["tipo"])]

    def pintar(*_):
        datos = filtrar()
        lbl_total.configure(text=f"{len(datos)} reportes")

        for w in tabla.winfo_children():
            w.destroy()
        enc = tk.Frame(tabla, bg=t.AZUL)
        enc.pack(fill="x")
        for nombre, ancho in COLUMNAS:
            c = _celda(enc, ancho, 38, t.AZUL)
            tk.Label(c, text=nombre, font=t.f(10, True), fg=t.BLANCO, bg=t.AZUL).pack(anchor="w", padx=8, expand=True, fill="y")
        for i, r in enumerate(datos):
            bg = t.BLANCO if i % 2 == 0 else "#F8F9FC"
            fila = tk.Frame(tabla, bg=bg)
            fila.pack(fill="x")
            cal = int(r["calificacion"])
            fg_cal, bg_cal = t.color_calificacion(cal)
            valores = [r["zona"], r["tipo"], r["fecha"][:5], r["hora"], None]
            for (nombre, ancho), v in zip(COLUMNAS, valores):
                c = _celda(fila, ancho, ALTO_FILA, bg)
                if v is None:
                    tk.Label(c, text=f"{cal} / 5", font=t.f(10, True), fg=fg_cal, bg=bg_cal, padx=8, pady=3).pack(anchor="w", padx=4, expand=True)
                else:
                    tk.Label(c, text=v, font=t.f(10, nombre == "Zona"), fg=t.TEXTO, bg=bg, wraplength=ancho - 12,
                             justify="left").pack(anchor="w", padx=8, expand=True)
        if not datos:
            tk.Label(tabla, text="No hay reportes con ese filtro.", font=t.f(10), fg=t.GRIS, bg=t.BLANCO, pady=20).pack(fill="x")

        for w in zona_graf.winfo_children():
            w.destroy()
        filas = []
        for z, n in reportes_por_zona(datos):
            fuerte = t.NIVELES[nivel_riesgo_zona(conteo_global[z])][0]
            filas.append({"rotulo": z, "valor": n, "color": fuerte})
        if filas:
            t.barras_horizontales(zona_graf, filas, ancho=340).pack()

    cb_zona.bind("<<ComboboxSelected>>", pintar)
    cb_tipo.bind("<<ComboboxSelected>>", pintar)
    pintar()
    t.pie(cont, "Ventana 3 · Datos / tabla CSV")
