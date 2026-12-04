"""SafeStride — aplicación de movilidad segura en León."""
from pathlib import Path
import sys
import tkinter as tk

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.app.win_home import open_win_home
from src.app.win_form import open_win_form
from src.app.win_table import open_win_table
from src.app.win_dashboard import open_win_dashboard
from src.app.win_external import open_win_external


def main():
    root = tk.Tk()
    root.title("SafeStride | Tu ruta más segura en León")
    root.withdraw()
    try:
        icon = tk.PhotoImage(file=str(ROOT / "assets" / "safestride_icon.png"))
        root.iconphoto(True, icon)
        root._safestride_icon = icon
    except (tk.TclError, OSError):
        pass
    open_win_home(root)
    root.mainloop()


if __name__ == "__main__":
    main()