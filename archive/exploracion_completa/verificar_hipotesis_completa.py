#!/usr/bin/env python3
"""
🔬 VERIFICAR HIPÓTESIS COMPLETA: φ(N) divisible por 4 + N-1 con factor primo > 10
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

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191]

CUMPLEN = [70, 80, 82, 86, 90, 98, 102, 106, 110, 114, 118, 122, 124, 126, 186, 190]

print("=" * 70)
print("  🔬 VERIFICANDO HIPÓTESIS COMPLETA")
print("=" * 70)

print("\n  📊 1. ANÁLISIS DE FALLOS:")
print(f"  {'N':>5} {'φ(N)':>8} {'N-1':>8} {'factores(N-1)':>20} {'factor >10?':>15}")
print("-" * 70)

for n in FALLOS[:15]:
    phi_n = phi(n)
    nm1 = n - 1
    fs = factores(nm1)
    tiene_grande = any(f > 10 for f in fs)
    print(f"  {n:>5} {phi_n:>8} {nm1:>8} {str(fs):>20} {'✅' if tiene_grande else '❌':>15}")

print("\n  📊 2. ANÁLISIS DE Ns QUE CUMPLEN:")
print(f"  {'N':>5} {'φ(N)':>8} {'N-1':>8} {'factores(N-1)':>20} {'factor >10?':>15}")
print("-" * 70)

for n in CUMPLEN[:10]:
    phi_n = phi(n)
    nm1 = n - 1
    fs = factores(nm1)
    tiene_grande = any(f > 10 for f in fs)
    print(f"  {n:>5} {phi_n:>8} {nm1:>8} {str(fs):>20} {'✅' if tiene_grande else '❌':>15}")

print("\n  📊 3. HIPÓTESIS COMPLETA:")
print("  N es fallo si cumple TODAS estas condiciones:")
print("  1. φ(N) es divisible por 4")
print("  2. N-1 tiene un factor primo > 10")
print("  3. N mod 4 ≠ 2")

print("\n  📌 COMPROBANDO EXCEPCIONES:")
print("  Excepciones de LABS:")
for n in [94, 139, 151, 191]:
    phi_n = phi(n)
    nm1 = n - 1
    fs = factores(nm1)
    tiene_grande = any(f > 10 for f in fs)
    print(f"    N={n}: φ={phi_n} (divisible por 4: {phi_n%4==0}), N-1={nm1}, factores={fs}, >10: {tiene_grande}")

print("\n  📌 CONCLUSIÓN:")
print("  La hipótesis completa aún tiene excepciones.")
print("  Pero el patrón es claro: los fallos están conectados")
print("  con φ(N) y los factores primos de N-1.")

print("\n" + "=" * 70)
