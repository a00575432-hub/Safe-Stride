import tkinter as tk
from tkinter import messagebox
from pathlib import Path

from src.app import theme as t
from src.core.data_io import cargar_csv

ROOT = Path(__file__).resolve().parents[2]
RUTA_RESPALDO = ROOT / "data" / "infraestructura_respaldo.csv"

# Valores de ejemplo: en el periodo 3 se reemplazan por la respuesta real de Overpass (requests)
INFRAESTRUCTURA_EJEMPLO = [("312", "Semáforos"), ("540", "Cruces peatonales"), ("86", "Ciclovías")]
ZONAS_EJEMPLO = [("Centro", 1, 1, 1), ("Oriente", 0, 1, 0), ("Norte", 1, 0, 0), ("Poniente", 0, 0, 0), ("Sur", 1, 1, 0)]


def cargar_validacion():
    """Lee data/infraestructura_respaldo.csv; si no existe usa los valores de ejemplo."""
    if RUTA_RESPALDO.exists():
        return [(r["zona"], int(r["semaforo"]), int(r["cruce"]), int(r["ciclovia"])) for r in cargar_csv(RUTA_RESPALDO)]
    return ZONAS_EJEMPLO


def colonia_de_ejemplo(texto: str) -> str:
    """Placeholder de Nominatim: valida 'lat, lon' y devuelve una colonia de ejemplo."""
    try:
        lat, lon = (float(x) for x in texto.split(","))
    except ValueError:
        return "Coordenadas inválidas"
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return "Coordenadas inválidas"
    return "Centro"


def _titulo(parent, texto, sub=None):
    tk.Label(parent, text=texto, font=t.f(13, True), bg=t.BLANCO, fg=t.TEXTO).pack(anchor="w")
    if sub:
        tk.Label(parent, text=sub, font=t.f(10), bg=t.BLANCO, fg=t.GRIS).pack(anchor="w", pady=(2, 8))


def _switch(parent, valor: tk.BooleanVar):
    c = tk.Canvas(parent, width=54, height=30, bg=t.BLANCO, highlightthickness=0, cursor="hand2")

    def dibujar():
        c.delete("all")
        c.create_line(15, 15, 39, 15, width=28, capstyle="round", fill=t.AZUL if valor.get() else "#D1D5DB")
        x = 39 if valor.get() else 15
        c.create_oval(x - 11, 4, x + 11, 26, fill=t.BLANCO, outline="")

    c.bind("<Button-1>", lambda e: (valor.set(not valor.get()), dibujar()))
    dibujar()
    return c


