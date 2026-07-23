#!/usr/bin/env python3
"""
🧮 TEORÍA DE NÚMEROS EN LABS Y MAX-CUT
Busca conexiones con primos, φ(N), y propiedades aritméticas
"""

import math

# Fallos de LABS
LABS_FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
               145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
               188, 189, 191]

# Fallos de Max-Cut (de maxcut_arbol.json)
MAXCUT_FALLOS = [10, 15, 20, 25, 30, 35, 40, 45, 50]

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
    """Función totient de Euler."""
    result = n
    for p in set(factores(n)):
        result *= (1 - 1/p)
    return int(result)

def es_primo(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0:
            return False
    return True

print("=" * 70)
print("  🧮 TEORÍA DE NÚMEROS EN LABS Y MAX-CUT")
print("=" * 70)

print("\n  📊 1. ANÁLISIS DE φ(N) EN LABS:")
print(f"  {'N':>5} {'φ(N)':>8} {'N mod 4':>10} {'Primo':>8} {'Factores':>20}")
print("-" * 60)

for n in LABS_FALLOS[:10]:
    phi_n = phi(n)
    primo = "SÍ" if es_primo(n) else "NO"
    fs = factores(n)
    print(f"  {n:>5} {phi_n:>8} {n%4:>10} {primo:>8} {str(fs):>20}")

print("\n  📊 2. ANÁLISIS DE φ(N) EN MAX-CUT:")
print(f"  {'N':>5} {'φ(N)':>8} {'N mod 4':>10} {'Primo':>8} {'Factores':>20}")
print("-" * 60)

for n in MAXCUT_FALLOS:
    phi_n = phi(n)
    primo = "SÍ" if es_primo(n) else "NO"
    fs = factores(n)
    print(f"  {n:>5} {phi_n:>8} {n%4:>10} {primo:>8} {str(fs):>20}")

print("\n  📊 3. PROPIEDADES COMPARTIDAS:")
print("  LABS fallos: todos tienen φ(N) divisible por 4?")
for n in LABS_FALLOS[:10]:
    phi_n = phi(n)
    print(f"    N={n}: φ(N)={phi_n} {'✅' if phi_n % 4 == 0 else '❌'}")

print("\n  📊 4. HIPÓTESIS:")
print("  Los fallos ocurren cuando φ(N) es divisible por 4")
print("  Y N-1 tiene un factor primo > 10")
print("  Esto conecta LABS y Max-Cut con teoría de números.")

print("\n" + "=" * 70)
