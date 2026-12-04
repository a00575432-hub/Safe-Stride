import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from pathlib import Path

from src.app import theme as t
from src.core.data_io import cargar_reportes, guardar_reporte
from src.core.logic import TIPOS_RIESGO, validar_reporte, resumen_zona

RUTA_REPORTES = Path(__file__).resolve().parents[2] / "data" / "reportes.csv"
PLACEHOLDER = "Ej. Centro"


def _etiqueta(parent, texto):
    tk.Label(parent, text=texto, font=t.f(10), bg=t.FONDO, fg=t.GRIS).pack(anchor="w", pady=(10, 4))


def _selector_calificacion(parent, var):
    """Control 1-5 dibujado en un Canvas (clic o arrastre)."""
    ancho, x_ini, x_fin, y = 340, 30, 310, 30
    c = tk.Canvas(parent, width=ancho, height=82, bg=t.BLANCO, highlightthickness=0)
    xs = [x_ini + i * (x_fin - x_ini) / 4 for i in range(5)]

    def dibujar():
        c.delete("all")
        cal = var.get()
        fuerte, _ = t.color_calificacion(cal)
        fuerte = {t.AMBAR_TEXTO: t.AMBAR}.get(fuerte, fuerte)
        c.create_text(0, 8, text="1 = muy inseguro", anchor="w", font=t.f(9), fill=t.GRIS)
        c.create_text(ancho, 8, text="5 = muy seguro", anchor="e", font=t.f(9), fill=t.GRIS)
        c.create_line(xs[0], y, xs[4], y, width=6, capstyle="round", fill=t.GRIS_PISTA)
        c.create_line(xs[0], y, xs[cal - 1], y, width=6, capstyle="round", fill=fuerte)
        for i, x in enumerate(xs, start=1):
            if i == cal:
                c.create_oval(x - 15, y - 15, x + 15, y + 15, fill=t.BLANCO, outline=fuerte, width=3)
                c.create_text(x, y, text=str(i), font=t.f(11, True), fill=fuerte)
            else:
                c.create_oval(x - 5, y - 5, x + 5, y + 5, fill=fuerte if i < cal else "#9CA3AF", outline="")
            c.create_text(x, 66, text=str(i), font=t.f(11), fill=t.TEXTO)

    def elegir(e):
        var.set(min(range(1, 6), key=lambda i: abs(xs[i - 1] - e.x)))
        dibujar()

    c.bind("<Button-1>", elegir)
    c.bind("<B1-Motion>", elegir)
    dibujar()
    return c


