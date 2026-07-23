#!/usr/bin/env python3
"""
Analizar la tendencia de fallos en el rango N=200-500.
"""

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 500, 504, 507, 508,
          509, 512, 516, 520, 521]

print("="*70)
print("  TENDENCIA DE FALLOS")
print("="*70)

# Rango 80-120
rango1 = [n for n in FALLOS if 80 <= n <= 120]
print(f"\n  80-120: {len(rango1)} fallos → {rango1}")

# Rango 120-160
rango2 = [n for n in FALLOS if 120 <= n <= 160]
print(f"\n  120-160: {len(rango2)} fallos → {rango2}")

# Rango 160-200
rango3 = [n for n in FALLOS if 160 <= n <= 200]
print(f"\n  160-200: {len(rango3)} fallos → {rango3}")

# Rango 500-520
rango4 = [n for n in FALLOS if 500 <= n <= 520]
print(f"\n  500-520: {len(rango4)} fallos → {rango4}")

print("\n" + "="*70)