def open_win_external(parent: tk.Tk):
    win, body = t.crear_ventana(parent, "Datos externos / API", activa="datos",
                                header=("Datos externos", "OpenStreetMap · Overpass y Nominatim"))
    cont = tk.Frame(body, bg=t.FONDO)
    cont.pack(fill="x", padx=16, pady=12)

    # --- Overpass -----------------------------------------------------------
    ov = t.tarjeta(cont)
    ov.pack(fill="x")
    ov_in = tk.Frame(ov, bg=t.BLANCO)
    ov_in.pack(fill="x", padx=14, pady=12)
    cab = tk.Frame(ov_in, bg=t.BLANCO)
    cab.pack(fill="x")
    tk.Label(cab, text="Overpass API", font=t.f(13, True), bg=t.BLANCO, fg=t.TEXTO).pack(side="left")
    tk.Label(cab, text="● Conectado", font=t.f(10, True), fg=t.VERDE, bg=t.VERDE_CLARO, padx=10, pady=3).pack(side="right")
    tk.Label(ov_in, text="Infraestructura vial de León", font=t.f(10), bg=t.BLANCO, fg=t.GRIS).pack(anchor="w", pady=(2, 8))
    tiles = tk.Frame(ov_in, bg=t.BLANCO)
    tiles.pack(fill="x")
    tiles.columnconfigure((0, 1, 2), weight=1, uniform="t")
    for i, (num, nombre) in enumerate(INFRAESTRUCTURA_EJEMPLO):
        tile = tk.Frame(tiles, bg=t.AZUL_CLARO)
        tile.grid(row=0, column=i, sticky="nsew", padx=3)
        tk.Label(tile, text=num, font=t.f(20, True), fg=t.AZUL, bg=t.AZUL_CLARO).pack(anchor="w", padx=10, pady=(8, 0))
        tk.Label(tile, text=nombre, font=t.f(9), fg=t.GRIS, bg=t.AZUL_CLARO, wraplength=80, justify="left").pack(anchor="w", padx=10, pady=(0, 8))
    tk.Label(ov_in, text="Valores de ejemplo", font=t.f(9), bg=t.BLANCO, fg=t.GRIS).pack(anchor="w", pady=(6, 8))

    def consultar():
        messagebox.showinfo("Overpass", "Por ahora se muestran valores de ejemplo.\n"
                            "En el periodo 3 aquí se hará la consulta real a Overpass.", parent=win)

    t.boton(ov_in, "Consultar infraestructura", consultar).pack(fill="x")

    # --- Nominatim ----------------------------------------------------------
    nom = t.tarjeta(cont)
    nom.pack(fill="x", pady=12)
    nom_in = tk.Frame(nom, bg=t.BLANCO)
    nom_in.pack(fill="x", padx=14, pady=12)
    _titulo(nom_in, "Nominatim API", "Coordenadas → nombre de colonia")
    coords = t.entrada(nom_in)
    coords.insert(0, "21.1221, -101.6826")
    coords.pack(fill="x", ipady=8)
    tk.Label(nom_in, text="▼", font=t.f(12), fg=t.AZUL, bg=t.BLANCO).pack(pady=2)
    res = tk.Frame(nom_in, bg=t.AZUL_CLARO)
    res.pack(fill="x")
    tk.Label(res, text="Colonia detectada:", font=t.f(10), fg=t.GRIS, bg=t.AZUL_CLARO).pack(side="left", padx=12, pady=10)
    colonia = tk.Label(res, font=t.f(12, True), fg=t.AZUL, bg=t.AZUL_CLARO)
    colonia.pack(side="right", padx=12)

    def detectar(_=None):
        colonia.configure(text=colonia_de_ejemplo(coords.get()))

    coords.bind("<Return>", detectar)
    coords.bind("<FocusOut>", detectar)
    detectar()

    # --- Respaldo sin conexión ---------------------------------------------
    resp = t.tarjeta(cont)
    resp.pack(fill="x")
    resp_in = tk.Frame(resp, bg=t.BLANCO)
    resp_in.pack(fill="x", padx=14, pady=12)
    izq = tk.Frame(resp_in, bg=t.BLANCO)
    izq.pack(side="left")
    _titulo(izq, "Respaldo sin conexión", "Usar CSV local si las APIs no responden")
    tk.Label(izq, text="infraestructura_respaldo.csv", font=t.f(10), fg=t.AZUL, bg=t.BLANCO).pack(anchor="w")
    _switch(resp_in, tk.BooleanVar(value=True)).pack(side="right", anchor="n")

    # --- Validación de zonas -----------------------------------------------
    val = t.tarjeta(cont)
    val.pack(fill="x", pady=12)
    val_in = tk.Frame(val, bg=t.BLANCO)
    val_in.pack(fill="x", padx=14, pady=12)
    _titulo(val_in, "Validación de zonas")
    anchos = [100, 90, 80, 80]

    def celda(fila, ancho, alto, bg):
        c = tk.Frame(fila, width=ancho, height=alto, bg=bg)
        c.pack_propagate(False)
        c.pack(side="left")
        return c

    enc = tk.Frame(val_in, bg=t.AZUL)
    enc.pack(fill="x")
    for nombre, a in zip(["Zona", "Semáforo", "Cruce", "Ciclovía"], anchos):
        tk.Label(celda(enc, a, 34, t.AZUL), text=nombre, font=t.f(10, True), fg=t.BLANCO, bg=t.AZUL).pack(expand=True)
    for zona, *flags in cargar_validacion():
        fila = tk.Frame(val_in, bg=t.BLANCO)
        fila.pack(fill="x")
        tk.Label(celda(fila, anchos[0], 34, t.BLANCO), text=zona, font=t.f(11, True), bg=t.BLANCO, fg=t.TEXTO).pack(expand=True)
        for ok, a in zip(flags, anchos[1:]):
            tk.Label(celda(fila, a, 34, t.BLANCO), text="✓" if ok else "✕", font=t.f(13, True),
                     fg=t.VERDE if ok else t.ROJO, bg=t.BLANCO).pack(expand=True)
        tk.Frame(val_in, bg="#E5E7EB", height=1).pack(fill="x")

    tk.Label(cont, text="Datos abiertos de INEGI o del municipio: opcional (cargar CSV)", font=t.f(9),
             fg=t.GRIS, bg=t.FONDO, wraplength=360).pack(pady=(4, 0))
    t.pie(cont, "Ventana 5 · Datos externos / API")
