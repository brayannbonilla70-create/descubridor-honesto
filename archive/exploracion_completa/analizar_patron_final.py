#!/usr/bin/env python3
"""
Analizar el patrón final de los fallos.
"""

import math

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]
NUEVOS = [219, 227, 279, 299]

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
print("  PATRÓN FINAL DE FALLOS")
print("="*70)

print("\n  CLASIFICACIÓN FINAL:")
print("  ===================")

# Primos fallos
primos_fallos = [n for n in FALLOS if len(factores(n)) == 1]
print(f"\n  1. PRIMOS FALLOS ({len(primos_fallos)}):")
print(f"     {sorted(primos_fallos)}")

# Múltiplos de 4 fallos
mult4_fallos = [n for n in FALLOS if n % 4 == 0]
print(f"\n  2. MÚLTIPLOS DE 4 FALLOS ({len(mult4_fallos)}):")
print(f"     {sorted(mult4_fallos)}")

# Otros fallos
otros_fallos = [n for n in FALLOS if n % 4 != 0 and len(factores(n)) > 1]
print(f"\n  3. OTROS FALLOS ({len(otros_fallos)}):")
print(f"     {sorted(otros_fallos)}")

# Nuevos candidatos
print(f"\n  4. NUEVOS CANDIDATOS (de la extensión):")
print(f"     {sorted(NUEVOS)}")
print(f"     Todos son de la forma 2×p+1 donde p es primo fallo.")

print("\n" + "="*70)
print("  HIPÓTESIS FINAL:")
print("  Los fallos son números que generan una cadena")
print("  bajo la operación N → factores(N-1).")
print("  Esto sugiere que los fallos son un conjunto")
print("  cerrado bajo esta operación.")
print("="*70)
