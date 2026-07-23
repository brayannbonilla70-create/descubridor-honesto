#!/usr/bin/env python3
"""
Analizar las secuencias óptimas encontradas.
Buscar patrones estructurales.
"""

import os
import json
import glob
from collections import Counter

print("="*70)
print("  ANÁLISIS DE SECUENCIAS ÓPTIMAS")
print("="*70)

# Cargar todas las secuencias
secuencias = {}
for N in [70, 80, 90, 100, 110, 120]:
    path = f'mejor_N{N}.json'
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            secuencias[N] = {
                'E': data['E'],
                'seq': data['seq'],
                'F': data['F']
            }

for N, data in sorted(secuencias.items()):
    seq = data['seq']
    E = data['E']
    F = data['F']
    
    # Estadísticas de la secuencia
    n = len(seq)
    unos = seq.count('+')
    ceros = seq.count('-')
    densidad = unos / n
    
    # Rachas
    rachas = []
    actual = seq[0]
    largo = 1
    for c in seq[1:]:
        if c == actual:
            largo += 1
        else:
            rachas.append(largo)
            actual = c
            largo = 1
    rachas.append(largo)
    
    # Simetría
    es_simetrica = seq == seq[::-1]
    es_antisimetrica = all(seq[i] != seq[n-1-i] for i in range(n//2))
    
    print(f"\n  N={N} (E={E}, F={F:.4f})")
    print(f"    Longitud: {n}")
    print(f"    Densidad: {densidad:.3f} (+:{unos}, -:{ceros})")
    print(f"    Racha máxima: {max(rachas)}")
    print(f"    Racha media: {sum(rachas)/len(rachas):.2f}")
    print(f"    Simétrica: {es_simetrica}")
    print(f"    Antisimétrica: {es_antisimetrica}")
    print(f"    Secuencia: {seq[:50]}..." if n > 50 else f"    Secuencia: {seq}")

print("\n" + "="*70)
