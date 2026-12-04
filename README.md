# SafeStride App — Tu ruta más segura en León

Aplicación de escritorio desarrollada con Python y Tkinter para el proyecto de movilidad segura.

## Identidad visual
- Marca: **SafeStride** (Safe en blanco y Stride en verde).
- Colores principales: azul marino, verde y naranja, tomados del póster del proyecto.
- Tipografía: Segoe UI, con tamaños y jerarquías consistentes.
- Recursos gráficos: `assets/safestride_icon.png` y `assets/safestride_wordmark.png`.
- Icono de alta resolución para futuras compilaciones: `assets/safestride_icon_1024.png`.

## Ejecución
1. Abre esta carpeta en VS Code.
2. Ejecuta `python src/app/main.py`.
3. Para instalar dependencias opcionales: `python -m pip install -r requirements.txt`.

## Importante sobre celulares
Esta entrega conserva la tecnología original del proyecto (Python + Tkinter), que es una aplicación de escritorio. El icono y los recursos de marca quedan incluidos, pero **no convierten por sí solos la aplicación en una app instalable en Android o iPhone**. Para que los usuarios puedan descargarla desde sus celulares será necesario desarrollar/portar la interfaz a una tecnología móvil o web y generar el paquete correspondiente (APK/AAB para Android o distribución iOS).

## Estructura
- `src/app/`: ventanas e interfaz gráfica.
- `src/core/`: lógica y procesamiento.
- `data/`: archivos CSV.
- `tests/`: pruebas de lógica.
- `assets/`: logotipo e iconos de SafeStride.
