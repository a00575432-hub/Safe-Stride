import tkinter as tk
from tkinter import messagebox

from src.app import theme as t


def _logo(parent):
    from pathlib import Path
    from PIL import Image, ImageDraw, ImageTk

    ruta = Path(__file__).resolve().parents[2] / "assets" / "safestride_icon.png"
    ancho_final = 128

    base = Image.open(ruta).convert("RGBA")
    alto_final = max(1, int(base.height * (ancho_final / base.width)))

    # Escalar a 4x para que el recorte redondeado y el reescalado queden nítidos
    escala = 4
    img_alta = base.resize(
        (ancho_final * escala, alto_final * escala),
        Image.Resampling.LANCZOS,
    )

    mascara = Image.new("L", img_alta.size, 0)
    dibujo = ImageDraw.Draw(mascara)
    radio = int(min(img_alta.size) * 0.22)
    dibujo.rounded_rectangle(
        [(0, 0), (img_alta.width - 1, img_alta.height - 1)],
        radius=radio,
        fill=255,
    )

    img_alta.putalpha(mascara)
    img_final = img_alta.resize((ancho_final, alto_final), Image.Resampling.LANCZOS)

    foto = ImageTk.PhotoImage(img_final)
    etiqueta = tk.Label(parent, image=foto, bg=t.AZUL_OSCURO, bd=0, highlightthickness=0)
    etiqueta.image = foto
    return etiqueta

