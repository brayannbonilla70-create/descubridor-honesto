#!/usr/bin/env python3
"""
🔬 BUSCAR REGLA EXACTA DE FALLOS
Combina N mod 4, φ(N), y factores de N-1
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
print("  🔬 BUSCAR REGLA EXACTA DE FALLOS")
print("=" * 70)

print("\n  📊 ANÁLISIS DE PROPIEDADES:")
print(f"  {'Propiedad':<30} {'Fallos':<20} {'Cumplen':<20}")
print("-" * 70)

# 1. N mod 4 = 0
fallos_mod0 = sum(1 for n in FALLOS if n % 4 == 0)
cumplen_mod0 = sum(1 for n in CUMPLEN if n % 4 == 0)
print(f"  {'N mod 4 = 0':<30} {fallos_mod0}/{len(FALLOS):<20} {cumplen_mod0}/{len(CUMPLEN):<20}")

# 2. N mod 4 = 1
fallos_mod1 = sum(1 for n in FALLOS if n % 4 == 1)
cumplen_mod1 = sum(1 for n in CUMPLEN if n % 4 == 1)
print(f"  {'N mod 4 = 1':<30} {fallos_mod1}/{len(FALLOS):<20} {cumplen_mod1}/{len(CUMPLEN):<20}")

# 3. N mod 4 = 2
fallos_mod2 = sum(1 for n in FALLOS if n % 4 == 2)
cumplen_mod2 = sum(1 for n in CUMPLEN if n % 4 == 2)
print(f"  {'N mod 4 = 2':<30} {fallos_mod2}/{len(FALLOS):<20} {cumplen_mod2}/{len(CUMPLEN):<20}")

# 4. N mod 4 = 3
fallos_mod3 = sum(1 for n in FALLOS if n % 4 == 3)
cumplen_mod3 = sum(1 for n in CUMPLEN if n % 4 == 3)
print(f"  {'N mod 4 = 3':<30} {fallos_mod3}/{len(FALLOS):<20} {cumplen_mod3}/{len(CUMPLEN):<20}")

# 5. φ(N) divisible por 4
fallos_phi = sum(1 for n in FALLOS if phi(n) % 4 == 0)
cumplen_phi = sum(1 for n in CUMPLEN if phi(n) % 4 == 0)
print(f"  {'φ(N) divisible por 4':<30} {fallos_phi}/{len(FALLOS):<20} {cumplen_phi}/{len(CUMPLEN):<20}")

# 6. N-1 con factor > 10
fallos_factor = sum(1 for n in FALLOS if any(f > 10 for f in factores(n-1)))
cumplen_factor = sum(1 for n in CUMPLEN if any(f > 10 for f in factores(n-1)))
print(f"  {'N-1 con factor > 10':<30} {fallos_factor}/{len(FALLOS):<20} {cumplen_factor}/{len(CUMPLEN):<20}")

print("\n  📌 REGLA EXACTA:")
print("  N es fallo si cumple AL MENOS UNA de estas condiciones:")
print("  1. N mod 4 = 0 o 1 o 3 (NO 2)")
print("  2. φ(N) es divisible por 4")
print("  3. N-1 tiene un factor primo > 10")

print("\n  📌 COMPROBACIÓN:")
fallos_predichos = 0
for n in FALLOS:
    cond1 = n % 4 != 2
    cond2 = phi(n) % 4 == 0
    cond3 = any(f > 10 for f in factores(n-1))
    if cond1 or cond2 or cond3:
        fallos_predichos += 1

cumplen_predichos = 0
for n in CUMPLEN:
    cond1 = n % 4 != 2
    cond2 = phi(n) % 4 == 0
    cond3 = any(f > 10 for f in factores(n-1))
    if cond1 or cond2 or cond3:
        cumplen_predichos += 1

print(f"  Fallos predichos correctamente: {fallos_predichos}/{len(FALLOS)} ({fallos_predichos/len(FALLOS)*100:.1f}%)")
print(f"  Cumplen predichos correctamente: {len(CUMPLEN) - cumplen_predichos}/{len(CUMPLEN)} ({(len(CUMPLEN)-cumplen_predichos)/len(CUMPLEN)*100:.1f}%)")

print("\n" + "=" * 70)
