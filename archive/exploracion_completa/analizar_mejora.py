#!/usr/bin/env python3
"""
Analizar la mejora de la escalera definitiva en tiempo real.
"""

import os, json, time

print("="*70)
print("  ANÁLISIS DE MEJORA EN TIEMPO REAL")
print("="*70)

# Datos de referencia (escalera estándar)
REFERENCIA = {
    183: 3379,
    184: 3372,
    185: 3484,
    186: 3389,
    187: 3441,
    188: 3618,
    189: 3538,
    190: 3603,
    191: 3735,
    192: 3764,
    193: 3768,
    194: 3873,
    195: 3917,
    196: 3826,
    197: 3822,
    198: 3679,
    199: 3771,
}

print("\n  Monitoreando mejoras...\n")

for N in range(183, 200):
    path = f"mejor_N{N}.json"
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            E = data['E']
            ref = REFERENCIA.get(N, None)
            if ref:
                mejora = (ref - E) / ref * 100
                print(f"  N={N}: E={E} (ref={ref}) mejora={mejora:+.1f}%")
            else:
                print(f"  N={N}: E={E}")
    else:
        print(f"  N={N}: ⏳ Pendiente")

print("\n" + "="*70)
