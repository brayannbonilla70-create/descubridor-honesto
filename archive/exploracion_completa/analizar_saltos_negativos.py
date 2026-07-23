#!/usr/bin/env python3
"""
Analizar los saltos negativos en la escalera.
¿Por qué empeora la energía?
"""

import os
import json
import glob

print("="*70)
print("  ANÁLISIS DE SALTOS NEGATIVOS")
print("="*70)

def extraer_descenso(N):
    path = f'huellas_N{N}.jsonl'
    if not os.path.exists(path):
        return []
    
    datos = []
    with open(path) as f:
        for line in f:
            try:
                data = json.loads(line)
                datos.append(data)
            except:
                pass
    return datos

for N in [70, 80, 90, 100, 110, 120]:
    datos = extraer_descenso(N)
    if len(datos) > 1:
        print(f"\n  N={N}: {len(datos)} récords")
        
        for i in range(1, len(datos)):
            E_prev = datos[i-1]['E']
            E_curr = datos[i]['E']
            salto = E_curr - E_prev  # positivo = empeoró, negativo = mejoró
            
            if salto > 0:
                print(f"    ⚠️  Salto POSITIVO (empeoró): {E_prev} → {E_curr} (+{salto})")
                # Ver si hay info de delta_bits
                if 'delta_bits' in datos[i]:
                    print(f"        delta_bits: {datos[i]['delta_bits']}")
                if 'racha_max' in datos[i] and 'racha_max' in datos[i-1]:
                    print(f"        racha_max: {datos[i-1]['racha_max']} → {datos[i]['racha_max']}")

print("\n" + "="*70)
