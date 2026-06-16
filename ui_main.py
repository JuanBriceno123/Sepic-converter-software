import os
from functools import partial
from PyQt5 import QtWidgets, QtCore, QtGui

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setWindowTitle("Simulador SEPIC — Diseño y Simulación")
        MainWindow.resize(800, 660)
        MainWindow.setMinimumSize(800, 660)

        # ========= CONTENEDOR PRINCIPAL =========

        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.layout_principal = QtWidgets.QVBoxLayout(self.centralwidget)
        self.layout_principal.setContentsMargins(20, 20, 20, 20)

        # ========= BARRA SUPERIOR =========
        top_bar = QtWidgets.QHBoxLayout()

# Contenedor para icono + titulo + logo
        title_container = QtWidgets.QHBoxLayout()

# Icono engranaje
        icon = QtWidgets.QLabel("⚙️")
        icon.setStyleSheet("font-size:18px;")

# Texto
        title = QtWidgets.QLabel("SEPIC-sim Engine")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #9cdcfe;")

# Logo al lado del engranaje
        logo_izq = QtWidgets.QLabel()
        logo_izq.setPixmap(QtGui.QPixmap("resources/LOGO_IE.png").scaled(
            40, 40,
            QtCore.Qt.KeepAspectRatio,
            QtCore.Qt.SmoothTransformation
        ))

# Orden: engranaje → logo → texto
        title_container.addWidget(logo_izq)
        title_container.addSpacing(5)
        title_container.addWidget(icon)
        title_container.addSpacing(8)
        title_container.addWidget(title)

        top_bar.addLayout(title_container)
        top_bar.addStretch()

# Imagen a la derecha
        logo_der = QtWidgets.QLabel()
        logo_der.setPixmap(QtGui.QPixmap("resources/LOGO_UPTC.png").scaled(
            80, 40,
            QtCore.Qt.KeepAspectRatio,
            QtCore.Qt.SmoothTransformation
        ))
        top_bar.addWidget(logo_der)
        top_bar.addSpacing(10)
        
