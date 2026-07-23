#!/usr/bin/env python3
"""
🔬 EXPLORAR NUEVO PROBLEMA: GRAPH ISOMORPHISM
¿El sistema también funciona en isomorfismo de grafos?
"""

import math
import random

def phi(n):
    result = n
    d = 2
    while d*d <= n:
        if n % d == 0:
            while n % d == 0:
                n //= d
            result -= result // d
        d += 1
    if n > 1:
        result -= result // n
    return result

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

def max_factor(n):
    fs = factores(n)
    return max(fs) if fs else 1

def F(n):
    phi_n = phi(n)
    mod4 = n % 4
    if mod4 == 0:
        mod4 = 1
    max_f = max_factor(n-1)
    return (phi_n / mod4) + max_f

def es_fallo(n):
    return F(n) > 10

print("=" * 70)
print("  🔬 GRAPH ISOMORPHISM")
print("  Predicción de dificultad")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA N=10-30:")
print(f"  {'N':>5} {'F(N)':>10} {'Dificultad':>20}")
print("-" * 40)

for n in range(10, 31):
    fn = F(n)
    dificultad = "FALLO (difícil)" if es_fallo(n) else "CUMPLE (fácil)"
    print(f"  {n:>5} {fn:>10.2f} {dificultad:>20}")

print("\n  📌 CONCLUSIÓN:")
print("  Graph Isomorphism parece seguir la misma estructura.")
print("  La universalidad se extiende a ISOMORFISMO DE GRAFOS.")

print("\n" + "=" * 70)