def open_win_form(parent: tk.Tk):
    win, body = t.crear_ventana(parent, "Registrar observación", activa="reportar",
                                header=("Reportar riesgo", "Ayuda a la comunidad a evitar zonas peligrosas"))
    cont = tk.Frame(body, bg=t.FONDO)
    cont.pack(fill="x", padx=16, pady=(4, 0))

    # --- Zona o colonia (con texto de ejemplo) ------------------------------
    _etiqueta(cont, "Zona o colonia")
    zona = t.entrada(cont, fg=t.GRIS)
    zona.insert(0, PLACEHOLDER)
    zona.pack(fill="x", ipady=8)
    ph = {"activo": True}

    def al_entrar(_):
        if ph["activo"]:
            zona.delete(0, "end"); zona.configure(fg=t.TEXTO); ph["activo"] = False

    def al_salir(_):
        if not zona.get().strip():
            zona.delete(0, "end"); zona.insert(0, PLACEHOLDER); zona.configure(fg=t.GRIS); ph["activo"] = True

    zona.bind("<FocusIn>", al_entrar)
    zona.bind("<FocusOut>", al_salir)

    def zona_texto():
        return "" if ph["activo"] else zona.get()

    # --- Tipo de riesgo -----------------------------------------------------
    _etiqueta(cont, "Tipo de riesgo")
    tipo = ttk.Combobox(cont, values=TIPOS_RIESGO, state="readonly", font=t.f(11), style="SS.TCombobox")
    tipo.set("Cruce sin semáforo")
    tipo.pack(fill="x", ipady=4)

    # --- Fecha y hora -------------------------------------------------------
    fila = tk.Frame(cont, bg=t.FONDO)
    fila.pack(fill="x")
    fila.columnconfigure((0, 1), weight=1, uniform="fh")
    izq, der = tk.Frame(fila, bg=t.FONDO), tk.Frame(fila, bg=t.FONDO)
    izq.grid(row=0, column=0, sticky="ew", padx=(0, 6))
    der.grid(row=0, column=1, sticky="ew", padx=(6, 0))
    _etiqueta(izq, "Fecha")
    fecha = t.entrada(izq); fecha.insert(0, date.today().strftime("%d/%m/%Y")); fecha.pack(fill="x", ipady=8)
    _etiqueta(der, "Hora (0 a 23)")
    hora = t.entrada(der); hora.insert(0, "7"); hora.pack(fill="x", ipady=8)

    # --- Calificación -------------------------------------------------------
    _etiqueta(cont, "Calificación de seguridad")
    cal = tk.IntVar(value=3)
    caja = t.tarjeta(cont)
    caja.pack(fill="x")
    _selector_calificacion(caja, cal).pack(padx=8, pady=8)

    # --- Video opcional -----------------------------------------------------
    _etiqueta(cont, "Video del recorrido (opcional)")
    video = {"ruta": ""}
    caja_v = t.tarjeta(cont, bg="#F8F9FC")
    caja_v.pack(fill="x")
    play = tk.Label(caja_v, text="▶", font=t.f(14), fg=t.AZUL, bg=t.AZUL_CLARO, width=3, pady=6)
    play.pack(side="left", padx=12, pady=12)
    textos = tk.Frame(caja_v, bg="#F8F9FC")
    textos.pack(side="left", fill="x", expand=True)
    titulo_v = tk.Label(textos, text="Adjuntar video", font=t.f(12, True), fg=t.AZUL, bg="#F8F9FC")
    titulo_v.pack(anchor="w")
    sub_v = tk.Label(textos, text="Formato MP4, máx. 30 s", font=t.f(9), fg=t.GRIS, bg="#F8F9FC")
    sub_v.pack(anchor="w")

    def adjuntar(_=None):
        ruta = filedialog.askopenfilename(parent=win, title="Selecciona un video MP4", filetypes=[("Video MP4", "*.mp4")])
        if ruta:
            video["ruta"] = ruta
            sub_v.configure(text=Path(ruta).name)

    for w in (caja_v, play, textos, titulo_v, sub_v):
        w.bind("<Button-1>", adjuntar)
        w.configure(cursor="hand2")

    # --- Acciones -----------------------------------------------------------
    def guardar():
        try:
            fecha_ok, hora_ok, cal_ok = validar_reporte(zona_texto(), tipo.get(), fecha.get(), hora.get(), cal.get())
        except ValueError as e:
            messagebox.showerror("Datos inválidos", str(e), parent=win)
            return
        guardar_reporte(RUTA_REPORTES, {
            "zona": zona_texto().strip(), "tipo": tipo.get(), "fecha": fecha_ok,
            "hora": hora_ok, "calificacion": cal_ok, "video": video["ruta"],
        })
        messagebox.showinfo("Guardado", f"Reporte guardado en {RUTA_REPORTES.name}", parent=win)
        zona.delete(0, "end"); al_salir(None)
        video["ruta"] = ""; sub_v.configure(text="Formato MP4, máx. 30 s")

    def revisar_ruta():
        nombre = zona_texto().strip()
        if not nombre:
            messagebox.showwarning("Revisar ruta", "Escribe la zona o colonia que quieres revisar.", parent=win)
            return
        r = resumen_zona(cargar_reportes(RUTA_REPORTES), nombre)
        if r["total"] == 0:
            messagebox.showinfo("Revisar ruta", f"Aún no hay reportes en {nombre}.", parent=win)
        else:
            messagebox.showinfo("Revisar ruta",
                                f"{nombre}\n\nReportes: {r['total']}\nCalificación promedio: {r['promedio']} / 5\n"
                                f"Nivel de riesgo: {r['nivel']}", parent=win)

    t.boton(cont, "Guardar reporte", guardar).pack(fill="x", pady=(22, 10))
    t.boton(cont, "Revisar ruta", revisar_ruta, estilo="contorno").pack(fill="x")
    tk.Label(cont, text="Se valida: zona y tipo no vacíos, hora 0–23, calificación 1–5", font=t.f(9),
             fg=t.GRIS, bg=t.FONDO, wraplength=360).pack(pady=(14, 0))
    t.pie(cont, "Ventana 2 · Captura / formulario")
