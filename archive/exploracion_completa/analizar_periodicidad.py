#!/usr/bin/env python3
"""
Analizar periodicidad en los fallos.
¿Hay un ciclo?
"""

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

print("="*70)
print("  ANÁLISIS DE PERIODICIDAD DE FALLOS")
print("="*70)

# Buscar ciclos
for periodo in range(2, 20):
    print(f"\n  Periodo {periodo}:")
    for inicio in range(periodo):
        f = [n for n in FALLOS if n % periodo == inicio]
        if f:
            print(f"    N≡{inicio} mod{periodo}: {len(f)} fallos → {sorted(f)[:5]}...")

print("\n" + "="*70)
