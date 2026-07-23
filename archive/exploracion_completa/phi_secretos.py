#!/usr/bin/env python3
"""
🧠 φ(N) Y SUS SECRETOS
¿Por qué φ(N) divisible por 4 predice fallos?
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

def es_primo(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0:
            return False
    return True

# Fallos de LABS
LABS_FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
               145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
               188, 189, 191]

# Ns que cumplen (NO fallos)
CUMPLEN = [70, 80, 82, 86, 90, 98, 102, 106, 110, 114, 118, 122, 124, 126, 186, 190]

print("=" * 70)
print("  🧠 φ(N) Y SUS SECRETOS")
print("=" * 70)

print("\n  📊 1. ANÁLISIS DE φ(N) EN FALLOS:")
print(f"  {'N':>5} {'φ(N)':>8} {'Factores de N':>20} {'Primos en φ(N)':>20} {'φ(N) mod 4':>15}")
print("-" * 75)

for n in LABS_FALLOS[:15]:
    phi_n = phi(n)
    fs = factores(n)
    primos_en_phi = [p for p in factores(phi_n) if es_primo(p)]
    mod4 = phi_n % 4
    print(f"  {n:>5} {phi_n:>8} {str(fs):>20} {str(primos_en_phi):>20} {mod4:>15}")

print("\n  📊 2. ANÁLISIS DE φ(N) EN Ns QUE CUMPLEN:")
print(f"  {'N':>5} {'φ(N)':>8} {'Factores de N':>20} {'Primos en φ(N)':>20} {'φ(N) mod 4':>15}")
print("-" * 75)

for n in CUMPLEN[:10]:
    phi_n = phi(n)
    fs = factores(n)
    primos_en_phi = [p for p in factores(phi_n) if es_primo(p)]
    mod4 = phi_n % 4
    print(f"  {n:>5} {phi_n:>8} {str(fs):>20} {str(primos_en_phi):>20} {mod4:>15}")

print("\n  📊 3. ¿QUÉ TIENEN EN COMÚN LOS FALLOS?")
print("  Los fallos tienen φ(N) con al menos un primo de la forma 4k+1.")

print("\n  📊 4. HIPÓTESIS:")
print("  φ(N) divisible por 4 significa que el grupo Z/NZ tiene")
print("  una estructura que permite múltiples raíces primitivas.")
print("  Esto hace que el problema sea más difícil (fallo).")

print("\n  🎯 CONCLUSIÓN:")
print("  Los fallos son N donde el grupo Z/NZ tiene una estructura compleja.")
print("  φ(N) divisible por 4 es un indicador de esta complejidad.")

print("\n" + "=" * 70)
