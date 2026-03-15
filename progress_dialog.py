# progress_dialog.py
from PyQt5 import QtWidgets, QtCore

class ProgressDialog(QtWidgets.QDialog):
    cancel_requested = QtCore.pyqtSignal()

    def __init__(self, parent=None, titulo="Simulando SEPIC..."):
        super().__init__(parent)
        self.setWindowTitle(titulo)
        self.setModal(True)
        self.resize(400, 120)

        layout = QtWidgets.QVBoxLayout(self)
        self.label = QtWidgets.QLabel("Ejecutando simulación numérica...")
        layout.addWidget(self.label)

        self.progress_bar = QtWidgets.QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.cancel_button = QtWidgets.QPushButton("Cancelar")
        self.cancel_button.clicked.connect(self._emit_cancel)
        layout.addWidget(self.cancel_button)

        self._cancelled = False

    def _emit_cancel(self):
        self._cancelled = True
        self.cancel_requested.emit()

    def is_cancelled(self):
        return self._cancelled

    def set_progress(self, percent):
        self.progress_bar.setValue(int(percent))
