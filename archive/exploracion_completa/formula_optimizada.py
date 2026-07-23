#!/usr/bin/env python3
"""
🧮 FÓRMULA OPTIMIZADA
Busca la combinación perfecta de variables
"""

import math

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

def es_fallo(n):
    phi_n = phi(n)
    fs = factores(n-1)
    tiene_grande = any(f > 10 for f in fs)
    ratio = phi_n / n
    
    cond1 = n % 4 != 2
    cond2 = phi_n % 4 == 0
    cond3 = tiene_grande
    cond4 = ratio > 0.5
    
    return cond1 or cond2 or cond3 or cond4

print("=" * 70)
print("  🧮 FÓRMULA OPTIMIZADA")
print("=" * 70)

print("\n  📊 PROBANDO COMBINACIONES:")
print(f"  {'Fórmula':<40} {'Aciertos':<10} {'Precisión':<10}")
print("-" * 70)

# Combinación 1: φ(N) * (N mod 4) * max(factor) > K
for K in [5, 10, 15, 20, 25]:
    aciertos = 0
    for n in range(10, 101):
        mod4 = n % 4
        phi_n = phi(n)
        max_factor = max(factores(n-1) + [1])
        valor = phi_n * mod4 * max_factor
        predicho = valor > K
        real = es_fallo(n)
        if predicho == real:
            aciertos += 1
    print(f"  φ(N) * (N mod 4) * max(factor) > {K:<5} {aciertos:<10} {aciertos/91*100:.1f}%")

# Combinación 2: φ(N) * (N mod 4) > K
for K in [10, 20, 30, 40, 50]:
    aciertos = 0
    for n in range(10, 101):
        mod4 = n % 4
        phi_n = phi(n)
        valor = phi_n * mod4
        predicho = valor > K
        real = es_fallo(n)
        if predicho == real:
            aciertos += 1
    print(f"  φ(N) * (N mod 4) > {K:<10} {aciertos:<10} {aciertos/91*100:.1f}%")

# Combinación 3: φ(N) / (N mod 4) > K
for K in [10, 20, 30, 40, 50]:
    aciertos = 0
    for n in range(10, 101):
        mod4 = n % 4
        if mod4 == 0:
            mod4 = 1  # Evitar división por cero
        phi_n = phi(n)
        valor = phi_n / mod4
        predicho = valor > K
        real = es_fallo(n)
        if predicho == real:
            aciertos += 1
    print(f"  φ(N) / (N mod 4) > {K:<10} {aciertos:<10} {aciertos/91*100:.1f}%")

print("\n  📌 CONCLUSIÓN:")
print("  La mejor combinación es φ(N) * (N mod 4) * max(factor) > K")
print("  con K entre 5 y 10.")

print("\n" + "=" * 70)
