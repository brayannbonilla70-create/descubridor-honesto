#!/usr/bin/env python3
"""
Analizar simetría en las secuencias.
"""

import os
import json

print("="*70)
print("  ANÁLISIS DE SIMETRÍA EN SECUENCIAS")
print("="*70)

def es_antisimetrica(seq):
    n = len(seq)
    for i in range(n//2):
        if seq[i] == seq[n-1-i]:
            return False
    return True

def es_simetrica(seq):
    return seq == seq[::-1]

def densidad(seq):
    return seq.count('+') / len(seq)

for N in [70, 80, 90, 100, 110, 120]:
    path = f'mejor_N{N}.json'
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            seq = data['seq']
            print(f"\n  N={N}:")
            print(f"    Longitud: {len(seq)}")
            print(f"    Densidad: {densidad(seq):.3f}")
            print(f"    Simétrica: {es_simetrica(seq)}")
            print(f"    Antisimétrica: {es_antisimetrica(seq)}")
            # Mostrar primeros 20 caracteres
            print(f"    Secuencia: {seq[:20]}..." if len(seq)>20 else f"    Secuencia: {seq}")

print("\n" + "="*70)
