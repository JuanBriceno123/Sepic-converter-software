import sys
import os
from PyQt5 import QtWidgets, QtGui
from ui_main import Ui_MainWindow
from controller import SimulationController

def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("Simulador SEPIC")
    app.setWindowIcon(QtGui.QIcon()) #Para ponerlo cmo icono

    # Ajustes de fuente base
    fuente = QtGui.QFont("Cascadia Code", 10)
    app.setFont(fuente)

    # Crear ventana principal
    MainWindow = QtWidgets.QMainWindow()
    ui = Ui_MainWindow()
    ui.setupUi(MainWindow)

    # Controlador principal
    controller = SimulationController(ui)
    ui.button_ejecutar.clicked.connect(controller.ejecutar_diseno)
    ui.button_simular_comercial.clicked.connect(controller.simular_valores_comerciales)

    # Mostrar interfaz
    MainWindow.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
#Para cargar las imagenes en el ejecutable 
def resource_path(relative_path):
    """ Obtiene la ruta absoluta de los recursos, compatible con PyInstaller """
    try:
        # PyInstaller crea una carpeta temporal y guarda la ruta en _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)