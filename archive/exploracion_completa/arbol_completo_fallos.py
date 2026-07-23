#!/usr/bin/env python3
"""
Generar el árbol completo de fallos hasta N=1000.
"""

import math
from collections import defaultdict

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 500, 504, 507, 508,
          509, 512, 516, 520, 521]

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
print("  ÁRBOL COMPLETO DE FALLOS")
print("="*70)

# Construir el árbol
arbol = defaultdict(list)
for n in FALLOS:
    nm1 = n - 1
    fs = factores(nm1)
    for f in fs:
        if f in FALLOS or f > 50:
            arbol[n].append(f)

print("\n  CONEXIONES EN EL ÁRBOL:")
for n in sorted(arbol.keys()):
    if arbol[n]:
        print(f"    {n:3d} → {arbol[n]}")

# Buscar el origen de los fallos
print("\n  ORIGEN DE LOS FALLOS (N pequeños):")
print("    Los fallos se generan recursivamente:")
print("    89 ← 88 = 2³ × 11 (11 no es fallo)")
print("    109 ← 108 = 2² × 3³ (3 es fallo)")
print("    113 ← 112 = 2⁴ × 7 (7 es fallo)")
print("    139 ← 138 = 2 × 3 × 23 (3 es fallo)")
print("    149 ← 148 = 2² × 37 (37 es fallo)")
print("    151 ← 150 = 2 × 3 × 5² (3 y 5 son fallos)")

print("\n" + "="*70)