# Botón de ayuda ❓ (ayuda general)

        self.help_button = QtWidgets.QPushButton("❓")
        self.help_button.setFixedSize(36, 36)
        self.help_button.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.help_button.setToolTip("Ayuda rápida sobre el uso del simulador")
        self.help_button.clicked.connect(self.mostrar_ayuda)
        top_bar.addWidget(self.help_button)

        # Botón de tema 🌙 / ☀️

        self.theme_button = QtWidgets.QPushButton("🌙")
        self.theme_button.setFixedSize(36, 36)
        self.theme_button.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.theme_button.clicked.connect(self.toggle_theme)
        top_bar.addWidget(self.theme_button)
        self.layout_principal.addLayout(top_bar)

        # ========= TABS PRINCIPALES =========

        self.tabs = QtWidgets.QTabWidget(self.centralwidget)
        self.layout_principal.addWidget(self.tabs)
        self.current_theme = "dark"
        self.apply_dark_theme()

        # ========= RUTA DE IMAGEN =========

        ruta_imagen = os.path.join(os.path.dirname(__file__), "resources", "SEPIC_Schematic.gif")

        # ========= PESTAÑA DISEÑO =========

        self.tab_diseno = QtWidgets.QWidget()
        layout_diseno = QtWidgets.QVBoxLayout(self.tab_diseno)
        layout_diseno.setContentsMargins(40, 30, 40, 30)

        # Imagen del SEPIC

        self.img_diseno = QtWidgets.QLabel()
        self.img_diseno.setAlignment(QtCore.Qt.AlignCenter) # Centra la imagen DENTRO del label
        self.img_diseno.setScaledContents(False)           # Evita que el label deforme la imagen
        if os.path.exists(ruta_imagen):
            self.img_diseno.setPixmap(
                QtGui.QPixmap(ruta_imagen).scaled(
                    400, 200,
                    QtCore.Qt.KeepAspectRatio,
                    QtCore.Qt.SmoothTransformation
                )
            )

        else:
            # placeholder si falta la imagen

            self.img_diseno.setText("Imagen no encontrada:\nresources/SEPIC_Schematic.gif")
            self.img_diseno.setAlignment(QtCore.Qt.AlignCenter)
            self.img_diseno.setAlignment(QtCore.Qt.AlignCenter)

        layout_diseno.addWidget(self.img_diseno)

        grid = QtWidgets.QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(10)
        layout_diseno.addLayout(grid)

        # ------ Helper para crear fila con input + botón info ------
        def create_input_row(row, label_text, placeholder, tooltip_text):
            lbl = QtWidgets.QLabel(label_text)
            grid.addWidget(lbl, row, 0)

            # contenedor horizontal para input + iconito
            hbox = QtWidgets.QHBoxLayout()
            campo = QtWidgets.QLineEdit()
            campo.setPlaceholderText(placeholder)
            campo.setFixedHeight(25)
            campo.setToolTip(tooltip_text)  # tooltip por hover
            campo.setObjectName(label_text.replace(" ", "").replace("(", "").replace(")", "").replace(":", ""))
            hbox.addWidget(campo)

            # botoncito info pequeño

            info_btn = QtWidgets.QPushButton("🛈")
            info_btn.setFixedSize(30, 30)
            info_btn.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))

            # tooltip del boton (aparece al hover)

            info_btn.setToolTip(tooltip_text)

            # al clicar, mostramos cuadro con texto (más detallado)

            info_btn.clicked.connect(partial(self.mostrar_detalle_campo, label_text, tooltip_text))
            hbox.addWidget(info_btn)
            grid.addLayout(hbox, row, 1)

            return campo

        # Tooltips/explicaciones

        tt_vin = "Voltaje de entrada del convertidor SEPIC (en voltios). Ej: 12 Voltios"
        tt_vout = "Voltaje de salida deseado (en voltios). Ej: 5 Voltios"
        tt_pout = "Potencia de salida esperada en vatios de 1W a 100 W. Ej: 10 Vatios"
        tt_delta_i = "Rizado de corriente permitido en el inductor (ΔI) de 0.2 a 0.4, en amperios. Ej: 0.2"
        tt_delta_v = "Rizado de voltaje permitido en el condensador (ΔV) de <0.01 a 0.05, en voltios. Ej: 0.01"
        # Crear filas

        self.input_vin = create_input_row(0, "Vin (V):", "Ingrese valor...", tt_vin)
        self.input_vout = create_input_row(1, "Vout (V):", "Ingrese valor...", tt_vout)
        self.input_pout = create_input_row(2, "Pout (W):", "Ingrese valor...", tt_pout)
        self.input_delta_i = create_input_row(3, "ΔI (A):", "Ingrese valor...", tt_delta_i)
        self.input_delta_v = create_input_row(4, "ΔV (V):", "Ingrese valor...", tt_delta_v)

        # ---------- SLIDER DE TIEMPO ----------

        lbl_tiempo = QtWidgets.QLabel("Tiempo de simulación:")
        #lbl_tiempo.setStyleSheet("color: #d4d4d4; font-weight: bold; margin-top: 10px;")
        layout_diseno.addWidget(lbl_tiempo)

        # Slider: rango de 10µs (1) a 3s (3000000µs) sería incómodo en QSlider (enteros),
        # así que gestionamos en unidades más amigables: sliderValue representa microsegundos escalados.
        # Para facilidad, dejamos slider en valores de 1..3000 representando milisegundos (1ms..3000ms),
        # y al mostrar convertimos a s o µs según el rango.

        self.slider_tiempo = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.slider_tiempo.setRange(1, 1000)   # representa 1 ms .. 1000 ms (1ms..1s)
        self.slider_tiempo.setValue(500)      # 500 ms
        self.slider_tiempo.setTickInterval(100)
        self.slider_tiempo.setTickPosition(QtWidgets.QSlider.TicksBelow)
        self.slider_tiempo.setToolTip("Ajusta el tiempo de simulación (1 ms ... 1s).")
        layout_diseno.addWidget(self.slider_tiempo)

        self.label_tiempo_valor = QtWidgets.QLabel(self._format_tsim_label(self.slider_tiempo.value()))
        self.label_tiempo_valor.setAlignment(QtCore.Qt.AlignCenter)
        #self.label_tiempo_valor.setStyleSheet("color: #9cdcfe; font-weight: bold;")
        layout_diseno.addWidget(self.label_tiempo_valor)

        # Actualizar valor al mover el slider

        self.slider_tiempo.valueChanged.connect(self.actualizar_tiempo_slider)

                # ---------- SECCIÓN FRECUENCIA DE CONMUTACIÓN ----------

        lbl_freq = QtWidgets.QLabel("Frecuencia de conmutación:")
        layout_diseno.addWidget(lbl_freq)

        freq_layout = QtWidgets.QHBoxLayout()

        # Selector de frecuencia (eficiencia)

        self.freq_selector = QtWidgets.QComboBox()
        self.freq_selector.addItems(["Baja (20 kHz)", "Media (80 kHz)", "Alta (150 kHz)"])
        self.freq_selector.setToolTip(

            "Selecciona la frecuencia según el tipo de diseño:\n"
            "• Baja: Mayor eficiencia, componentes grandes (≈50 kHz)\n"
            "• Media: Equilibrio entre tamaño y eficiencia (≈100 kHz)\n"
            "• Alta: Más compactos, menos eficientes (≈200 kHz)"
        )

        
        freq_layout.addWidget(self.freq_selector)

        # Campo manual (opcional)

        self.input_freq_manual = QtWidgets.QLineEdit()
        self.input_freq_manual.setPlaceholderText("Valor en kHz...")
        self.input_freq_manual.setFixedWidth(200)
        self.input_freq_manual.setToolTip("Ingrese manualmente la frecuencia de conmutación (en kHz). Si se deja vacío, se usa la del selector.")
        freq_layout.addWidget(self.input_freq_manual)

        layout_diseno.addLayout(freq_layout)

        # --------- Botón Ejecutar con los nominales--------- 

        self.button_ejecutar = QtWidgets.QPushButton("▶ Ejecutar diseño y simular")
        self.button_ejecutar.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        layout_diseno.addWidget(self.button_ejecutar, alignment=QtCore.Qt.AlignRight)
        self.tabs.addTab(self.tab_diseno, "Diseño")

        #Simulacion con comerciales boton

        self.button_simular_comercial = QtWidgets.QPushButton("🔧 Simular con valores comerciales")
        self.button_simular_comercial.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        layout_diseno.addWidget(self.button_simular_comercial, alignment=QtCore.Qt.AlignRight)

        # ========= PESTAÑA SIMULACIÓN =========

        self.tab_sim = QtWidgets.QWidget()
        layout_sim = QtWidgets.QVBoxLayout(self.tab_sim)
        layout_sim.setContentsMargins(40, 30, 40, 30)

        # Imagen del SEPIC también en simulación

        self.img_sim = QtWidgets.QLabel()
        if os.path.exists(ruta_imagen):
            self.img_sim.setPixmap(
                QtGui.QPixmap(ruta_imagen).scaled(
                    500, 300,
                    QtCore.Qt.KeepAspectRatio,
                    QtCore.Qt.SmoothTransformation
                )
            )

        else:

            self.img_sim.setText("Imagen no encontrada:\nresources/SEPIC_Schematic.gif")
            self.img_sim.setAlignment(QtCore.Qt.AlignCenter)
        self.img_sim.setAlignment(QtCore.Qt.AlignCenter)
        layout_sim.addWidget(self.img_sim)

        grid_sim = QtWidgets.QGridLayout()
        grid_sim.setHorizontalSpacing(20)
        grid_sim.setVerticalSpacing(10)
        grid_sim.setColumnStretch(0,1)
        grid_sim.setColumnStretch(1, 3)
        grid_sim.setColumnStretch(2, 0)
        layout_sim.addLayout(grid_sim)

        etiquetas_sim = [
            ("Vin:", "vin_sim", "Voltaje de entrada usado en el diseño del convertidor"),
            ("Vout:", "vout_sim", "Voltaje de salida obtenido o deseado del convertidor"),
            ("Pout:", "pout_sim", "Potencia de salida total calculada de 1 a 100(en vatios)"),
            ("RL:", "rl_sim", "Resistencia equivalente de la carga (en ohmios)"),
            ("Ciclo útil (D):", "d_sim", "Ciclo útil calculado del convertidor (porcentaje de tiempo activo)"),
            ("Tiempo de simulación:", "tsim_sim", "Tiempo total de simulación (s)"),
            ("L1:", "l1_sim", "Espacio reservado para cálculo del inductor L1"),
            ("L2:", "l2_sim", "Espacio reservado para cálculo del inductor L2"),
            ("C1:", "c1_sim", "Espacio reservado para cálculo del condensador C1"),
            ("C2:", "c2_sim", "Espacio reservado para cálculo del condensador C2"),
        ]

        for i, (texto, nombre, tt) in enumerate(etiquetas_sim):
            lbl = QtWidgets.QLabel(texto)
            grid_sim.addWidget(lbl, i, 0)
            val = QtWidgets.QLabel("-")
            val.setStyleSheet("color: #9cdcfe; font-weight: bold;")
            val.setToolTip(tt)  # tooltip por hover
            grid_sim.addWidget(val, i, 1)
            setattr(self, f"label_{nombre}", val)

        self.tabs.addTab(self.tab_sim, "Simulación")
        MainWindow.setCentralWidget(self.centralwidget)

        # Ajustar fuente de tooltips para mejorar visibilidad
        QtWidgets.QToolTip.setFont(QtGui.QFont("SansSerif", 10))

    # ====== formateo del label del tiempo (slider en ms) ======

    def _format_tsim_label(self, slider_value_ms):

        # slider_value_ms representa milisegundos

        ms = slider_value_ms
        if ms < 1:
            return f"{ms} ms"
        elif ms < 1000:
            return f"{ms} ms"
        else:
            s = ms / 1000.0
            return f"{s:.3f} s"

    # ====== EVENTO SLIDER ======

    def actualizar_tiempo_slider(self, valor):

        # valor viene en 'ms' según diseño de slider

        self.label_tiempo_valor.setText(self._format_tsim_label(valor))

    # ====== Mostrar ayuda detallada al clicar el iconito de cada campo ======

    def mostrar_detalle_campo(self, campo_nombre, texto):

        dlg = QtWidgets.QMessageBox()
        dlg.setWindowTitle(str(campo_nombre).strip())
        dlg.setIcon(QtWidgets.QMessageBox.Information)
        dlg.setTextFormat(QtCore.Qt.RichText)

        # mostramos texto en el cuerpo

        dlg.setText(f"<b>{campo_nombre}</b><br><br>{texto}")
        dlg.setStandardButtons(QtWidgets.QMessageBox.Ok)
        dlg.exec_()

        # ========== TEMAS ==========

    def apply_dark_theme(self):
        self.centralwidget.setStyleSheet("""
            QWidget { background-color: #1e1e1e; color: #d4d4d4; font-family: 'Cascadia Code'; }
            QTabWidget::pane { border: 1px solid #3c3c3c; background-color: #252526; border-radius: 8px; }
            QTabBar::tab { background: #2d2d2d; color: #ccc; padding: 10px 18px; border-radius: 6px; }
            QTabBar::tab:selected { background: #007acc; color: white; }
            QLabel { color: #dcdcdc; }
            QLineEdit { background-color: #2b2b2b; color: #e0e0e0; border: 1px solid #3c3c3c; border-radius: 6px; padding: 4px; font-size: 14px; }
            QComboBox, QSpinBox, QDoubleSpinBox {
                background-color: #2b2b2b; color: #e0e0e0;
                border: 1px solid #3c3c3c; border-radius: 6px; padding: 4px;
            }

            QSlider::groove:horizontal { height: 6px; background: #3c3c3c; border-radius: 3px; }
            QSlider::handle:horizontal { background: #007acc; width: 14px; border-radius: 7px; margin: -4px 0; }
            QPushButton { background-color: #007acc; color: white; border-radius: 6px; padding: 10px; font-weight: bold; }
            QPushButton:hover { background-color: #1e90ff; }
        """)

        self.theme_button.setText("🌙")
        self.current_theme = "dark"

        # Sobreescritura manual para etiquetas con estilo fijo
        if hasattr(self, 'lbl_tiempo'): self.lbl_tiempo.setStyleSheet("color: #d4d4d4; font-weight: bold; margin-top: 10px;")
        if hasattr(self, 'lbl_freq'): self.lbl_freq.setStyleSheet("color: #d4d4d4; font-weight: bold; margin-top: 10px;")

        self.set_sim_labels_color("#9cdcfe")

    def apply_light_theme(self):
        self.centralwidget.setStyleSheet("""
            QWidget { 
                background-color: #f3f3f3; 
                color: #202020; 
                font-family: 'Cascadia Code'; 
            }
        
        /* Pestañas */
            QTabWidget::pane { border: 1px solid #cccccc; background-color: #ffffff; border-radius: 8px; }
            QTabBar::tab { background: #e6e6e6; color: #333; padding: 10px 18px; border-radius: 6px; margin-right: 2px; }
            QTabBar::tab:selected { background: #007acc; color: white; }

        /* Forzar color negro en etiquetas de títulos y variables */
            QLabel { color: #202020; background: transparent; }
        
        /* Entradas de texto */
            QLineEdit { 
                background-color: #ffffff; 
                color: #202020; 
                border: 1px solid #bfbfbf; 
                border-radius: 6px; 
                padding: 4px; 
                font-size: 14px;
            }

        /* Botones de información (los de la "i") */
            QPushButton { 
                background-color: #007acc; 
                color: white; 
                border-radius: 6px; 
                font-weight: bold; 
            }
            QPushButton:hover { background-color: #1e90ff; }

        /* Estilo del ComboBox */
            QComboBox {
                background-color: #ffffff;
                color: #202020;
                border: 1px solid #bfbfbf;
                border-radius: 6px;
            }
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                color: #202020;
                selection-background-color: #007acc;
            }
        """)

    # --- CORRECCIÓN DE COLORES ESPECÍFICOS ---
    # Título principal (SEPIC-sim Engine) - El actual es azul muy claro 
    # Busca la variable 'title' en tu setupUi y asegúrate de que sea accesible o cámbiale el color aquí
    
    # Cambiamos el color de los valores de simulación a un azul oscuro legible
        self.set_sim_labels_color("#0056b3") 
    
    # Cambiamos el color del valor del slider
        self.label_tiempo_valor.setStyleSheet("color: #0056b3; font-weight: bold;")
    
        self.theme_button.setText("☀️")
        self.current_theme = "light"

    def toggle_theme(self):
        if self.current_theme == "dark":
            self.apply_light_theme()
        else:
            self.apply_dark_theme()

    def set_sim_labels_color(self, color):
        """Aplica color solo si las etiquetas de simulación ya existen"""
        label_names = [
            "label_vin_sim", "label_vout_sim", "label_pout_sim",
            "label_rl_sim", "label_d_sim", "label_tsim_sim",
            "label_l1_sim", "label_l2_sim", "label_c1_sim", "label_c2_sim"
        ]

        for name in label_names:
            lbl = getattr(self, name, None)
            if lbl is not None:
                lbl.setStyleSheet(f"color: {color}; font-weight: bold;")

    #AYUDAAAAAA BOTON

    def mostrar_ayuda(self):
        texto_ayuda = (
            "🧭 <b>Guía rápida de uso del Simulador SEPIC</b><br><br>"
            "<b>DISEÑO</b><br>"
            "<ul>"
            "<li><b>Vin (V):</b> Voltaje de entrada (voltios).</li>"
            "<li><b>Vout (V):</b> Voltaje de salida deseado (voltios).</li>"
            "<li><b>Pout (W):</b> Potencia de salida esperada (vatios).</li>"
            "<li><b>ΔI (A):</b> Rizado de corriente en inductores (amperios).</li>"
            "<li><b>ΔV (V):</b> Rizado de voltaje en condensadores (voltios).</li>"
            "<li><b>Tiempo de simulación:</b> Ajusta el tiempo con el control deslizante (1 ms ... 1000 ms = 1 s).</li>"
            "</ul>"
            "<br>"
            "<b>SIMULACIÓN</b><br>"
            "<ul>"
            "<li><b>RL:</b> Resistencia de carga equivalente.</li>"
            "<li><b>Ciclo útil (D):</b> Duty cycle calculado.</li>"
            "<li><b>L1/L2/C1/C2:</b> Espacios reservados para futuros cálculos.</li>"
            "</ul>"
            "<b>AUTORES: Juan Pablo Briceño - Luis David Patarroyo - Oscar Mauricio Hernandez </b><br>"

        )

        msg = QtWidgets.QMessageBox()
        msg.setWindowTitle("Ayuda — Simulador SEPIC")
        msg.setIcon(QtWidgets.QMessageBox.Information)
        msg.setTextFormat(QtCore.Qt.RichText)
        msg.setText(texto_ayuda)
        msg.setStandardButtons(QtWidgets.QMessageBox.Ok)
        msg.exec_()