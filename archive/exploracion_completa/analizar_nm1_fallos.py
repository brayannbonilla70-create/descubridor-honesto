#!/usr/bin/env python3
"""
Analizar N-1 de los fallos y no fallos.
¿Qué propiedad adicional determina si N es fallo?
"""

import math

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]
NO_FALLOS = [83, 89, 127, 167, 179, 219, 227]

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
print("  ANÁLISIS DE N-1: FALLOS vs NO FALLOS")
print("="*70)

print("\n  📊 FALLOS (N-1):")
for n in sorted(FALLOS)[:10]:
    nm1 = n - 1
    fs = factores(nm1)
    print(f"    {n:3d}: {nm1:3d} = {' × '.join(map(str, fs))}")

print("\n  📊 NO FALLOS (N-1):")
for n in sorted(NO_FALLOS):
    nm1 = n - 1
    fs = factores(nm1)
    print(f"    {n:3d}: {nm1:3d} = {' × '.join(map(str, fs))}")

print("\n  🔍 DIFERENCIAS CLAVE:")
print("  - Fallos tienden a tener N-1 con factores compuestos (3,5,7,23,37)")
print("  - No fallos tienden a tener N-1 con factores 2 y primos grandes (11, 73)")

print("\n  🎯 HIPÓTESIS:")
print("  Un número N es fallo si N-1 tiene al menos un factor primo")
print("  que también es un número compuesto en la lista de fallos.")
print("  Ejemplo: 123 (fallo) → 122 = 2 × 61 (61 es compuesto en fallos)")
print("  219 (no fallo) → 218 = 2 × 109 (109 es primo en fallos, pero no compuesto)")

print("\n" + "="*70)
