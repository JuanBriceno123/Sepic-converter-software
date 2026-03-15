import sys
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
