"""Estilo compartido de SafeStride: colores, fuentes y componentes reutilizables.

Todas las ventanas usan estas funciones para verse igual que el diseño propuesto
(encabezado azul, tarjetas blancas, botones azules y barra de navegación inferior).
"""
import tkinter as tk
from tkinter import ttk

AZUL_OSCURO = "#102653"
AZUL = "#0E9F75"
AZUL_CLARO = "#E7F8F1"
AZUL_BARRA = "#35D978"
FONDO = "#F3F4FA"
BLANCO = "#FFFFFF"
BORDE = "#D4E5DF"
TEXTO = "#111827"
GRIS = "#64748B"
GRIS_PISTA = "#E5E7EB"
ROJO = "#DC2626"
ROJO_CLARO = "#FEE2E2"
AMBAR = "#F59E0B"
AMBAR_CLARO = "#FEF3C7"
AMBAR_TEXTO = "#B45309"
VERDE = "#16B968"
VERDE_CLARO = "#DDF8E9"
NARANJA = "#F5A000"

FUENTE = "Segoe UI"  # Tipografía sans serif moderna; alternativa nativa en Windows
ANCHO_VENTANA = 410
ALTO_VENTANA = 780

# Colores por nivel de riesgo: (color fuerte, color claro, texto del badge)
NIVELES = {
    "Alto": (ROJO, ROJO_CLARO, ROJO),
    "Medio": (AMBAR, AMBAR_CLARO, AMBAR_TEXTO),
    "Bajo": (VERDE, VERDE_CLARO, VERDE),
}


def color_calificacion(cal: int) -> tuple[str, str]:
    """(texto, fondo) de la pastilla de calificación: 1-2 rojo, 3 ámbar, 4-5 verde."""
    if cal <= 2:
        return ROJO, ROJO_CLARO
    if cal == 3:
        return AMBAR_TEXTO, AMBAR_CLARO
    return VERDE, VERDE_CLARO


def f(tam=10, negrita=False):
    return (FUENTE, tam, "bold") if negrita else (FUENTE, tam)


# ---------------------------------------------------------------------------
# Ventana base: encabezado + cuerpo con scroll + barra de navegación
# ---------------------------------------------------------------------------
def crear_ventana(parent, titulo, activa, header=None):
    """Crea un Toplevel con el estilo SafeStride y devuelve (win, body).

    header: (titulo, subtitulo) para el encabezado azul fijo, o None (la ventana de inicio
            dibuja su propio encabezado dentro del cuerpo).
    activa: clave de la pestaña resaltada en la barra inferior.
    """
    win = getattr(parent, "_app_win", None)
    if win is not None and win.winfo_exists():
        geom_actual= win.geometry()
        for w in win.winfo_children():
            w.destroy()
    else:
        win = tk.Toplevel(parent)
        parent._app_win = win
        geom_actual=f"{ANCHO_VENTANA}x{ALTO_VENTANA}"

    win.title("SafeStride")
    win.geometry(geom_actual)
    win.minsize(350, 500)
    win.configure(bg=FONDO)
    win.protocol("WM_DELETE_WINDOW", parent.destroy)
    try:
        icon_path = __import__("pathlib").Path(__file__).resolve().parents[2] / "assets" / "safestride_icon.png"
        icon_img = tk.PhotoImage(file=str(icon_path))
        win.iconphoto(True, icon_img)
        win._safestride_icon = icon_img
    except (tk.TclError, OSError):
        pass
    _estilos(win)

    _barra_navegacion(win, parent, activa).pack(side="bottom", fill="x")

    if header:
        enc = tk.Frame(win, bg=AZUL_OSCURO)
        enc.pack(side="top", fill="x")
        tk.Label(enc, text=header[0], font=f(20, True), bg=AZUL_OSCURO, fg=BLANCO).pack(anchor="w", padx=18, pady=(14, 0))
        tk.Label(enc, text=header[1], font=f(10), bg=AZUL_OSCURO, fg="#C7D2FE").pack(anchor="w", padx=18, pady=(0, 14))

    body = _zona_scroll(win)
    return win, body


