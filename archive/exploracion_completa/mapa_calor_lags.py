#!/usr/bin/env python3
"""
Mapa de calor de correlaciones entre lags en LABS.
Revela la estructura interna del paisaje.
"""

import os
import json
import numpy as np
from collections import Counter

print("="*70)
print("  MAPA DE CALOR DE CORRELACIONES ENTRE LAGS")
print("="*70)

def calcular_C(s):
    n = len(s)
    C = [0]*n
    for k in range(1,n):
        C[k] = sum(s[i]*s[i+k] for i in range(n-k))
    return C

# Cargar todas las secuencias disponibles
secuencias = []
for N in [70, 80, 90, 100, 110, 120]:
    path = f'mejor_N{N}.json'
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            seq_str = data['seq']
            s = [1 if c=='+' else -1 for c in seq_str]
            secuencias.append((N, s))

if not secuencias:
    print("  No se encontraron secuencias")
    exit()

print(f"  Analizando {len(secuencias)} secuencias")

# Calcular C para cada secuencia
Cs = []
Ns = []
for N, s in secuencias:
    Cs.append(calcular_C(s))
    Ns.append(N)

N_len = len(secuencias[0][1])
print(f"  Longitud de secuencias: {N_len}")

# Correlaciones entre lags (usando todas las secuencias)
correlaciones = np.zeros((N_len, N_len))
for i in range(1, N_len):
    for j in range(1, N_len):
        vals_i = [C[i] for C in Cs]
        vals_j = [C[j] for C in Cs]
        if len(vals_i) > 1:
            corr = np.corrcoef(vals_i, vals_j)[0,1]
            correlaciones[i,j] = corr if not np.isnan(corr) else 0

# Encontrar lags más correlacionados
print("\n  TOP 10 PARES DE LAGS CORRELACIONADOS:")
pares = []
for i in range(1, N_len):
    for j in range(i+1, N_len):
        if abs(correlaciones[i,j]) > 0.5:
            pares.append((abs(correlaciones[i,j]), i, j, correlaciones[i,j]))
pares.sort(reverse=True)

for corr, i, j, val in pares[:15]:
    print(f"    C_{i:2d} ↔ C_{j:2d}: r={val:+.3f}")

# Lags más influyentes (conectados a otros)
influencia = np.sum(np.abs(correlaciones), axis=0)
top_lags = sorted(range(1, N_len), key=lambda k: -influencia[k])[:10]
print(f"\n  LAGS MÁS INFLUYENTES (conectados a otros):")
for k in top_lags:
    print(f"    C_{k:2d}: influencia={influencia[k]:.2f}")

# ¿Hay estructura de bloque?
print("\n  ESTRUCTURA DE BLOQUES DETECTADA:")
bloques = []
for i in range(1, N_len):
    for j in range(i+1, min(i+5, N_len)):
        if abs(correlaciones[i,j]) > 0.6:
            bloques.append((i, j))
if bloques:
    print(f"    Pares adyacentes con alta correlación (>0.6): {bloques[:10]}")
else:
    print("    No se detectaron bloques claros")

print("\n" + "="*70)
