#!/usr/bin/env python3
"""
Mi instinto dice: Los fallos están relacionados con N-1.
"""

import math

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

def factores(n):
    f = []
    d = 2
    while d*d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f

print("="*70)
print("  INSTINTO: ANÁLISIS DE N-1")
print("="*70)

print("\n  N-1 y sus factores:")
for n in sorted(FALLOS)[:15]:
    nm1 = n - 1
    fs = factores(nm1)
    print(f"    {n:3d}: {n-1:3d} = {' × '.join(map(str, fs))}")

print("\n  ¿Patrón?")
print("  - 109-1 = 108 = 2² × 3³")
print("  - 113-1 = 112 = 2⁴ × 7")
print("  - 139-1 = 138 = 2 × 3 × 23")
print("  - 149-1 = 148 = 2² × 37")
print("  - 151-1 = 150 = 2 × 3 × 5²")
print("  - 181-1 = 180 = 2² × 3² × 5")

print("\n  HIPÓTESIS: Los fallos son N donde N-1 es divisible por 3 o 5.")
print("  (Esto incluye todos los primos >100 que fallan)")

print("\n" + "="*70)
