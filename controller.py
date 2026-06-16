# ==============================
#  controller.py 
# ==============================
from PyQt5 import QtWidgets, QtCore
from sepic_model import SepicModel
from simulacion_window import SimulacionGrafica
from progress_dialog import ProgressDialog
from ui_utils import Mensajes  # Importación de la clase de utilidades
import threading

class SimulationWorker(QtCore.QThread):
    """Hilo secundario para ejecutar la simulación numérica."""
    finished = QtCore.pyqtSignal(object)
    progress = QtCore.pyqtSignal(int)

    def __init__(self, model, tsim, cancel_event, usar_comerciales=False):
        super().__init__()
        self.model = model
        self.tsim = tsim
        self.cancel_event = cancel_event
        self.usar_comerciales = usar_comerciales

    def run(self):
        try:
            resultados = self.model.simular_respuesta(
                tiempo_total_s=self.tsim,
                usar_comerciales=self.usar_comerciales,
                progress_callback=self.progress.emit,
                cancel_flag=self.cancel_event
            )
            if not self.cancel_event.is_set():
                self.finished.emit(resultados)
            else:
                self.finished.emit(None)
        except Exception as e:
            print(f"Error en la simulacion: {e}")
            self.finished.emit(None)

class SimulationController:
    def __init__(self, ui):
        self.ui = ui
        self.sim_worker = None
        self.progress_dialog = None
        self.ventana_resultados = None  
        self.modo_actual = "Nominal"

    def ejecutar_diseno(self):
        self.modo_actual = "Nominal"
        self._iniciar_proceso_simulacion(usar_comerciales=False)

    def simular_valores_comerciales(self):
        self.modo_actual = "Comercial"
        self._iniciar_proceso_simulacion(usar_comerciales=True)

    def _iniciar_proceso_simulacion(self, usar_comerciales):
        try:
            vin = self._get_input(self.ui.input_vin, "Vin")
            vout = self._get_input(self.ui.input_vout, "Vout")
            pout = self._get_input(self.ui.input_pout, "Pout")
            delta_i = self._get_input(self.ui.input_delta_i, "ΔI")
            delta_v = self._get_input(self.ui.input_delta_v, "ΔV")
            fs = self._obtener_frecuencia()

            model = SepicModel(vin, vout, pout, delta_i, delta_v, fs)
            resultados = model.calcular_componentes()
            self._mostrar_resultados(resultados, vin, vout, pout)

            tsim = self.ui.slider_tiempo.value() / 1000.0
            self.ui.label_tsim_sim.setText(f"{tsim:.3f} s ({self.modo_actual})")

            cancel_event = threading.Event()
            self.progress_dialog = ProgressDialog()
            self.sim_worker = SimulationWorker(model, tsim, cancel_event, usar_comerciales)

            self.sim_worker.progress.connect(self.progress_dialog.set_progress)
            self.progress_dialog.cancel_requested.connect(cancel_event.set)
            self.sim_worker.finished.connect(lambda data: self._on_sim_done(data, cancel_event))

            self.sim_worker.start()
            self.progress_dialog.exec_()

        except ValueError as e:
            # ---> DELEGACIÓN ABSOLUTA: ui_utils se encarga de todo el procesamiento del error
            Mensajes.mostrar_error_validacion(e)
            
        except Exception as e:
            Mensajes.error("Error en simulación", "Ocurrió un problema inesperado al simular.", detalles=str(e))

    def _on_sim_done(self, data, cancel_event):
        if self.progress_dialog:
            self.progress_dialog.close()

        if data is not None and not cancel_event.is_set():
            titulo = f"Simulación SEPIC - Modo {self.modo_actual}"
            self.ventana_resultados = SimulacionGrafica(data, titulo=titulo)
            self.ventana_resultados.show()

    def _get_input(self, field, name):
        text = field.text().strip()
        if not text:
            raise ValueError(f"⚠️ Debe ingresar un valor para el parámetro {name}.")
        return float(text)

    def _obtener_frecuencia(self):
        if hasattr(self.ui, "input_freq_manual") and self.ui.input_freq_manual.text().strip():
            return float(self.ui.input_freq_manual.text()) * 1e3
        elif hasattr(self.ui, "freq_selector"):
            opcion = self.ui.freq_selector.currentIndex()
            return [20e3, 80e3, 150e3][opcion]
        return 20e3

    def _mostrar_resultados(self, res, vin, vout, pout):
        ui = self.ui
        ui.label_vin_sim.setText(f"{vin:.2f} V")
        ui.label_vout_sim.setText(f"{vout:.2f} V")
        ui.label_pout_sim.setText(f"{pout:.2f} W")
        ui.label_rl_sim.setText(f"{res['RL']:.2f} Ω")
        ui.label_d_sim.setText(f"{res['D'] * 100:.2f} %")
        ui.label_l1_sim.setText(f"Nom: {res['L1_nom']*1e6:.1f}µH | Com: {res['L1']*1e6:.1f}µH")
        ui.label_l2_sim.setText(f"Nom: {res['L2_nom']*1e6:.1f}µH | Com: {res['L2']*1e6:.1f}µH")
        ui.label_c1_sim.setText(f"Nom: {res['C1_nom']*1e6:.1f}µF | Com: {res['C1']*1e6:.1f}µF")
        ui.label_c2_sim.setText(f"Nom: {res['C2_nom']*1e6:.1f}µF | Com: {res['C2']*1e6:.1f}µF")