def _estilos(win):
    st = ttk.Style(win)
    try:
        st.theme_use("clam")
    except tk.TclError:
        pass
    st.configure(".", font=f(10))
    st.configure("TButton", font=f(10, True), padding=8)
    st.configure("TLabel", font=f(10))
    st.configure("SS.TCombobox", fieldbackground=BLANCO, background=BLANCO, bordercolor=BORDE,
                 lightcolor=BORDE, darkcolor=BORDE, arrowcolor=GRIS, padding=6)
    st.map("SS.TCombobox", fieldbackground=[("readonly", BLANCO)], selectbackground=[("readonly", BLANCO)],
           selectforeground=[("readonly", TEXTO)])
    win.option_add("*TCombobox*Listbox.font", f(10))


def _zona_scroll(win):
    cont = tk.Frame(win, bg=FONDO)
    cont.pack(side="top", fill="both", expand=True)
    canvas = tk.Canvas(cont, bg=FONDO, highlightthickness=0)
    sb = ttk.Scrollbar(cont, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    body = tk.Frame(canvas, bg=FONDO)
    ventana = canvas.create_window((0, 0), window=body, anchor="nw")

    body.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(ventana, width=e.width))

    def rueda(e):
        if body.winfo_reqheight() > canvas.winfo_height():
            if getattr(e, "num", None) == 4:
             paso = -3
        elif getattr(e, "num", None) == 5:
            paso = 3
        else:
            if e.delta == 0:
                return
            direccion = -1 if e.delta > 0 else 1
            magnitud = max(2, int(abs(e.delta) / 40))
            paso = direccion * magnitud
        canvas.yview_scroll(paso, "units")

    def _activar_rueda(_=None):
        canvas.bind_all("<MouseWheel>", rueda)
        canvas.bind_all("<Button-4>", rueda)
        canvas.bind_all("<Button-5>", rueda)

    def _desactivar_rueda(_=None):
        canvas.unbind_all("<MouseWheel>")
        canvas.unbind_all("<Button-4>")
        canvas.unbind_all("<Button-5>")

    canvas.bind("<Enter>", _activar_rueda)
    canvas.bind("<Leave>", _desactivar_rueda)
    body.bind("<Destroy>", _desactivar_rueda, add="+")
    return body


# ---------------------------------------------------------------------------
# Navegación inferior
# ---------------------------------------------------------------------------
PESTANAS = [
    ("inicio", "Inicio", "⌂"),
    ("reportar", "Reportar", "⊕"),
    ("tabla", "Tabla", "▦"),
    ("dashboard", "Dashboard", "▟"),
    ("datos", "Datos", "◎"),
]


def ir_a(win, parent, clave):
    """Cierra la ventana actual y abre la ventana indicada."""
    # Importaciones dentro de la función para evitar importaciones circulares
    from src.app.win_home import open_win_home
    from src.app.win_form import open_win_form
    from src.app.win_table import open_win_table
    from src.app.win_dashboard import open_win_dashboard
    from src.app.win_external import open_win_external
    destinos = {
        "inicio": open_win_home, "reportar": open_win_form, "tabla": open_win_table,
        "dashboard": open_win_dashboard, "datos": open_win_external,
    }
    destinos[clave](parent)


