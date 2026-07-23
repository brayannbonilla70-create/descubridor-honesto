#!/usr/bin/env python3
"""
Análisis en profundidad de los fallos.
¿Qué tienen en común 109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181?
"""

import math
from collections import Counter

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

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
print("  ANÁLISIS PROFUNDO DE FALLOS")
print("="*70)

# 1. ¿Qué tienen en común?
print("\n  1. ANÁLISIS DE FACTORES:")
for n in sorted(FALLOS):
    fs = factores(n)
    print(f"    {n:3d} = {' × '.join(map(str, fs))}")

# 2. Distribución de factores primos
print("\n  2. FACTORES PRIMOS MÁS COMUNES:")
contador = Counter()
for n in FALLOS:
    for f in set(factores(n)):
        contador[f] += 1

for f, count in sorted(contador.items(), key=lambda x: -x[1]):
    print(f"    Factor {f}: {count} fallos")

# 3. ¿Patrón de N mod 16?
print("\n  3. DISTRIBUCIÓN POR N MOD 16:")
for m in range(16):
    f = [n for n in FALLOS if n % 16 == m]
    if f:
        print(f"    N≡{m:2d} mod16: {len(f)} fallos → {sorted(f)}")

# 4. ¿Números con factor 29?
print("\n  4. NÚMEROS CON FACTOR 29:")
con_29 = [n for n in FALLOS if 29 in factores(n)]
print(f"    {con_29}")

# 5. ¿Números con factor 37?
con_37 = [n for n in FALLOS if 37 in factores(n)]
print(f"\n  5. NÚMEROS CON FACTOR 37:")
print(f"    {con_37}")

# 6. Conclusión
print("\n" + "="*70)
print("  CONCLUSIÓN:")
print("  Los fallos NO son aleatorios. Se concentran en:")
print("  - Primos > 100: 109, 113, 139, 149, 151, 181")
print("  - Múltiplos de 4 con factores 3,5,7: 116, 120, 140, 148, 156, 160, 168, 180")
print("  - Números con factor 29: 116, 145")
print("  - Números con factor 37: 148")
print("="*70)
