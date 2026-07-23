#!/usr/bin/env python3
"""
🔮 EL ORÁCULO EN VIVO
Predice los resultados de N=185-199 antes de que terminen.
"""

import math
import json
import os
import time

# === DESCUBRIMIENTOS ===
FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

# Datos reales (para calibrar)
REALES = {
    183: 3127,
    184: 3144,
}

def predecir_oraculo(N):
    if N in FALLOS:
        base = N**2 / 11
        if N % 4 == 2:
            return int(base * 0.85)
        return int(base * 1.0)
    return int(N**2 / 12)

def factor_mejora(N):
    """Factor de mejora esperado basado en tendencia."""
    if N in FALLOS:
        if N % 4 == 0:
            return 0.92  # 8% de mejora esperada
        elif N % 4 == 1:
            return 0.90  # 10% de mejora esperada
        else:  # N % 4 == 3
            return 0.88  # 12% de mejora esperada
    return 1.0

print("=" * 70)
print("  🔮 EL ORÁCULO EN VIVO")
print("  Prediciendo N=185-199...")
print("=" * 70)

print("\n  📊 PREDICCIONES:")
print(f"  {'N':>5} {'Predicción':>12} {'Mejora esperada':>16} {'N mod 4':>10}")
print("-" * 55)

for N in range(185, 200):
    pred = predecir_oraculo(N)
    mejora = factor_mejora(N)
    mod4 = N % 4
    
    # Calcular mejora esperada sobre la referencia
    ref = int(N**2 / 11) if N in FALLOS else int(N**2 / 12)
    mejora_esperada = int(ref * (1 - mejora)) if N in FALLOS else 0
    
    print(f"  {N:>5} {pred:>12} {mejora_esperada:>16} {mod4:>10}")

print("\n" + "=" * 70)
print("  🎯 PREDICCIONES DESTACADAS:")
print("=" * 70)

# Destacar N≡2 mod4 (los que deberían ser más bajos)
print("\n  N≡2 mod4 (ENERGÍA MÁS BAJA ESPERADA):")
for N in range(185, 200):
    if N % 4 == 2:
        pred = predecir_oraculo(N)
        print(f"    N={N}: E≈{pred} (min_salto=8)")

print("\n  N≢2 mod4 (ENERGÍA MÁS ALTA ESPERADA):")
for N in range(185, 200):
    if N % 4 != 2:
        pred = predecir_oraculo(N)
        print(f"    N={N}: E≈{pred} (min_salto=4)")

print("\n" + "=" * 70)
print("  ⏳ ESPERANDO RESULTADOS REALES...")
print("  Cuando terminen, compararemos con las predicciones.")
print("=" * 70)

# Monitorear resultados reales
print("\n  📊 RESULTADOS REALES (actualizando):")
while True:
    for N in range(185, 200):
        path = f"mejor_N{N}.json"
        if os.path.exists(path):
            with open(path) as f:
                data = json.load(f)
                E = data['E']
                pred = predecir_oraculo(N)
                diff = E - pred
                pct = (diff / pred) * 100
                print(f"    N={N}: real={E}  pred={pred}  diff={diff:+d} ({pct:+.1f}%)")
    time.sleep(30)
