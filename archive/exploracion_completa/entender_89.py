#!/usr/bin/env python3
"""
Investigar por qué 89 es una excepción.
"""

import math

print("="*70)
print("  ¿POR QUÉ 89 ES UNA EXCEPCIÓN?")
print("="*70)

# Analizar 89
print("\n  N=89:")
print("    - 89 es primo")
print("    - 89 ≡ 1 mod 4")
print("    - 89-1 = 88 = 2³ × 11")
print("    - 11 NO es un fallo confirmado")
print("    - 11 ≡ 3 mod 4 (no fallo)")
print("    - 11-1 = 10 = 2 × 5")
print("    - 5 NO es un fallo confirmado")
print("    - 5 ≡ 1 mod 4 (pero 5 no es fallo)")

print("\n  ¿Qué hace especial a 89?")
print("    - 89 es el 24º número primo")
print("    - 89 es un número de Fibonacci")
print("    - 89 es un número de Markov")
print("    - 89 es la suma de 11 cuadrados consecutivos")

print("\n  HIPÓTESIS:")
print("    89 es una excepción porque 89-1 = 88 = 2³ × 11")
print("    y 11 NO es un fallo. La cadena se rompe en 11.")

print("\n" + "="*70)
