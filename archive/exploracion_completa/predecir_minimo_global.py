#!/usr/bin/env python3
"""
Predecir el mínimo global para N usando los descubrimientos inyectados.
"""

import math

# Descubrimientos conocidos
FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

# Datos reales (de la escalera definitiva hasta ahora)
DATOS_REALES = {
    183: 3127,
    184: 3144,
}

# Función para predecir el mínimo global
def predecir_minimo(N):
    # Si es fallo conocido, usar fórmula especial
    if N in FALLOS:
        # Fórmula basada en tendencia observada
        base = N**2 / 11
        return int(base * (1 + (N - 180) / 200))
    else:
        # Fórmula general
        return int(N**2 / 12)

print("="*70)
print("  PREDICCIÓN DE MÍNIMO GLOBAL")
print("="*70)

for N in range(183, 200):
    pred = predecir_minimo(N)
    real = DATOS_REALES.get(N, None)
    if real:
        error = (real - pred) / pred * 100
        print(f"  N={N}: pred={pred} real={real} error={error:+.1f}%")
    else:
        print(f"  N={N}: pred={pred} (pendiente)")

print("\n" + "="*70)
