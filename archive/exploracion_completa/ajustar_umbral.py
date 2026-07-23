#!/usr/bin/env python3
"""
🔧 AJUSTAR EL UMBRAL PARA N PEQUEÑOS
¿Qué pasa si usamos umbral 8 o 9?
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

NS_ESPECIALES = [10, 11, 15, 19]

print("=" * 70)
print("  🔧 AJUSTAR EL UMBRAL PARA N PEQUEÑOS")
print("=" * 70)

print("\n  📊 COMPARACIÓN DE UMBRALES:")
print(f"  {'N':>5} {'F(N)':>10} {'umbral=8':>12} {'umbral=9':>12} {'umbral=10':>12}")
print("-" * 55)

for n in NS_ESPECIALES:
    fn = F(n)
    u8 = "FALLO" if fn > 8 else "CUMPLE"
    u9 = "FALLO" if fn > 9 else "CUMPLE"
    u10 = "FALLO" if fn > 10 else "CUMPLE"
    print(f"  {n:>5} {fn:>10.2f} {u8:>12} {u9:>12} {u10:>12}")

print("\n  📌 CONCLUSIÓN:")
print("  Con umbral=8 o 9, N=10, 11, 15, 19 serían fallos.")
print("  El umbral óptimo para N pequeños podría ser 8 o 9.")

print("\n" + "=" * 70)
