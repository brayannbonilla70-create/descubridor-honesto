#!/usr/bin/env python3
"""
Visualizar la evolución de la energía en la escalera.
"""

import os
import json
import glob

print("="*70)
print("  EVOLUCIÓN DE LA ENERGÍA EN LA ESCALERA")
print("="*70)

def extraer_descenso(N):
    path = f'huellas_N{N}.jsonl'
    if not os.path.exists(path):
        return []
    
    Es = []
    with open(path) as f:
        for line in f:
            try:
                data = json.loads(line)
                Es.append(data['E'])
            except:
                pass
    return Es

for N in [70, 80, 90, 100, 110, 120]:
    Es = extraer_descenso(N)
    if Es:
        saltos = [Es[i] - Es[i+1] for i in range(len(Es)-1)]
        mejora_total = Es[0] - Es[-1]
        print(f"\n  N={N}: {len(Es)} récords")
        print(f"    Evolución: {' → '.join(map(str, Es[:8]))}" + ("..." if len(Es)>8 else ""))
        print(f"    Mejora total: {mejora_total}")
        print(f"    Saltos: {saltos[:5]}" + ("..." if len(saltos)>5 else ""))
        if saltos:
            print(f"    Salto máximo: {max(saltos)}")
            print(f"    Salto mínimo: {min(saltos)}")

print("\n" + "="*70)
