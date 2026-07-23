#!/usr/bin/env python3
"""
🔧 REFINAR DESCUBRIMIENTOS
Analiza los datos reales y ajusta las fórmulas.
"""

import json
import os
import math

# === DATOS REALES ===
REALES = {}
for N in [183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199]:
    path = f"mejor_N{N}.json"
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            REALES[N] = data['E']

# === PREDICCIONES ===
def predecir_oraculo(N):
    if N in [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
             145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
             188, 189, 191, 192, 193, 195, 196, 197, 199]:
        return int(N**2 / 11)
    else:
        return int(N**2 / 12)

print("=" * 70)
print("  🔧 REFINAR DESCUBRIMIENTOS")
print("=" * 70)

print("\n  📊 COMPARACIÓN PREDICCIÓN vs REALIDAD:")
print(f"  {'N':>5} {'Predicción':>12} {'Real':>10} {'Diferencia':>12} {'Error %':>10}")
print("-" * 60)

total_error = 0
count = 0

for N in sorted(REALES.keys()):
    pred = predecir_oraculo(N)
    real = REALES[N]
    diff = real - pred
    pct = (diff / pred) * 100
    total_error += abs(diff)
    count += 1
    print(f"  {N:>5} {pred:>12} {real:>10} {diff:>+12} {pct:>+9.1f}%")

if count > 0:
    avg_error = total_error / count
    print(f"\n  📊 ERROR PROMEDIO: {avg_error:.0f} unidades")
    print(f"  📊 PRECISIÓN: {100 - (avg_error / 3000 * 100):.1f}%")

print("\n" + "=" * 70)
