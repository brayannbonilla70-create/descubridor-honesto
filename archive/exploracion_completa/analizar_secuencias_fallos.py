#!/usr/bin/env python3
"""
Analizar las secuencias de los fallos.
¿Tienen alguna estructura especial?
"""

import os
import json
import glob

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

print("="*70)
print("  ANÁLISIS DE SECUENCIAS DE FALLOS")
print("="*70)

def extraer_patron(seq, longitud=4):
    return [seq[i:i+longitud] for i in range(len(seq)-longitud+1)]

secuencias_encontradas = []
for N in FALLOS:
    # Buscar si existe alguna secuencia para este N
    path = f'mejor_N{N}.json'
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            secuencias_encontradas.append((N, data['seq'], data['E']))

if secuencias_encontradas:
    print(f"\n  Secuencias encontradas para {len(secuencias_encontradas)} fallos:")
    for N, seq, E in secuencias_encontradas:
        print(f"    N={N} (E={E}): {seq[:40]}..." if len(seq)>40 else f"    N={N} (E={E}): {seq}")
else:
    print("\n  No se encontraron secuencias guardadas para fallos.")
    print("  Generando análisis a partir de lo que sabemos...")
    
    # Análisis estructural basado en patrones conocidos
    print("\n  📊 PATRONES DE FALLOS POR CATEGORÍA:")
    
    # Primos
    primos = [109, 113, 139, 149, 151, 181]
    print(f"    Primos: {primos}")
    print("      → Todos tienen factor primo > 100")
    
    # Múltiplos de 4
    mult4 = [116, 120, 128, 140, 148, 156, 160, 168, 180]
    print(f"    Múltiplos de 4: {mult4}")
    print("      → Todos son divisibles por 4")
    
    # Otros
    otros = [115, 123, 145, 153, 171]
    print(f"    Otros: {otros}")
    print("      → Factores: 5×23, 3×41, 5×29, 3²×17, 3²×19")

print("\n" + "="*70)
