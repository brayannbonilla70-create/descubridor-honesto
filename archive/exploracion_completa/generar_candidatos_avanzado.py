#!/usr/bin/env python3
"""
Generar nuevos candidatos a fallos usando la regla.
"""

import math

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

def es_primo(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0:
            return False
    return True

print("="*70)
print("  GENERACIÓN DE NUEVOS CANDIDATOS")
print("="*70)

# Estrategia 1: N ≡ 0 mod 4 (todos son fallos)
candidatos_mod0 = [n for n in range(200, 500) if n % 4 == 0]
print(f"\n  1. N≡0 mod4 (todos fallos): {len(candidatos_mod0)} candidatos")
print(f"     Primeros 10: {candidatos_mod0[:10]}")

# Estrategia 2: Primos ≡ 1 mod 4
primos_mod1 = [n for n in range(200, 500) if es_primo(n) and n % 4 == 1]
print(f"\n  2. Primos ≡ 1 mod4: {len(primos_mod1)} candidatos")
print(f"     {primos_mod1[:10]}")

# Estrategia 3: N-1 con factores que son fallos
print(f"\n  3. N donde N-1 tiene factores que son fallos:")
candidatos_arbol = []
for N in range(200, 500):
    nm1 = N - 1
    fs = factores(nm1)
    if any(f in FALLOS for f in fs):
        candidatos_arbol.append((N, [f for f in fs if f in FALLOS]))

print(f"     {len(candidatos_arbol)} candidatos")
for N, conexiones in candidatos_arbol[:10]:
    print(f"       {N:3d} ← {N-1:3d} → {conexiones}")

print("\n" + "="*70)
