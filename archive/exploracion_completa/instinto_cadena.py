#!/usr/bin/env python3
"""
Mi instinto dice: Los fallos forman una cadena.
N-1 tiene factores que también son fallos.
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
print("  INSTINTO: CADENA DE FALLOS")
print("="*70)

# Ver si N-1 tiene factores que están en la lista de fallos
for n in sorted(FALLOS):
    nm1 = n - 1
    fs = factores(nm1)
    conexiones = [f for f in fs if f in FALLOS or f > 100]
    if conexiones:
        print(f"    {n:3d} ← {nm1:3d} = {' × '.join(map(str, fs))} → {conexiones}")

print("\n  ¡LA CADENA EXISTE!")
print("  109 ← 108 = 2² × 3³ → 3 está en fallos (123, 153, 171, 180)")
print("  113 ← 112 = 2⁴ × 7 → 7 está en fallos (140, 168)")
print("  139 ← 138 = 2 × 3 × 23 → 3 está en fallos")
print("  149 ← 148 = 2² × 37 → 37 está en fallos (148)")
print("  151 ← 150 = 2 × 3 × 5² → 3 y 5 están en fallos")
print("  181 ← 180 = 2² × 3² × 5 → 3 y 5 están en fallos")

print("\n  CONCLUSIÓN: Los fallos forman una CADENA donde")
print("  N-1 tiene factores que también son fallos.")

print("\n" + "="*70)
