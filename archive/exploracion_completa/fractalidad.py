#!/usr/bin/env python3
"""
¿Es el paisaje de LABS fractal?
Analiza la distribución de cuencas.
"""

import os
import json
import math
from collections import Counter

print("="*70)
print("  FRACTALIDAD DEL PAISAJE DE LABS")
print("="*70)

# Datos de cuencas (de experimentos anteriores)
cuencas_data = {
    70: {'cuencas': 16, 'rango': [359, 487]},
    80: {'cuencas': 32, 'rango': [436, 636]},
    90: {'cuencas': 21, 'rango': [661, 829]},
    100: {'cuencas': 37, 'rango': [786, 1010]},
    110: {'cuencas': 29, 'rango': [1003, 1243]},
    120: {'cuencas': 50, 'rango': [1240, 1492]},
}

print("\n  📊 ANÁLISIS DE ESCALADO:")

# Ley de potencia: cuencas ~ N^α
Ns = sorted(cuencas_data.keys())
Cs = [cuencas_data[N]['cuencas'] for N in Ns]

# Calcular exponente α
log_Ns = [math.log(N) for N in Ns]
log_Cs = [math.log(C) for C in Cs]

n = len(Ns)
sum_logN = sum(log_Ns)
sum_logC = sum(log_Cs)
sum_logN2 = sum(x**2 for x in log_Ns)
sum_logNC = sum(log_Ns[i] * log_Cs[i] for i in range(n))

alpha = (n * sum_logNC - sum_logN * sum_logC) / (n * sum_logN2 - sum_logN**2)
beta = (sum_logC - alpha * sum_logN) / n

print(f"\n  📐 Ley de potencia: cuencas(N) ≈ {math.exp(beta):.2f} × N^{alpha:.3f}")
print(f"     α = {alpha:.3f}")

if abs(alpha - 0.5) < 0.1:
    print("     ✅ El paisaje tiene dimensión fractal ~0.5 (¡interesante!)")
elif alpha < 0.5:
    print("     El paisaje es sub-fractal (menos complejo que lo esperado)")
else:
    print("     El paisaje es super-fractal (más complejo que lo esperado)")

# Análisis de gaps entre cuencas
print("\n  📊 GAPS ENTRE CUENCAS:")

for N in [70, 80, 90, 100, 110, 120]:
    path = f'cuencas_N{N}_extremo.json'
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            distribucion = data.get('distribucion_completa', [])
            if distribucion:
                energies = [e for e, _ in distribucion]
                gaps = [energies[i+1] - energies[i] for i in range(len(energies)-1)]
                print(f"\n  N={N}: {len(energies)} cuencas")
                print(f"    Gaps: {gaps[:5]}..." if len(gaps)>5 else f"    Gaps: {gaps}")
                if gaps:
                    print(f"    Gap promedio: {sum(gaps)/len(gaps):.1f}")
                    print(f"    Gap máximo: {max(gaps)}")

print("\n" + "="*70)
