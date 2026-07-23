#!/usr/bin/env python3
"""
Buscar secuencias "hermanas" con estructuras similares pero diferente N.
"""

import os
import json
from collections import Counter

print("="*70)
print("  BÚSQUEDA DE SECUENCIAS HERMANAS")
print("="*70)

def extraer_patron(seq, longitud=4):
    """Extraer patrones de longitud fija."""
    return [seq[i:i+longitud] for i in range(len(seq)-longitud+1)]

# Cargar secuencias
secuencias = {}
for N in [70, 80, 90, 100, 110, 120]:
    path = f'mejor_N{N}.json'
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            secuencias[N] = data['seq']

print("\n  PATRONES REPETIDOS EN MÚLTIPLES N:")
patrones_globales = Counter()

for N, seq in secuencias.items():
    # Extraer todos los patrones de longitud 4
    for i in range(len(seq)-3):
        patron = seq[i:i+4]
        patrones_globales[patron] += 1

# Mostrar patrones más comunes
patrones_comunes = patrones_globales.most_common(20)
print(f"\n  TOP 20 PATRONES DE 4 BITS:")
for patron, count in patrones_comunes:
    print(f"    {patron}: aparece en {count} secuencias")

# Buscar patrones exclusivos de N≡2 mod4
print("\n  PATRONES EXCLUSIVOS DE N≡2 mod4:")
patrones_mod2 = Counter()
patrones_mod0 = Counter()

for N, seq in secuencias.items():
    mod4 = N % 4
    for i in range(len(seq)-3):
        patron = seq[i:i+4]
        if mod4 == 2:
            patrones_mod2[patron] += 1
        else:
            patrones_mod0[patron] += 1

# Patrones que solo aparecen en mod4=2
exclusivos_mod2 = set(patrones_mod2.keys()) - set(patrones_mod0.keys())
print(f"  Patrones exclusivos de N≡2 mod4: {len(exclusivos_mod2)} patrones")
for p in list(exclusivos_mod2)[:10]:
    print(f"    {p}")

print("\n" + "="*70)
