# ==============================
#  ui_utils.py
# ==============================
from PyQt5 import QtWidgets

class Mensajes:
    """
    Clase utilitaria para manejar ventanas emergentes de forma centralizada.
    """

    @staticmethod
    def error(titulo, mensaje, detalles=None):
        """Muestra una ventana emergente de error crítico."""
        msg = QtWidgets.QMessageBox()
        msg.setIcon(QtWidgets.QMessageBox.Critical)
        msg.setWindowTitle(titulo)
        msg.setText(f"<b>{mensaje}</b>")
        if detalles:
            msg.setInformativeText(detalles)
        msg.setStandardButtons(QtWidgets.QMessageBox.Ok)
        msg.exec_()

    @staticmethod
    def advertencia(titulo, mensaje):
        """Muestra una ventana emergente de advertencia."""
        msg = QtWidgets.QMessageBox()
        msg.setIcon(QtWidgets.QMessageBox.Warning)
        msg.setWindowTitle(titulo)
        msg.setText(mensaje)
        msg.setStandardButtons(QtWidgets.QMessageBox.Ok)
        msg.exec_()

    @staticmethod
    def info(titulo, mensaje):
        """Muestra una ventana emergente informativa."""
        msg = QtWidgets.QMessageBox()
        msg.setIcon(QtWidgets.QMessageBox.Information)
        msg.setWindowTitle(titulo)
        msg.setText(mensaje)
        msg.setStandardButtons(QtWidgets.QMessageBox.Ok)
        msg.exec_()

    @staticmethod
    def mostrar_error_validacion(error_excepcion):
        """
        Recibe un ValueError de Python, traduce los mensajes nativos en inglés 
        al español y muestra la alerta automáticamente.
        """
        msg_original = str(error_excepcion)
        
        # Detectar el error nativo de conversión float de Python (ej: '1.01,8')
        if "could not convert string to float" in msg_original:
            valor_incorrecto = msg_original.split(":")[-1].strip()
            msg_amigable = f"El valor ingresado {valor_incorrecto} no es correcto. Por favor, use solo números y un punto (.) para los decimales."
        else:
            # Si es el mensaje personalizado de campo vacío que viene del controlador
            msg_amigable = msg_original

        # Lanza la advertencia centralizada
        Mensajes.advertencia("Entrada inválida", msg_amigable)