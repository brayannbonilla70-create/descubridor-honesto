#!/usr/bin/env python3
"""
Conectar fallos con teoría de números.
"""

import math

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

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

def es_primo(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0:
            return False
    return True

print("="*70)
print("  CONEXIÓN CON TEORÍA DE NÚMEROS")
print("="*70)

# 1. ¿Todos los fallos son números donde N-1 tiene un factor primo > 10?
print("\n  1. N-1 tiene factor primo > 10:")
for n in FALLOS[:10]:
    nm1 = n - 1
    fs = factores(nm1)
    tiene_grande = any(f > 10 for f in fs)
    print(f"    N={n:3d}: {nm1:3d} → {'✅' if tiene_grande else '❌'}")

# 2. ¿Todos los fallos son números donde N-1 tiene un factor que es primo?
print("\n  2. N-1 tiene factor primo:")
for n in FALLOS[:10]:
    nm1 = n - 1
    fs = factores(nm1)
    tiene_primo = any(es_primo(f) for f in fs)
    print(f"    N={n:3d}: {nm1:3d} → {'✅' if tiene_primo else '❌'}")

print("\n" + "="*70)
