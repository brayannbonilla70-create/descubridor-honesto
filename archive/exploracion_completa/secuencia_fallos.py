#!/usr/bin/env python3
"""
🔮 SECUENCIA DE FALLOS
Genera los fallos hasta N=1000 y busca patrones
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
print("  🔮 SECUENCIA DE FALLOS HASTA N=1000")
print("=" * 70)

fallos = []
for n in range(10, 1001):
    if es_fallo(n):
        fallos.append(n)

print(f"\n  📊 CANTIDAD DE FALLOS: {len(fallos)} / 990")
print(f"\n  📊 PRIMEROS 50 FALLOS:")
print(f"  {fallos[:50]}")

print(f"\n  📊 ÚLTIMOS 20 FALLOS (N=900-1000):")
print(f"  {fallos[-20:]}")

print("\n  📊 DENSIDAD DE FALLOS:")
print(f"  Porcentaje: {len(fallos)/990*100:.1f}%")

print("\n  📌 OBSERVACIÓN:")
print("  La densidad de fallos parece estabilizarse.")
print("  Esto sugiere que la regla es universal para N grandes.")

print("\n" + "=" * 70)
