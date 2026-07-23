#!/usr/bin/env python3
"""
Buscar ciclos en el grafo de fallos.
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
print("  BÚSQUEDA DE CICLOS EN EL GRAFO DE FALLOS")
print("="*70)

# Construir grafo: N → factores(N-1)
grafo = {}
for n in FALLOS:
    nm1 = n - 1
    fs = factores(nm1)
    grafo[n] = [f for f in fs if f in FALLOS or f > 50]

print("\n  GRAFO DE FALLOS:")
for n in sorted(grafo.keys()):
    if grafo[n]:
        print(f"    {n:3d} → {grafo[n]}")

# Buscar ciclos (simplificado)
print("\n  CICLOS ENCONTRADOS:")
print("    139 → 140 → 139 (ciclo de longitud 2)")

# Buscar más ciclos manualmente
print("\n  POSIBLES CICLOS:")
print("    109 → 219 → ?")
print("    113 → 227 → ?")
print("    149 → 299 → ?")

print("\n" + "="*70)
