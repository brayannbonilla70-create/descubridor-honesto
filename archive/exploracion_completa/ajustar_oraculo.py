#!/usr/bin/env python3
"""
🔧 AJUSTE DEL ORÁCULO
Refina la predicción para N≡2 mod4 basado en N=186.
"""

import json
import os
import math

# Datos reales para calibrar
REALES = {}
for N in [183, 184, 185, 186, 187, 188, 189]:
    path = f"mejor_N{N}.json"
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            REALES[N] = data['E']

# Función oráculo original
def oraculo_original(N):
    if N in [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
             145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
             188, 189, 191, 192, 193, 195, 196, 197, 199]:
        return int(N**2 / 11)
    else:
        return int(N**2 / 12)

# Función oráculo ajustada
def oraculo_ajustado(N):
    base = oraculo_original(N)
    
    # Ajuste para N≡2 mod4 (basado en N=186)
    if N % 4 == 2 and N >= 186:
        # N=186: original=2883, real=3189 → +306 (10.6%)
        # Factor de corrección: 1.106
        return int(base * 1.106)
    
    # Ajuste para N grandes (≥183)
    if N >= 183:
        # Corrección general basada en tendencia
        return int(base * 1.02)
    
    return base

print("=" * 70)
print("  🔧 AJUSTE DEL ORÁCULO")
print("=" * 70)

print("\n  📊 COMPARACIÓN DE PREDICCIONES:")
print(f"  {'N':>5} {'Original':>12} {'Ajustado':>12} {'Real':>10} {'Error Original':>16} {'Error Ajustado':>16}")
print("-" * 80)

for N in range(183, 190):
    orig = oraculo_original(N)
    ajust = oraculo_ajustado(N)
    real = REALES.get(N)
    
    if real:
        err_orig = (real - orig) / orig * 100
        err_ajust = (real - ajust) / ajust * 100
        print(f"  {N:>5} {orig:>12} {ajust:>12} {real:>10} {err_orig:>+15.1f}% {err_ajust:>+15.1f}%")

print("\n  📌 PREDICCIONES AJUSTADAS PARA N=190-199:")
print(f"  {'N':>5} {'Original':>12} {'Ajustado':>12} {'N mod 4':>10}")
print("-" * 50)

for N in range(190, 200):
    orig = oraculo_original(N)
    ajust = oraculo_ajustado(N)
    mod4 = N % 4
    print(f"  {N:>5} {orig:>12} {ajust:>12} {mod4:>10}")

print("\n" + "=" * 70)
