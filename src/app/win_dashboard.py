import tkinter as tk
from tkinter import ttk
from pathlib import Path

from src.app import theme as t
from src.core.data_io import cargar_reportes
from src.core.logic import (franjas_mayor_riesgo, nivel_riesgo_zona, reportes_por_hora,
                            reportes_por_zona, reportes_recientes)

ROOT = Path(__file__).resolve().parents[2]
RUTA_REPORTES = ROOT / "data" / "reportes.csv"


def _kpi(parent, titulo, valor, color):
    c = t.tarjeta(parent)
    tk.Label(c, text=titulo, font=t.f(10), fg=t.GRIS, bg=t.BLANCO).pack(anchor="w", padx=12, pady=(12, 0))
    tk.Label(c, text=str(valor), font=t.f(28, True), fg=color, bg=t.BLANCO).pack(anchor="w", padx=12, pady=(0, 10))
    return c


def _grafica_horas(parent, por_hora, destacadas, ancho=340, alto=200):
    """Barras verticales: en rojo las horas de mayor riesgo, en azul claro las demás."""
    c = tk.Canvas(parent, width=ancho, height=alto, bg=t.BLANCO, highlightthickness=0)
    horas = range(min(por_hora), max(por_hora) + 1) if por_hora else range(6, 20)
    maximo = max(3, -(-max(por_hora.values(), default=3) // 3) * 3)  # múltiplo de 3 hacia arriba
    x0, x1, y_base, y_tope = 28, ancho - 8, alto - 36, 10
    for k in range(0, maximo + 1, maximo // 3):
        y = y_base - (y_base - y_tope) * k / maximo
        c.create_line(x0, y, x1, y, fill="#E5E7EB")
        c.create_text(x0 - 8, y, text=str(k), anchor="e", font=t.f(9), fill=t.GRIS)
    paso = (x1 - x0) / len(horas)
    for i, h in enumerate(horas):
        v = por_hora.get(h, 0)
        xc = x0 + paso * (i + 0.5)
        if v:
            c.create_rectangle(xc - paso * 0.3, y_base - (y_base - y_tope) * v / maximo, xc + paso * 0.3, y_base,
                               fill=t.ROJO if h in destacadas else t.AZUL_BARRA, outline="")
        if h % 2 == 0:
            c.create_text(xc, y_base + 14, text=str(h), font=t.f(9), fill=t.GRIS)
    c.create_text((x0 + x1) / 2, alto - 6, text="hora del día", font=t.f(9), fill=t.GRIS)
    return c


def open_win_dashboard(parent: tk.Tk):
    win, body = t.crear_ventana(parent, "Dashboard base", activa="dashboard",
                                header=("Dashboard", "Indicadores de riesgo · Datos de ejemplo"))
    datos = cargar_reportes(RUTA_REPORTES)
    por_zona = reportes_por_zona(datos)
    niveles = {z: nivel_riesgo_zona(n) for z, n in por_zona}
    por_hora = reportes_por_hora(datos)
    top_global = [h for h, _ in franjas_mayor_riesgo(datos)]

    cont = tk.Frame(body, bg=t.FONDO)
    cont.pack(fill="x", padx=16, pady=12)

    # --- Indicadores --------------------------------------------------------
    fila = tk.Frame(cont, bg=t.FONDO)
    fila.pack(fill="x")
    fila.columnconfigure((0, 1), weight=1, uniform="kpi")
    _kpi(fila, "Reportes del mes", reportes_recientes(datos), t.AZUL).grid(row=0, column=0, sticky="nsew", padx=(0, 6))
    _kpi(fila, "Zonas en riesgo alto", sum(1 for n in niveles.values() if n == "Alto"), t.ROJO).grid(row=0, column=1, sticky="nsew", padx=(6, 0))

    # --- Ranking de zonas ---------------------------------------------------
    rank = t.tarjeta(cont)
    rank.pack(fill="x", pady=12)
    tk.Label(rank, text="Ranking de zonas", font=t.f(13, True), bg=t.BLANCO, fg=t.TEXTO).pack(anchor="w", padx=14, pady=(12, 4))
    filas = [{"rotulo": f"{i}.  {z}", "valor": n, "color": t.NIVELES[niveles[z]][0],
              "badge": (niveles[z], t.NIVELES[niveles[z]][1], t.NIVELES[niveles[z]][2])}
             for i, (z, n) in enumerate(por_zona, start=1)]
    if filas:
        t.barras_horizontales(rank, filas, ancho=340).pack(padx=14, pady=(0, 12))

    # --- Reportes por hora --------------------------------------------------
    horas = t.tarjeta(cont)
    horas.pack(fill="x")
    cab = tk.Frame(horas, bg=t.BLANCO)
    cab.pack(fill="x", padx=14, pady=(12, 4))
    tk.Label(cab, text="Reportes por hora", font=t.f(13, True), bg=t.BLANCO, fg=t.TEXTO).pack(side="left")
    tk.Label(cab, text="Todas las zonas", font=t.f(9), bg=t.BLANCO, fg=t.GRIS).pack(side="right")
    _grafica_horas(horas, por_hora, top_global).pack(padx=14, pady=(0, 10))

    # --- Franjas de mayor riesgo (con filtro de zona) -----------------------
    franjas = t.tarjeta(cont)
    franjas.pack(fill="x", pady=12)
    cab2 = tk.Frame(franjas, bg=t.BLANCO)
    cab2.pack(fill="x", padx=14, pady=(12, 4))
    tk.Label(cab2, text="3 franjas de mayor riesgo", font=t.f(13, True), bg=t.BLANCO, fg=t.TEXTO).pack(side="left")
    cb = ttk.Combobox(cab2, values=["Zona: Todas"] + [f"Zona: {z}" for z, _ in por_zona], state="readonly",
                      width=13, font=t.f(9), style="SS.TCombobox")
    cb.set("Zona: Todas")
    cb.pack(side="right")
    lista = tk.Frame(franjas, bg=t.BLANCO)
    lista.pack(fill="x", padx=14, pady=(4, 12))

    def pintar_franjas(*_):
        for w in lista.winfo_children():
            w.destroy()
        z = cb.get().replace("Zona: ", "")
        top = franjas_mayor_riesgo(datos, None if z == "Todas" else z)
        if not top:
            tk.Label(lista, text="Sin reportes en esta zona.", font=t.f(10), fg=t.GRIS, bg=t.BLANCO).pack(anchor="w", pady=8)
        maximo = top[0][1] if top else 1
        for i, (h, n) in enumerate(top, start=1):
            f_ = tk.Frame(lista, bg=t.BLANCO)
            f_.pack(fill="x", pady=6)
            tk.Label(f_, text=str(i), font=t.f(12, True), fg=t.ROJO, bg=t.ROJO_CLARO, width=3, pady=6).pack(side="left")
            txt = tk.Frame(f_, bg=t.BLANCO)
            txt.pack(side="left", padx=10)
            tk.Label(txt, text=f"{h:02d}:00 – {(h + 1) % 24:02d}:00", font=t.f(13, True), fg=t.TEXTO, bg=t.BLANCO).pack(anchor="w")
            tk.Label(txt, text=f"{n} reportes", font=t.f(10), fg=t.GRIS, bg=t.BLANCO).pack(anchor="w")
            barra = tk.Canvas(f_, width=110, height=14, bg=t.BLANCO, highlightthickness=0)
            barra.pack(side="right")
            barra.create_line(7, 7, 103, 7, width=10, capstyle="round", fill="#F0F1F5")
            barra.create_line(7, 7, 7 + 96 * n / maximo, 7, width=10, capstyle="round", fill=t.ROJO)

    cb.bind("<<ComboboxSelected>>", pintar_franjas)
    pintar_franjas()
    t.pie(cont, "Ventana 4 · Análisis / dashboard")
