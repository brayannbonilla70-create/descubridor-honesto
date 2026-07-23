#!/usr/bin/env python3
"""
Investigar las excepciones: 89 y 219.
¿Qué tienen de especial?
"""

import math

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

print("="*70)
print("  INVESTIGACIÓN DE EXCEPCIONES")
print("="*70)

# 89
print("\n  1. N=89:")
print("    - Es primo")
print("    - 89 ≡ 1 mod 4")
print("    - 89-1 = 88 = 2³ × 11")
print("    - Factores de 88: 2, 11")
print("    - 11 NO es un fallo confirmado")

# 219
print("\n  2. N=219:")
print("    - 219 = 3 × 73")
print("    - 219 ≡ 3 mod 4")
print("    - 219-1 = 218 = 2 × 109")
print("    - 109 ES un fallo confirmado")
print("    - ¡Pero 219 NO es fallo!")

print("\n  3. ¿Qué tienen en común?")
print("    - 89: 89-1 = 88 = 2³ × 11 (11 no es fallo)")
print("    - 219: 219-1 = 218 = 2 × 109 (109 es fallo, pero 219 no)")
print("    - Ambos son números donde la conexión se rompe")

print("\n  4. HIPÓTESIS:")
print("    La regla de fallos depende de la factorización de N-1")
print("    y de la relación entre los factores.")
print("    Específicamente: si N-1 tiene factores que son fallos,")
print("    entonces N es un candidato a fallo, pero no siempre.")

print("\n" + "="*70)
