# ==============================
#  controller.py 
# ==============================
from PyQt5 import QtWidgets, QtCore
from sepic_model import SepicModel
from simulacion_window import SimulacionGrafica
from progress_dialog import ProgressDialog
import threading


class SimulationWorker(QtCore.QThread):
    """
    Hilo secundario para ejecutar la simulación numérica del convertidor SEPIC.
    """
    finished = QtCore.pyqtSignal(object)
    progress = QtCore.pyqtSignal(int)      

    def __init__(self, model, tsim, cancel_event, usar_comerciales=False): 
        super().__init__()
        self.model = model
        self.tsim = tsim
        self.cancel_event = cancel_event
        self.usar_comerciales = usar_comerciales # Guardar estado

    def run(self):
        try:
            # Pasar el flag al modelo
            resultados = self.model.simular_respuesta(
            tiempo_total_s=self.tsim,
            usar_comerciales=self.usar_comerciales, # <--- ¡CLAVE!
            progress_callback=self.progress.emit,
            cancel_flag=self.cancel_event
            )
            if not self.cancel_event.is_set():
                self.finished.emit(resultados)
            else:
                self.finished.emit(None)
        except Exception as e:
            print (f"Error en la simulacion: {e}")
        self.finished.emit(None)
    
class SimulationController:
    """
    Controlador principal que conecta la interfaz gráfica con la lógica del modelo SEPIC.
    """
    def __init__(self, ui):
        self.ui = ui
        self.sim_worker = None
        self.progress_dialog = None

    # ==============================
    #   MÉTODO PRINCIPAL
    # ==============================
    def ejecutar_diseno(self):
        self.modo_actual = "Nominal"
        try:
            # --- Validación de entradas ---
            vin = self._get_input(self.ui.input_vin, "Vin")
            vout = self._get_input(self.ui.input_vout, "Vout")
            pout = self._get_input(self.ui.input_pout, "Pout")
            delta_i = self._get_input(self.ui.input_delta_i, "ΔI")
            delta_v = self._get_input(self.ui.input_delta_v, "ΔV")

            # --- Frecuencia de conmutación ---
            fs = self._obtener_frecuencia()

            # --- Crear modelo y calcular componentes ---
            model = SepicModel(vin, vout, pout, delta_i, delta_v, fs)
            resultados = model.calcular_componentes()

            # --- Mostrar resultados en interfaz ---
            self._mostrar_resultados(resultados, vin, vout, pout)

            # --- Obtener tiempo de simulación ---
            tsim = self.ui.slider_tiempo.value() / 1000.0
            self.ui.label_tsim_sim.setText(f"{tsim:.3f} s")

            # --- Inicializar ventana de progreso ---
            cancel_event = threading.Event()
            self.progress_dialog = ProgressDialog()
            self.sim_worker = SimulationWorker(model, tsim, cancel_event, usar_comerciales=False) #NOMINALES

            # --- Conexiones ---
            self.sim_worker.progress.connect(self.progress_dialog.set_progress)
            self.progress_dialog.cancel_requested.connect(cancel_event.set)
            self.sim_worker.finished.connect(lambda data: self._on_sim_done(data, cancel_event))

            # --- Iniciar simulación ---
            self.sim_worker.start()
            self.progress_dialog.exec_()

        except ValueError as e:
            QtWidgets.QMessageBox.warning(None, "Entrada inválida", str(e))
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Ocurrió un error inesperado:\n{e}")

