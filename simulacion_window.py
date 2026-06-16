# simulacion_window.py
"""
Ventana de simulación estilo MATLAB
- Gráficas limpias sin botones invasivos.
- Panel flotante/acoplable para Cursores y Deltas (QDockWidget).
- Ventana de Configuración para Tema (Claro/Oscuro) y Colores.
"""

from PyQt5 import QtWidgets, QtCore, QtGui
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5 import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import numpy as np

# =====================================================================
# DIÁLOGO DE CONFIGURACIÓN (TEMA Y COLORES)
# =====================================================================
class DialogoConfiguracion(QtWidgets.QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("⚙️ Configuración de Gráficas")
        self.resize(350, 300)
        self.parent_win = parent
        
        # Colores temporales para el diálogo
        self.t_il1 = parent.c_il1
        self.t_il2 = parent.c_il2
        self.t_vc1 = parent.c_vc1
        self.t_vc2 = parent.c_vc2
        self.t_tema = parent.tema_actual

        self._build_ui()

    def _build_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        
        # --- Selector de Tema ---
        gb_tema = QtWidgets.QGroupBox("🎨 Tema del Entorno")
        l_tema = QtWidgets.QVBoxLayout()
        self.rb_claro = QtWidgets.QRadioButton("Modo Claro")
        self.rb_oscuro = QtWidgets.QRadioButton("Modo Oscuro")
        
        if self.t_tema == 'claro':
            self.rb_claro.setChecked(True)
        else:
            self.rb_oscuro.setChecked(True)
            
        l_tema.addWidget(self.rb_claro)
        l_tema.addWidget(self.rb_oscuro)
        gb_tema.setLayout(l_tema)
        layout.addWidget(gb_tema)

        # --- Selector de Colores ---
        gb_colores = QtWidgets.QGroupBox("🖍️ Colores de Señales")
        l_colores = QtWidgets.QGridLayout()
        
        btn_il1 = QtWidgets.QPushButton("Color iL1")
        btn_il2 = QtWidgets.QPushButton("Color iL2")
        btn_vc1 = QtWidgets.QPushButton("Color vC1")
        btn_vc2 = QtWidgets.QPushButton("Color vC2")
        
        # Muestra el color actual en un cuadrito al lado
        self.lbl_il1 = QtWidgets.QLabel(); self.lbl_il1.setStyleSheet(f"background-color: {self.t_il1}; min-width: 20px;")
        self.lbl_il2 = QtWidgets.QLabel(); self.lbl_il2.setStyleSheet(f"background-color: {self.t_il2}; min-width: 20px;")
        self.lbl_vc1 = QtWidgets.QLabel(); self.lbl_vc1.setStyleSheet(f"background-color: {self.t_vc1}; min-width: 20px;")
        self.lbl_vc2 = QtWidgets.QLabel(); self.lbl_vc2.setStyleSheet(f"background-color: {self.t_vc2}; min-width: 20px;")
        
        l_colores.addWidget(btn_il1, 0, 0); l_colores.addWidget(self.lbl_il1, 0, 1)
        l_colores.addWidget(btn_il2, 1, 0); l_colores.addWidget(self.lbl_il2, 1, 1)
        l_colores.addWidget(btn_vc1, 2, 0); l_colores.addWidget(self.lbl_vc1, 2, 1)
        l_colores.addWidget(btn_vc2, 3, 0); l_colores.addWidget(self.lbl_vc2, 3, 1)
        gb_colores.setLayout(l_colores)
        layout.addWidget(gb_colores)

        # Eventos
        btn_il1.clicked.connect(lambda: self._elegir_color('il1'))
        btn_il2.clicked.connect(lambda: self._elegir_color('il2'))
        btn_vc1.clicked.connect(lambda: self._elegir_color('vc1'))
        btn_vc2.clicked.connect(lambda: self._elegir_color('vc2'))

        # Botones Aplicar / Cancelar
        bbox = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        bbox.accepted.connect(self.aplicar_cambios)
        bbox.rejected.connect(self.reject)
        layout.addWidget(bbox)

    def _elegir_color(self, curva):
        color = QtWidgets.QColorDialog.getColor()
        if color.isValid():
            hx = color.name()
            if curva == 'il1': self.t_il1 = hx; self.lbl_il1.setStyleSheet(f"background-color: {hx};")
            elif curva == 'il2': self.t_il2 = hx; self.lbl_il2.setStyleSheet(f"background-color: {hx};")
            elif curva == 'vc1': self.t_vc1 = hx; self.lbl_vc1.setStyleSheet(f"background-color: {hx};")
            elif curva == 'vc2': self.t_vc2 = hx; self.lbl_vc2.setStyleSheet(f"background-color: {hx};")

    def aplicar_cambios(self):
        self.parent_win.c_il1 = self.t_il1
        self.parent_win.c_il2 = self.t_il2
        self.parent_win.c_vc1 = self.t_vc1
        self.parent_win.c_vc2 = self.t_vc2
        self.parent_win.tema_actual = 'claro' if self.rb_claro.isChecked() else 'oscuro'
        self.parent_win._aplicar_tema_y_replot()
        self.accept()


# =====================================================================
# VENTANA PRINCIPAL (ESTILO MATLAB)
# =====================================================================
class SimulacionGrafica(QtWidgets.QMainWindow):
    def __init__(self, datos, parent=None, titulo="Simulación SEPIC-sim Engine"):
        super().__init__(parent)
        self.setWindowTitle(titulo)
        self.resize(1200, 900)
        self.datos = datos
        
        # Estado inicial (Tema y Colores)
        self.tema_actual = 'claro'
        self.c_il1 = '#007acc'
        self.c_il2 = '#007acc'
        self.c_vc1 = '#007acc'
        self.c_vc2 = '#007acc'
        
        # Control de Cursores
        self.idx_c1 = None
        self.idx_c2 = None
        self.hover_vlines, self.hover_dots = [], []
        self.c1_vlines, self.c1_dots = [], []
        self.c2_vlines, self.c2_dots = [], []

        # Diccionario de Paletas de Tema
        self.paletas = {
            'claro': {'bg_win': '#f0f0f0', 'bg_fig': '#ffffff', 'bg_ax': '#ffffff', 'txt': '#202020', 'grid': '#e0e0e0', 'spines': '#bfbfbf'},
            'oscuro': {'bg_win': '#2b2b2b', 'bg_fig': '#1e1e1e', 'bg_ax': '#1e1e1e', 'txt': '#d4d4d4', 'grid': '#444444', 'spines': '#555555'}
        }

        self._normalize_data()
        self._build_ui()
        self._aplicar_tema_y_replot()

    def _normalize_data(self):
        if self.datos is None:
            self.t = self.iL1 = self.iL2 = self.vC1 = self.vC2 = np.array([0.0])
            return

        if isinstance(self.datos, dict):
            try:
                self.t = np.asarray(self.datos["t"])
                self.iL1 = np.asarray(self.datos["iL1"])
                self.iL2 = np.asarray(self.datos["iL2"])
                self.vC1 = np.asarray(self.datos["vC1"])
                self.vC2 = np.asarray(self.datos["vC2"])
                return
            except Exception:
                pass

        arr = np.asarray(self.datos)
        if arr.ndim == 2 and arr.shape[1] >= 5:
            self.t, self.iL1, self.iL2, self.vC1, self.vC2 = arr[:,0], arr[:,1], arr[:,2], arr[:,3], arr[:,4]
        else:
            self.t = self.iL1 = self.iL2 = self.vC1 = self.vC2 = np.array([0.0])

    def _build_ui(self):
        self.central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.central_widget)
        layout_central = QtWidgets.QVBoxLayout(self.central_widget)
        layout_central.setContentsMargins(0, 0, 0, 0)

        self.fig = Figure(figsize=(9, 8), tight_layout=True)
        self.canvas = FigureCanvas(self.fig)
        layout_central.addWidget(self.canvas)

        self.ax1 = self.fig.add_subplot(411)
        self.ax2 = self.fig.add_subplot(412, sharex=self.ax1)
        self.ax3 = self.fig.add_subplot(413, sharex=self.ax1)
        self.ax4 = self.fig.add_subplot(414, sharex=self.ax1)

        toolbar = NavigationToolbar(self.canvas, self)
        self.addToolBar(QtCore.Qt.TopToolBarArea, toolbar)
        toolbar.addSeparator()
        
        action_config = QtWidgets.QAction("⚙️ Configuración", self)
        action_config.triggered.connect(self._abrir_configuracion)
        toolbar.addAction(action_config)
        
        action_cursores = QtWidgets.QAction("📊 Panel de Cursores", self)
        action_cursores.triggered.connect(self._toggle_panel_cursores)
        toolbar.addAction(action_cursores)

        self.dock_cursores = QtWidgets.QDockWidget("Herramienta de Cursores", self)
        self.dock_cursores.setAllowedAreas(QtCore.Qt.RightDockWidgetArea | QtCore.Qt.BottomDockWidgetArea)
        self.dock_cursores.setFeatures(QtWidgets.QDockWidget.DockWidgetClosable | QtWidgets.QDockWidget.DockWidgetMovable | QtWidgets.QDockWidget.DockWidgetFloatable)
        
        panel_deltas = QtWidgets.QWidget()
        layout_deltas = QtWidgets.QVBoxLayout(panel_deltas)
        
        instruccion = QtWidgets.QLabel("<b>Clic Izq:</b> Cursor 1 | <b>Clic Der:</b> Cursor 2")
        instruccion.setAlignment(QtCore.Qt.AlignCenter)
        layout_deltas.addWidget(instruccion)
        
        self.lbl_c1 = QtWidgets.QLabel("🟣 <b>Cursor 1:</b> --")
        self.lbl_c2 = QtWidgets.QLabel("🟠 <b>Cursor 2:</b> --")
        
        gb_deltas = QtWidgets.QGroupBox("Diferenciales (Δ)")
        l_deltas = QtWidgets.QGridLayout(gb_deltas)
        self.lbl_dt = QtWidgets.QLabel("Δt: --"); l_deltas.addWidget(self.lbl_dt, 0, 0)
        self.lbl_dil1 = QtWidgets.QLabel("ΔiL1: --"); l_deltas.addWidget(self.lbl_dil1, 1, 0)
        self.lbl_dil2 = QtWidgets.QLabel("ΔiL2: --"); l_deltas.addWidget(self.lbl_dil2, 2, 0)
        self.lbl_dvc1 = QtWidgets.QLabel("ΔvC1: --"); l_deltas.addWidget(self.lbl_dvc1, 3, 0)
        self.lbl_dvc2 = QtWidgets.QLabel("ΔvC2: --"); l_deltas.addWidget(self.lbl_dvc2, 4, 0)
        
        layout_deltas.addWidget(self.lbl_c1)
        layout_deltas.addWidget(self.lbl_c2)
        layout_deltas.addWidget(gb_deltas)
        layout_deltas.addStretch()
        
        self.dock_cursores.setWidget(panel_deltas)
        self.addDockWidget(QtCore.Qt.RightDockWidgetArea, self.dock_cursores)
        
        self.canvas.mpl_connect("motion_notify_event", self._on_mouse_move)
        self.canvas.mpl_connect("button_press_event", self._on_mouse_click)

    def _abrir_configuracion(self):
        dlg = DialogoConfiguracion(self)
        dlg.exec_()

    def _toggle_panel_cursores(self):
        self.dock_cursores.setVisible(not self.dock_cursores.isVisible())

    def _aplicar_tema_y_replot(self):
        p = self.paletas[self.tema_actual]
        self.setStyleSheet(f"""
            QMainWindow {{ background-color: {p['bg_win']}; }}
            QWidget {{ color: {p['txt']}; }}
            QDockWidget {{ font-weight: bold; }}
        """)
        self.fig.patch.set_facecolor(p['bg_fig'])
        self._plot_all(p)

    def _plot_all(self, p):
        t = self.t
        if t.size <= 1: return

        self.hover_vlines.clear(); self.hover_dots.clear()
        self.c1_vlines.clear(); self.c1_dots.clear()
        self.c2_vlines.clear(); self.c2_dots.clear()

        ejes_datos = [
            (self.ax1, self.iL1, "iL1 (A)", "Corriente iL1", self.c_il1),
            (self.ax2, self.iL2, "iL2 (A)", "Corriente iL2", self.c_il2),
            (self.ax3, self.vC1, "vC1 (V)", "Voltaje vC1", self.c_vc1),
            (self.ax4, self.vC2, "vC2 (V)", "Voltaje de salida vC2", self.c_vc2)
        ]

        for ax, y_data, ylabel, title, color in ejes_datos:
            ax.clear()
            ax.plot(t, y_data, linewidth=1.5, color=color)
            ax.set_ylabel(ylabel, color=p['txt'])
            ax.set_title(title, color=color, fontsize=11, fontweight='bold')
            ax.set_facecolor(p['bg_ax'])
            ax.tick_params(colors=p['txt'])
            for spine in ax.spines.values():
                spine.set_color(p['spines'])
            ax.grid(True, color=p['grid'], linestyle="--", linewidth=0.5)
            
            hl = ax.axvline(x=0, color='gray', linestyle=':', lw=1.2, visible=False)
            hd, = ax.plot([], [], 'o', color='gray', markersize=4, visible=False)
            self.hover_vlines.append(hl); self.hover_dots.append(hd)
            
            c1l = ax.axvline(x=0, color='magenta', linestyle='-', lw=1.5, visible=False)
            c1d, = ax.plot([], [], 'o', color='magenta', markersize=6, visible=False)
            self.c1_vlines.append(c1l); self.c1_dots.append(c1d)
            
            c2l = ax.axvline(x=0, color='darkorange', linestyle='-', lw=1.5, visible=False)
            c2d, = ax.plot([], [], 'o', color='darkorange', markersize=6, visible=False)
            self.c2_vlines.append(c2l); self.c2_dots.append(c2d)

        self.ax4.set_xlabel("Tiempo (s)", color=p['txt'], fontsize=11)
        self._actualizar_cursores_fijos()
        self.canvas.draw_idle()

    def _on_mouse_move(self, event):
        ejes = [self.ax1, self.ax2, self.ax3, self.ax4]
        if event.inaxes in ejes and self.t.size > 1:
            idx = (np.abs(self.t - event.xdata)).argmin()
            t_val = self.t[idx]
            y_vals = [self.iL1[idx], self.iL2[idx], self.vC1[idx], self.vC2[idx]]
            for i in range(4):
                self.hover_vlines[i].set_xdata([t_val, t_val])
                self.hover_dots[i].set_data([t_val], [y_vals[i]])
                self.hover_vlines[i].set_visible(True)
                self.hover_dots[i].set_visible(True)
            self.canvas.draw_idle()
        else:
            if self.hover_vlines and self.hover_vlines[0].get_visible():
                for h_line, h_dot in zip(self.hover_vlines, self.hover_dots):
                    h_line.set_visible(False)
                    h_dot.set_visible(False)
                self.canvas.draw_idle()

    def _on_mouse_click(self, event):
        ejes = [self.ax1, self.ax2, self.ax3, self.ax4]
        if event.inaxes in ejes and self.t.size > 1:
            idx = (np.abs(self.t - event.xdata)).argmin()
            if event.button == 1: self.idx_c1 = idx
            elif event.button == 3: self.idx_c2 = idx
            self._actualizar_cursores_fijos()

    def _actualizar_cursores_fijos(self):
        if self.idx_c1 is not None:
            t1 = self.t[self.idx_c1]
            y1_vals = [self.iL1[self.idx_c1], self.iL2[self.idx_c1], self.vC1[self.idx_c1], self.vC2[self.idx_c1]]
            for i in range(4):
                self.c1_vlines[i].set_xdata([t1, t1]); self.c1_dots[i].set_data([t1], [y1_vals[i]])
                self.c1_vlines[i].set_visible(True); self.c1_dots[i].set_visible(True)
            self.lbl_c1.setText(f"<span style='color:magenta;'>🟣 C1:</span> t={t1*1000:.2f}ms")

        if self.idx_c2 is not None:
            t2 = self.t[self.idx_c2]
            y2_vals = [self.iL1[self.idx_c2], self.iL2[self.idx_c2], self.vC1[self.idx_c2], self.vC2[self.idx_c2]]
            for i in range(4):
                self.c2_vlines[i].set_xdata([t2, t2]); self.c2_dots[i].set_data([t2], [y2_vals[i]])
                self.c2_vlines[i].set_visible(True); self.c2_dots[i].set_visible(True)
            self.lbl_c2.setText(f"<span style='color:orange;'>🟠 C2:</span> t={t2*1000:.2f}ms")

        if self.idx_c1 is not None and self.idx_c2 is not None:
            dt = self.t[self.idx_c2] - self.t[self.idx_c1]
            dy = [self.iL1[self.idx_c2]-self.iL1[self.idx_c1], self.iL2[self.idx_c2]-self.iL2[self.idx_c1], 
                  self.vC1[self.idx_c2]-self.vC1[self.idx_c1], self.vC2[self.idx_c2]-self.vC2[self.idx_c1]]
            c_delta = '#00ffcc' if self.tema_actual == 'oscuro' else '#0000ff'
            self.lbl_dt.setText(f"Δt: <span style='color:{c_delta};'>{dt*1000:.4f} ms</span>")
            self.lbl_dil1.setText(f"ΔiL1: <span style='color:{c_delta};'>{dy[0]:.4f} A</span>")
            self.lbl_dil2.setText(f"ΔiL2: <span style='color:{c_delta};'>{dy[1]:.4f} A</span>")
            self.lbl_dvc1.setText(f"ΔvC1: <span style='color:{c_delta};'>{dy[2]:.4f} V</span>")
            self.lbl_dvc2.setText(f"ΔvC2: <span style='color:{c_delta};'>{dy[3]:.4f} V</span>")
        self.canvas.draw_idle()