def open_win_home(parent: tk.Tk):
    win, body = t.crear_ventana(parent, "SafeStride | Inicio", activa="inicio")

    # --- Encabezado ---------------------------------------------------------
    hero = tk.Frame(body, bg=t.AZUL_OSCURO)
    hero.pack(fill="x")
    _logo(hero).pack(pady=(22, 8))
    marca = tk.Frame(hero, bg=t.AZUL_OSCURO)
    marca.pack()
    tk.Label(marca, text="Safe", font=t.f(29, True), bg=t.AZUL_OSCURO, fg=t.BLANCO).pack(side="left")
    tk.Label(marca, text="Stride", font=t.f(29, True), bg=t.AZUL_OSCURO, fg="#35D978").pack(side="left")
    tk.Frame(hero, bg="#F5A000", height=4, width=92).pack(pady=(8, 10))
    tk.Label(hero, text="Tu ruta más segura en León", font=t.f(12), bg=t.AZUL_OSCURO, fg="#E5EEFF").pack(pady=(0, 10))
    tk.Label(hero, text="Comunidad digital donde peatones, ciclistas y usuarios de monopatín eléctrico reportan riesgos y califican rutas.",
             font=t.f(10), bg=t.AZUL_OSCURO, fg=t.BLANCO, wraplength=350, justify="center").pack(padx=20, pady=(0, 22))

    cont = tk.Frame(body, bg=t.FONDO)
    cont.pack(fill="x", padx=16, pady=14)

    # --- El problema --------------------------------------------------------
    prob = t.tarjeta(cont)
    prob.pack(fill="x")
    t.chip(prob, "EL PROBLEMA", t.ROJO, t.ROJO_CLARO).pack(anchor="w", padx=12, pady=(12, 6))
    tk.Label(prob, text="Quienes se mueven por León sin auto circulan por calles sin infraestructura segura y no saben qué zonas son más peligrosas.",
             font=t.f(10), bg=t.BLANCO, fg=t.TEXTO, wraplength=330, justify="left").pack(anchor="w", padx=12, pady=(0, 12))

    # --- Datos clave --------------------------------------------------------
    fila = tk.Frame(cont, bg=t.FONDO)
    fila.pack(fill="x", pady=10)
    fila.columnconfigure((0, 1), weight=1, uniform="stats")
    for col, (cifra, texto) in enumerate([
        ("776", "peatones fallecidos en siniestros urbanos en 2025 (INEGI)"),
        ("127", "ciclistas fallecidos en siniestros urbanos en 2025 (INEGI)"),
    ]):
        card = t.tarjeta(fila)
        card.grid(row=0, column=col, sticky="nsew", padx=(0, 6) if col == 0 else (6, 0))
        tk.Label(card, text=cifra, font=t.f(24, True), bg=t.BLANCO, fg=t.ROJO).pack(anchor="w", padx=12, pady=(10, 0))
        tk.Label(card, text=texto, font=t.f(9), bg=t.BLANCO, fg=t.GRIS, wraplength=140, justify="left").pack(anchor="w", padx=12, pady=(0, 12))

    # --- Propuesta ----------------------------------------------------------
    prop = t.tarjeta(cont, bg=t.AZUL_CLARO, borde="#C7D2FE")
    prop.pack(fill="x")
    t.chip(prop, "NUESTRA PROPUESTA", t.AZUL, t.BLANCO).pack(anchor="w", padx=12, pady=(12, 4))
    tk.Label(prop, text="No la más rápida.", font=t.f(17, True), bg=t.AZUL_CLARO, fg=t.AZUL_OSCURO).pack(anchor="w", padx=12)
    tk.Label(prop, text="La más segura.", font=t.f(17, True), bg=t.AZUL_CLARO, fg=t.AZUL).pack(anchor="w", padx=12)
    tk.Label(prop, text="Google Maps busca la ruta más veloz. SafeStride usa reportes reales de la comunidad para recomendar la más segura.",
             font=t.f(10), bg=t.AZUL_CLARO, fg=t.TEXTO, wraplength=330, justify="left").pack(anchor="w", padx=12, pady=(6, 12))

    # --- Funciones ----------------------------------------------------------
    chips = tk.Frame(cont, bg=t.FONDO)
    chips.pack(fill="x", pady=14)
    for txt in ("Reporta riesgos", "Califica rutas", "Recibe alertas"):
        tk.Label(chips, text=txt, font=t.f(10, True), fg=t.AZUL_OSCURO, bg=t.BLANCO, padx=10, pady=5,
                 highlightbackground="#C7D2FE", highlightthickness=1).pack(side="left", padx=(0, 8))

    # --- Botones + panel expandible "¿Por qué importa?" ------------------
    panel_info = t.tarjeta(cont, bg=t.BLANCO, borde="#C7D2FE")
    texto_info = (
        "Más de la mitad de las muertes viales son de usuarios vulnerables (OMS), "
        "y en 2025 fallecieron 776 peatones y 127 ciclistas en siniestros urbanos "
        "en ciudades de México (INEGI).\n\n"
        "SafeStride está pensada para consultarse antes de salir y reportar al llegar "
        "(nunca mientras caminas) y convertir los reportes de León en rutas más seguras."
    )
    tk.Label(
        panel_info,
        text=texto_info,
        font=t.f(9),
        bg=t.BLANCO,
        fg=t.TEXTO,
        wraplength=330,
        justify="left",
    ).pack(anchor="w", padx=12, pady=10)

    estado_info = {"abierto": False}
    btn_info = t.boton(cont, "¿Por qué importa?  ▾", lambda: None, estilo="contorno")
    btn_info.pack(fill="x", pady=(6, 4))

    def alternar_por_que_importa():
        if estado_info["abierto"]:
            panel_info.pack_forget()
            btn_info.configure(text="¿Por qué importa?  ▾")
            estado_info["abierto"] = False
        else:
            panel_info.pack(fill="x", pady=(0, 8), after=btn_info)
            btn_info.configure(text="¿Por qué importa?  ▴")
            estado_info["abierto"] = True

    btn_info.bind("<Button-1>", lambda e: alternar_por_que_importa())

    t.boton(cont, "Reportar un riesgo", lambda: t.ir_a(win, parent, "reportar")).pack(fill="x", pady=(4, 0))
    t.pie(cont, "Ventana 1 · Inicio / propuesta")
