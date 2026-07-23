#!/usr/bin/env python3
"""
Mi instinto final: Los fallos son números donde N-1 tiene factores que
también son fallos. Esto forma un árbol de fallos.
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
print("  INSTINTO FINAL: EL ÁRBOL DE FALLOS")
print("="*70)

# Construir el árbol
for n in sorted(FALLOS):
    nm1 = n - 1
    fs = factores(nm1)
    conexiones = [f for f in fs if f in FALLOS or (f > 50 and f < 200)]
    if conexiones:
        print(f"\n  {n:3d} ← {nm1:3d} = {' × '.join(map(str, fs))}")
        for c in conexiones:
            print(f"       └── {c} {'' if c in FALLOS else '(candidato)'}")

print("\n" + "="*70)
print("  HIPÓTESIS FINAL:")
print("  Los fallos forman un árbol donde N-1 tiene factores que")
print("  también están en el árbol. Esto sugiere que los fallos")
print("  son un conjunto cerrado bajo la operación N → factores(N-1).")
print("="*70)
