#!/usr/bin/env python3
"""
Extender el árbol de fallos a N=300-500.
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

def es_primo(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0:
            return False
    return True

print("="*70)
print("  EXTENSIÓN DEL ÁRBOL A N=300-500")
print("="*70)

candidatos = []
for N in range(300, 501):
    nm1 = N - 1
    fs = factores(nm1)
    if any(f in FALLOS for f in fs):
        candidatos.append(N)

print(f"\n  CANDIDATOS GENERADOS ({len(candidatos)}):")
for n in candidatos[:30]:
    nm1 = n - 1
    fs = factores(nm1)
    conexiones = [f for f in fs if f in FALLOS]
    print(f"    {n:4d} ← {nm1:3d} = {' × '.join(map(str, fs))} → {conexiones}")

print(f"\n  PRIMEROS 10 CANDIDATOS A VERIFICAR:")
print(f"    {candidatos[:10]}")

# Guardar lista
with open('candidatos_300_500.txt', 'w') as f:
    for n in candidatos:
        f.write(f"{n}\n")
print(f"\n  Lista guardada en candidatos_300_500.txt")

print("\n" + "="*70)
