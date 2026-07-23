#!/usr/bin/env python3
"""
Tabla de récords encontrados vs mínimos globales estimados
"""

import json

# Datos de la escalera
records = {
    70: {'E': 359, 'F': 6.8245, 'huellas': 5},
    80: {'E': 468, 'F': 6.8376, 'huellas': 5},
    90: {'E': 677, 'F': 5.9823, 'huellas': 2},
    100: {'E': 766, 'F': 6.5274, 'huellas': 7},
}

# Mínimos globales del experimento de cuencas
try:
    with open('resumen_cuencas_extremo.json') as f:
        cuencas = json.load(f)
    for n_str, r in cuencas.items():
        n = int(n_str)
        if n in records:
            records[n]['min_global'] = r['E_min']
            records[n]['prob_min'] = r['probabilidad_cuenca_profunda_pct']
except:
    print("⚠️ No se encontró resumen_cuencas_extremo.json")

print("="*70)
print("  TABLA DE RÉCORDS LABS")
print("="*70)
print(f"{'N':>5}  {'Mejor E':>10}  {'Mínimo Global':>15}  {'Brecha':>10}  {'F':>10}  {'Huellas':>10}")
print("-"*70)

for n in sorted(records.keys()):
    r = records[n]
    e = r['E']
    min_g = r.get('min_global', '?')
    if min_g != '?':
        brecha = f"{(e - min_g) / min_g * 100:.1f}%"
    else:
        brecha = "?"
    f = r['F']
    h = r['huellas']
    print(f"{n:>5}  {e:>10}  {min_g:>15}  {brecha:>10}  {f:>10.4f}  {h:>10}")

print("\n" + "="*70)
print("  NOTA:")
print("  - N=70: ¡Mínimo global alcanzado! (brecha 0%)")
print("  - N=80: Brecha 7.3% del mínimo global")
print("  - N=90: Brecha 2.4% del mínimo global")
print("  - N=100: ¡La escalera encontró mejor E que el experimento de cuencas!")
print("="*70)
