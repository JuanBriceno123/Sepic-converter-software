# ==========================
# SEPIC Converter Model 
# ==========================
import math
import numpy as np
from component_values import ajustar_lista_componentes # Asume que esta función existe en tu directorio

class SepicModel:
    def __init__(self, vin, vout, pout, delta_i, delta_v, frecuencia):
        self.vin = vin
        self.vout = vout
        self.pout = pout
        self.delta_i = delta_i  # Debe ingresarse como fracción (ej. 0.4 para 40%)
        self.delta_v = delta_v  # Debe ingresarse como fracción (ej. 0.02 para 2%)
        self.frecuencia = frecuencia  # Hz

        # Variables para amortiguamiento (Resistencia DC (DCR) de los inductores)
        self.RL1_par = 0.05
        self.RL2_par = 0.05
        
        # Calcular variables básicas
        self.duty_cycle = self._calc_duty_cycle()
        self.iout = self._calc_iout()
        self.rl = self._calc_rl()

    # === Relaciones principales ===
    def _calc_duty_cycle(self):
        # D = Vout / (Vout + Vin)
        return self.vout / (self.vout + self.vin)

    def _calc_iout(self):
        return self.pout / self.vout

    def _calc_rl(self):
        return (self.vout ** 2) / self.pout

    # === Inductores (L1 y L2) ===
    def calc_inductor(self):
        """Cálculo de L1 y L2 usando la corriente promedio y el porcentaje de rizado"""
        i_l1_avg = self.pout / self.vin
        delta_i_l1 = i_l1_avg * self.delta_i 
        
        L = (self.duty_cycle * self.vin) / (self.frecuencia * delta_i_l1) 
        return L

    # === Capacitor de acoplamiento C1 ===
    def calc_c1(self):
        """Cálculo de C1 asumiendo un rizado de voltaje interno del 10% de Vin"""
        delta_v_c1 = self.vin * 0.1 
        C1 = (self.iout * self.duty_cycle) / (self.frecuencia * delta_v_c1)
        return C1

    # === Capacitor de salida C2 ===
    def calc_c2(self):
        """Cálculo de C2 utilizando el rizado de salida exigido"""
        delta_v_out = self.vout * self.delta_v 
        C2 = (self.iout * self.duty_cycle) / (self.frecuencia * delta_v_out* 0.5)
        return C2
    
    def calcular_componentes(self):
        # 1. Agrupar cálculos nominales
        nominales = {
            "L1": self.calc_inductor(),
            "C1": self.calc_c1(),
            "C2": self.calc_c2()
        }
        nominales["L2"] = nominales["L1"] # Mantener lógica L2 = L1

        # 2. Ajustar todos a comercial en un solo paso
        comerciales = ajustar_lista_componentes(nominales)
        
        # 3. Retorno unificado
        return {
            "D": self.duty_cycle,
            "RL": self.rl,
            # Sufijos _nom para las etiquetas de la interfaz
            "L1_nom": nominales["L1"],
            "L2_nom": nominales["L2"],
            "C1_nom": nominales["C1"],
            "C2_nom": nominales["C2"],
            # Claves originales para que la simulación use comerciales cuando se le pida
            "L1": comerciales["L1"], 
            "L2": comerciales["L2"], 
            "C1": comerciales["C1"], 
            "C2": comerciales["C2"], 
            "RL1_par": self.RL1_par, 
            "RL2_par": self.RL2_par, 
        }
    # ==========================
    # Simulación temporal (RK4)
    # ==========================
    def simular_respuesta(self, tiempo_total_s, usar_comerciales=False, progress_callback=None, cancel_flag=None, pasos_por_periodo=150):
        
        periodo = 1 / self.frecuencia
        dt = periodo / pasos_por_periodo
        n_pasos = int(tiempo_total_s / dt)

        # Obtener parámetros
        valores = self.calcular_componentes()
        #Si usa comerciales.
        if usar_comerciales:
            L1 = valores["L1"]
            L2 = valores["L2"]
            C1 = valores["C1"]
            C2 = valores["C2"]
        else: #nominales
            L1 = valores["L1_nom"]
            L2 = valores["L2_nom"]
            C1 = valores["C1_nom"]
            C2 = valores["C2_nom"]
        #Los demas valores no cambian.    
        D = valores["D"]
        RL = valores["RL"]
        RL1_par = valores["RL1_par"]
        RL2_par = valores["RL2_par"]
        
        # Estado inicial: [iL1, vC1, iL2, vC2]
        estado = np.zeros(4, dtype=np.float64)
        historial = np.zeros((n_pasos, 5), dtype=np.float64)
        t = np.linspace(0, tiempo_total_s, n_pasos)

        # --------------------------------------------------------------------------
        # Ecuaciones Diferenciales de Estado del Convertidor SEPIC
        # --------------------------------------------------------------------------
        def derivadas_on(x):
            iL1, vC1, iL2, vC2 = x
            # Switch cerrado: L1 se carga con Vin, C1 se descarga en L2
            diL1 = (self.vin - iL1 * RL1_par) / L1          
            dvC1 = (-iL2) / C1
            diL2 = (vC1 - iL2 * RL2_par) / L2               
            dvC2 = (-vC2 / RL) / C2
            return np.array([diL1, dvC1, diL2, dvC2])

        def derivadas_off(x):
            iL1, vC1, iL2, vC2 = x
            # Switch abierto: L1 y L2 se descargan hacia C1, C2 y la carga
            diL1 = (self.vin - vC1 - vC2 - iL1 * RL1_par) / L1
            dvC1 = iL1 / C1
            diL2 = (-vC2 - iL2 * RL2_par) / L2
            dvC2 = (iL1 + iL2 - vC2 / RL) / C2
            return np.array([diL1, dvC1, diL2, dvC2])
        # --------------------------------------------------------------------------

        # Simulación RK4
        for i in range(n_pasos):
            if cancel_flag and cancel_flag.is_set():
                break
            
            # Selección modo (ON/OFF) basado en el ciclo de trabajo
            if (i % pasos_por_periodo) < (pasos_por_periodo * D):
                f = derivadas_on
            else:
                f = derivadas_off

            # Integración RK4
            k1 = dt * f(estado)
            k2 = dt * f(estado + 0.5 * k1)
            k3 = dt * f(estado + 0.5 * k2)
            k4 = dt * f(estado + k3)
            estado += (k1 + 2 * k2 + 2 * k3 + k4) / 6

            # Guardar resultados
            iL1, vC1, iL2, vC2 = estado
            historial[i] = [t[i], iL1, iL2, vC1, vC2]

            # Actualizar progreso sin división por cero
            if progress_callback and i % max(1, n_pasos // 50) == 0:
                progress_callback(int((i / n_pasos) * 100))

        if progress_callback:
            progress_callback(100)

        return historial
    