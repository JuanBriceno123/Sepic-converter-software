# ==========================
#  COMPONENT_VALUES.PY
# ==========================
# Ajuste de componentes a valores comerciales (Serie E12)
# Retorna valores numéricos, no texto

import math

# --- Serie E12 base ---
E12_SERIE = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]

def ajustar_a_comercial(valor):
    """
    Ajusta un valor dado (en H o F) al valor comercial más cercano
    de la serie E12. Devuelve un valor numérico, no un string.
    """
    if valor <= 0 or math.isnan(valor):
        return 0.0

    # Calcular década (potencia de 10 más cercana)
    decada = 10 ** math.floor(math.log10(valor))
    base = valor / decada

    # Buscar la cifra base más cercana dentro de la serie E12
    cercano = min(E12_SERIE, key=lambda x: abs(x - base))

    # Devolver el valor ajustado (numérico)
    return cercano * decada


def ajustar_lista_componentes(valores):
    """
    Recibe un diccionario con componentes y devuelve uno nuevo con todos ajustados
    Ejemplo:
      entrada = {"L1": 3.28e-6, "C1": 4.6e-6}
      salida = {"L1": 3.3e-6, "C1": 4.7e-6}
    """
    ajustados = {}
    for nombre, valor in valores.items():
        ajustados[nombre] = ajustar_a_comercial(valor)
    return ajustados