def _barra_navegacion(win, parent, activa):
    barra = tk.Frame(win, bg=BLANCO, highlightbackground=BORDE, highlightthickness=1)
    for clave, texto, icono in PESTANAS:
        es_activa = clave == activa
        color = AZUL if es_activa else GRIS
        celda = tk.Frame(barra, bg=BLANCO, cursor="" if es_activa else "hand2")
        celda.pack(side="left", expand=True, fill="x", pady=6)
        pill = tk.Label(celda, text=icono, font=f(16), fg=color, bg=AZUL_CLARO if es_activa else BLANCO, padx=14)
        pill.pack()
        txt = tk.Label(celda, text=texto, font=f(9), fg=color, bg=BLANCO)
        txt.pack()
        if not es_activa:
            for w in (celda, pill, txt):
                w.bind("<Button-1>", lambda e, c=clave: ir_a(win, parent, c))
    return barra


# ---------------------------------------------------------------------------
# Componentes
# ---------------------------------------------------------------------------
def tarjeta(parent, bg=BLANCO, borde=BORDE, **kw):
    return tk.Frame(parent, bg=bg, highlightbackground=borde, highlightthickness=1, **kw)


def chip(parent, texto, fg, bg, borde=None, tam=9):
    """Etiqueta tipo pastilla (ej. 'EL PROBLEMA')."""
    return tk.Label(parent, text=texto, font=f(tam, True), fg=fg, bg=bg, padx=10, pady=3,
                    highlightbackground=borde or bg, highlightthickness=1)


def boton(parent, texto, comando, estilo="primario"):
    """Botón de ancho completo hecho con Label para que se vea igual en Windows y Mac."""
    if estilo == "primario":
        normal, hover, fg, borde = AZUL, "#2F4BC0", BLANCO, AZUL
    else:
        normal, hover, fg, borde = BLANCO, AZUL_CLARO, AZUL, AZUL
    b = tk.Label(parent, text=texto, font=f(12, True), bg=normal, fg=fg, cursor="hand2",
                 pady=11, highlightbackground=borde, highlightthickness=2)
    b.bind("<Button-1>", lambda e: comando())
    b.bind("<Enter>", lambda e: b.configure(bg=hover))
    b.bind("<Leave>", lambda e: b.configure(bg=normal))
    return b


def entrada(parent, **kw):
    kw.setdefault("fg", TEXTO)
    return tk.Entry(parent, font=f(11), relief="flat", bg=BLANCO, insertbackground=TEXTO,
                    highlightbackground=BORDE, highlightcolor=AZUL, highlightthickness=1, **kw)


def pie(parent, texto):
    tk.Label(parent, text=texto, font=f(9), fg="#9CA3AF", bg=FONDO).pack(pady=(18, 14))


def barras_horizontales(parent, filas, ancho=340, bg=BLANCO):
    """Barras horizontales con esquinas redondeadas.

    filas: lista de dicts {"rotulo", "valor", "color", "badge": (texto, fondo, color) o None}
    """
    alto_fila = 34
    c = tk.Canvas(parent, width=ancho, height=alto_fila * len(filas) + 4, bg=bg, highlightthickness=0)
    maximo = max((r["valor"] for r in filas), default=1) or 1
    hay_badge = any(r.get("badge") for r in filas)
    x0 = 100
    x1 = ancho - (110 if hay_badge else 40)
    for i, r in enumerate(filas):
        y = alto_fila * i + alto_fila // 2 + 2
        c.create_text(0, y, text=r["rotulo"], anchor="w", font=f(11), fill=TEXTO)
        c.create_line(x0 + 5, y, x1 - 5, y, width=12, capstyle="round", fill="#F0F1F5")
        fin = x0 + 5 + (x1 - x0 - 10) * r["valor"] / maximo
        c.create_line(x0 + 5, y, fin, y, width=12, capstyle="round", fill=r["color"])
        c.create_text(x1 + 10, y, text=str(r["valor"]), anchor="w", font=f(11, True), fill=TEXTO)
        if r.get("badge"):
            txt, fondo, fg = r["badge"]
            c.create_rectangle(ancho - 62, y - 12, ancho, y + 12, fill=fondo, outline=fondo)
            c.create_text(ancho - 31, y, text=txt, font=f(9, True), fill=fg)
    return c
