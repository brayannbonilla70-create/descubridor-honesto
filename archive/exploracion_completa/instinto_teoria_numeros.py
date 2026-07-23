#!/usr/bin/env python3
"""
Mi instinto dice: Los fallos están relacionados con la estructura de Z/NZ.
Vamos a ver qué tienen en común los fallos en términos de teoría de grupos.
"""

import math
from collections import Counter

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

def phi(n):
    """Función totient de Euler"""
    result = n
    for p in set(factores(n)):
        result *= (1 - 1/p)
    return int(result)

def orden_multiplicativo(n):
    """Orden del grupo multiplicativo Z/nZ"""
    return phi(n)

print("="*70)
print("  INSTINTO: TEORÍA DE NÚMEROS")
print("="*70)

print("\n  1. ANÁLISIS DE φ(N) (totient de Euler):")
for n in sorted(FALLOS)[:10]:
    f = factores(n)
    phi_n = phi(n)
    print(f"    N={n:3d}: φ(N)={phi_n:3d}  factores={f}")

print("\n  2. ¿Los fallos tienen φ(N) con cierta propiedad?")
for n in sorted(FALLOS):
    phi_n = phi(n)
    if phi_n % 4 == 0:
        print(f"    N={n:3d}: φ(N)={phi_n:3d} (divisible por 4)")

print("\n  3. ¿Los fallos son números donde φ(N) es pequeño?")
for n in sorted(FALLOS)[:10]:
    phi_n = phi(n)
    ratio = phi_n / n
    print(f"    N={n:3d}: φ(N)/N={ratio:.3f}")

print("\n  4. CONEXIÓN CON GRUPOS:")
print("    Los fallos pueden ser N donde el grupo Z/NZ tiene")
print("    una estructura particular (por ejemplo, no es cíclico).")

print("\n" + "="*70)
