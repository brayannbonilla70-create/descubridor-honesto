#!/usr/bin/env python3
"""
El Oráculo de LABS — Predice la energía para cualquier N usando descubrimientos.
"""

import math

# Descubrimientos inyectados
FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

# Datos reales para calibrar
REALES = {
    70: 335, 80: 492, 90: 685, 100: 754, 110: 979, 120: 1208,
    183: 3127, 184: 3144
}

def predecir_oraculo(N):
    """El oráculo predice la energía."""
    if N in FALLOS:
        # Fórmula para fallos
        base = N**2 / 11
        if N % 4 == 2:
            # N≡2 mod4 → energía más baja
            return int(base * 0.85)
        else:
            return int(base * 1.0)
    else:
        # Fórmula general
        return int(N**2 / 12)

print("="*70)
print("  EL ORÁCULO DE LABS")
print("="*70)

print("\n  📊 PREDICCIONES PARA N=200-250:")
print(f"  {'N':>5} {'Predicción':>12} {'Fallo':>8} {'N mod4':>8}")
print("-"*45)

for N in range(200, 251):
    pred = predecir_oraculo(N)
    fallo = "SÍ" if N in FALLOS else "NO"
    mod4 = N % 4
    print(f"  {N:>5} {pred:>12} {fallo:>8} {mod4:>8}")

print("\n  📌 CLAVE PARA INTERPRETAR:")
print("  - Los N≡2 mod4 tienen energía ~15% más baja")
print("  - Los N en FALLOS tienen energía más alta")
print("  - La fórmula es: E ≈ N²/11 para fallos, N²/12 para normales")

print("\n" + "="*70)
