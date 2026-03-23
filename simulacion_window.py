# simulacion_window.py
"""
Ventana de simulación (Matplotlib embebido)
Muestra 4 subgráficas en 4 filas: iL1, iL2, vC1, vC2

Acepta 'datos' como:
 - numpy.ndarray con columnas [t, iL1, iL2, vC1, vC2]
 - OR dict con keys 't','iL1','iL2','vC1','vC2'
"""

from PyQt5 import QtWidgets, QtCore
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5 import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import numpy as np


class SimulacionGrafica(QtWidgets.QDialog):
    def __init__(self, datos, parent=None, titulo="Simulación"):
        super().__init__(parent)
        self.setWindowTitle(titulo)
        self.resize(1000, 900)
        self.datos = datos
        self._normalize_data()   # crea self.t, self.iL1, self.iL2, self.vC1, self.vC2
        self._build_ui()
        self._plot_all()

    # --------------------------
    # Normalizar formato de entrada
    # --------------------------
    def _normalize_data(self):
        """
        Acepta array Nx5 o dict con arrays y deja:
        self.t, self.iL1, self.iL2, self.vC1, self.vC2 como numpy arrays.
        """
        if self.datos is None:
            # evitar crash: crear pequeños arrays vacíos
            self.t = np.array([0.0])
            self.iL1 = np.array([0.0])
            self.iL2 = np.array([0.0])
            self.vC1 = np.array([0.0])
            self.vC2 = np.array([0.0])
            return

        # Si viene como diccionario
        if isinstance(self.datos, dict):
            try:
                self.t = np.asarray(self.datos["t"])
                self.iL1 = np.asarray(self.datos["iL1"])
                self.iL2 = np.asarray(self.datos["iL2"])
                self.vC1 = np.asarray(self.datos["vC1"])
                self.vC2 = np.asarray(self.datos["vC2"])
                return
            except Exception:
                # fallback a tratar como array
                pass

        # Si viene como array numpy 2D (historial)
        arr = np.asarray(self.datos)
        if arr.ndim == 2 and arr.shape[1] >= 5:
            self.t = arr[:, 0]
            self.iL1 = arr[:, 1]
            self.iL2 = arr[:, 2]
            self.vC1 = arr[:, 3]
            self.vC2 = arr[:, 4]
        else:
            # formatos inesperados -> convertir a arrays vacíos para evitar crashes
            self.t = np.array([0.0])
            self.iL1 = np.array([0.0])
            self.iL2 = np.array([0.0])
            self.vC1 = np.array([0.0])
            self.vC2 = np.array([0.0])

    # --------------------------
    # UI
    # --------------------------
    def _build_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        # Figura y Canvas
        # Usamos estilo oscuro tipo VSCode para la figura
        self.fig = Figure(figsize=(9, 8), tight_layout=True)
        # ajustar colores en el figure-level para tema oscuro
        self.fig.patch.set_facecolor("#1e1e1e")

        self.canvas = FigureCanvas(self.fig)
        layout.addWidget(self.canvas)

        # Toolbar (zoom, pan, save)
        toolbar = NavigationToolbar(self.canvas, self)
        layout.addWidget(toolbar)

        # Crear 4 ejes (4 filas)
        self.ax1 = self.fig.add_subplot(411)
        self.ax2 = self.fig.add_subplot(412, sharex=self.ax1)
        self.ax3 = self.fig.add_subplot(413, sharex=self.ax1)
        self.ax4 = self.fig.add_subplot(414, sharex=self.ax1)

        # Aplica estética oscura a cada eje
        for ax in (self.ax1, self.ax2, self.ax3, self.ax4):
            ax.set_facecolor("#1e1e1e")
            ax.tick_params(colors="#d4d4d4")
            for spine in ax.spines.values():
                spine.set_color("#353535")
            ax.xaxis.label.set_color("#d4d4d4")
            ax.yaxis.label.set_color("#d4d4d4")
            ax.title.set_color("#e7e7e7")
            ax.grid(True, color="#2f2f2f", linestyle="--", linewidth=0.5)

        # Botones de control al pie
        hbox = QtWidgets.QHBoxLayout()
        hbox.addStretch(1)
        self.btn_save = QtWidgets.QPushButton("Guardar figura")
        self.btn_close = QtWidgets.QPushButton("Cerrar")
        hbox.addWidget(self.btn_save)
        hbox.addWidget(self.btn_close)
        layout.addLayout(hbox)

        # Conexiones
        self.btn_close.clicked.connect(self.close)
        self.btn_save.clicked.connect(self._save_figure)

    # --------------------------
    # Plot
    # --------------------------
    def _plot_all(self):
        t = self.t
        # evitar tener ejes con longitud cero
        if t.size == 0:
            return

        # iL1
        self.ax1.clear()
        self.ax1.plot(t, self.iL1, linewidth=1.0)
        self.ax1.set_ylabel("iL1 (A)", color="#CEEBFF")
        self.ax1.set_title("Corriente iL1", color="#CEEBFF", fontsize=14, fontweight='bold')
        self.ax1.grid(True)

        # iL2
        self.ax2.clear()
        self.ax2.plot(t, self.iL2, linewidth=1.0)
        self.ax2.set_ylabel("iL2 (A)", color="#CEEBFF" )
        self.ax2.set_title("Corriente iL2", color="#CEEBFF", fontsize=14, fontweight='bold')
        self.ax2.grid(True)

        # vC1
        self.ax3.clear()
        self.ax3.plot(t, self.vC1, linewidth=1.0)
        self.ax3.set_ylabel("vC1 (V)", color="#CEEBFF")
        self.ax3.set_title("Voltaje vC1", color="#CEEBFF", fontsize=14, fontweight='bold')
        self.ax3.grid(True)

        # vC2 (Vout)
        self.ax4.clear()
        self.ax4.plot(t, self.vC2, linewidth=1.0)
        self.ax4.set_ylabel("vC2 (V)", color="#CEEBFF")
        self.ax4.set_xlabel("Tiempo (s)", color="#CEEBFF", fontsize=14,)
        self.ax4.set_title("Voltaje de salida vC2 (Vout)", color="#CEEBFF", fontsize=14, fontweight='bold')
        self.ax4.grid(True)

        # ajustar límites X con un pequeño margen
        try:
            tmin, tmax = float(t[0]), float(t[-1])
            trange = max(1e-12, tmax - tmin)
            self.ax1.set_xlim(tmin - 0.01 * trange, tmax + 0.01 * trange)
        except Exception:
            pass

        # redibujar
        self.canvas.draw_idle()

    # --------------------------
    # Guardar figura
    # --------------------------
    def _save_figure(self):
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Guardar figura", "", "PNG (*.png);;PDF (*.pdf)")
        if path:
            self.fig.savefig(path, dpi=200)
