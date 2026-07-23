#!/usr/bin/env python3
"""
Analizar en profundidad las propiedades de los fallos.
¿Qué tienen en común 36 números?
"""

import math
from collections import Counter

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 500, 504, 507, 508,
          509, 512, 516, 520, 521]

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
    result = n
    for p in set(factores(n)):
        result *= (1 - 1/p)
    return int(result)

print("="*70)
print("  ANÁLISIS PROFUNDO DE FALLOS")
print("="*70)

# 1. Distribución por mod 8
print("\n  1. DISTRIBUCIÓN POR MOD 8:")
for m in range(8):
    f = [n for n in FALLOS if n % 8 == m]
    print(f"    N≡{m} mod8: {len(f)} fallos → {sorted(f) if f else 'ninguno'}")

# 2. Factor común
print("\n  2. FACTORES PRIMOS COMUNES:")
factor_counts = Counter()
for n in FALLOS:
    for f in set(factores(n)):
        factor_counts[f] += 1

for f, count in sorted(factor_counts.items(), key=lambda x: -x[1]):
    if count >= 2:
        print(f"    Factor {f}: {count} fallos")

# 3. φ(N) (totient de Euler)
print("\n  3. φ(N) PARA FALLOS:")
for n in sorted(FALLOS)[:15]:
    phi_n = phi(n)
    print(f"    N={n:3d}: φ(N)={phi_n:3d} (φ(N)/N={phi_n/n:.3f})")

# 4. ¿N-1 tiene factores especiales?
print("\n  4. N-1 Y SUS FACTORES:")
for n in sorted(FALLOS)[:10]:
    nm1 = n - 1
    fs = factores(nm1)
    print(f"    {n:3d}: {nm1:3d} = {' × '.join(map(str, fs))}")

print("\n" + "="*70)