#Parte para la simulacion con valores comerciales

    def simular_valores_comerciales(self):
        self.modo_actual = "Comercial"
        try:
            vin = self._get_input(self.ui.input_vin, "Vin")
            vout = self._get_input(self.ui.input_vout, "Vout")
            pout = self._get_input(self.ui.input_pout, "Pout")
            delta_i = self._get_input(self.ui.input_delta_i, "ΔI")
            delta_v = self._get_input(self.ui.input_delta_v, "ΔV")
            fs = self._obtener_frecuencia()

        # Crear modelo
            model = SepicModel(vin, vout, pout, delta_i, delta_v, fs)

        # Obtener componentes comerciales
            resultados = model.calcular_componentes()

        # Mostrar resultados en texto (Labels)
            self._mostrar_resultados(resultados, vin, vout, pout)

        # Iniciar el hilo de simulación (Igual que en ejecutar_diseno)
            tsim = self.ui.slider_tiempo.value() / 1000.0
            self.ui.label_tsim_sim.setText(f"{tsim:.3f} s (Modo Comercial)")

            cancel_event = threading.Event()
            self.progress_dialog = ProgressDialog()
            self.sim_worker = SimulationWorker(model, tsim, cancel_event, usar_comerciales = True) #COMERCIALES

            # Conexiones de señales
            self.sim_worker.progress.connect(self.progress_dialog.set_progress)
            self.progress_dialog.cancel_requested.connect(cancel_event.set)
            self.sim_worker.finished.connect(lambda data: self._on_sim_done(data, cancel_event))

            # Iniciar el hilo
            self.sim_worker.start()
            self.progress_dialog.exec_()

        except ValueError as e:
            QtWidgets.QMessageBox.warning(None, "Entrada inválida", str(e))
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error en simulación comercial:\n{e}")

    # ==============================
    #   MÉTODOS AUXILIARES
    # ==============================
    def _get_input(self, field, name):
        """
        Valida y obtiene el valor numérico de una entrada.
        """
        text = field.text().strip()
        if not text:
            raise ValueError(f"⚠️ Debe ingresar un valor para {name}.")
        return float(text)

    def _obtener_frecuencia(self):
        """
        Determina la frecuencia de conmutación (Hz) según la opción seleccionada o entrada manual.
        """
        if hasattr(self.ui, "input_freq_manual") and self.ui.input_freq_manual.text().strip():
            return float(self.ui.input_freq_manual.text()) * 1e3
        elif hasattr(self.ui, "freq_selector"):
            opcion = self.ui.freq_selector.currentIndex()
            return [20e3, 80e3, 150e3][opcion]
        return 20e3  # Valor por defecto 20KHz

    def _mostrar_resultados(self, resultados, vin, vout, pout):
        """
        Muestra los resultados en la pestaña de simulación.
        """
        ui = self.ui
        ui.label_vin_sim.setText(f"{vin:.2f} V")
        ui.label_vout_sim.setText(f"{vout:.2f} V")
        ui.label_pout_sim.setText(f"{pout:.2f} W")
        ui.label_rl_sim.setText(f"{resultados['RL']:.2f} Ω")
        ui.label_d_sim.setText(f"{resultados['D'] * 100:.2f} %")
        ui.label_l1_sim.setText(f"Nominal: {resultados['L1_nom']*1e6:.2f} µH  |  Comercial: {resultados['L1']*1e6:.2f} µH")
        ui.label_l2_sim.setText(f"Nominal: {resultados['L2_nom']*1e6:.2f} µH  |  Comercial: {resultados['L2']*1e6:.2f} µH")
        ui.label_c1_sim.setText(f"Nominal: {resultados['C1_nom']*1e6:.2f} µF  |  Comercial: {resultados['C1']*1e6:.2f} µF")
        ui.label_c2_sim.setText(f"Nominal: {resultados['C2_nom']*1e6:.2f} µF  |  Comercial: {resultados['C2']*1e6:.2f} µF")
#NOMBRE DE LA VENTANA DE SIMULACION      
    def _on_sim_done(self, data, cancel_event):
            """
            Cierra la barra de progreso y lanza la ventana de resultados con el título correcto.
            """
            if self.progress_dialog:
                QtCore.QTimer.singleShot(300, self.progress_dialog.close)

            if data is not None and not cancel_event.is_set():
                # DETERMINAR EL TÍTULO SEGÚN EL MODO GUARDADO
                    
                titulo = f"Simulación SEPIC - Modo {self.modo_actual}" 

            # Crear la ventana y pasarle el historial y el título
                ventana = SimulacionGrafica(data, titulo = titulo ) 
                ventana.exec_()