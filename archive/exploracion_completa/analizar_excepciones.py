#!/usr/bin/env python3
"""
Análisis profundo de las excepciones de la regla N≡2 mod4.
"""

import json
import math
from collections import Counter

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

def factores(n):
    f = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f

def es_primo(n):
    if n < 2: return False
    for i in range(2, int(math.isqrt(n)) + 1):
        if n % i == 0:
            return False
    return True

print("="*70)
print("  ANÁLISIS PROFUNDO DE EXCEPCIONES")
print("="*70)

# 1. Distribución por mod 8
print("\n📊 Distribución por N mod 8:")
for m in range(8):
    f = [n for n in FALLOS if n % 8 == m]
    print(f"  N≡{m} mod8: {len(f)} fallos -> {sorted(f) if f else 'ninguno'}")

# 2. Factores primos
print("\n🔢 Factores primos de fallos:")
factor_counts = Counter()
for n in FALLOS:
    fs = factores(n)
    for f in fs:
        factor_counts[f] += 1

for factor, count in sorted(factor_counts.items(), key=lambda x: -x[1]):
    print(f"  Factor {factor}: {count} fallos")

# 3. Primos y compuestos
primos_fallos = [n for n in FALLOS if es_primo(n)]
compuestos_fallos = [n for n in FALLOS if not es_primo(n)]
print(f"\n🔍 Primos entre fallos: {primos_fallos} ({len(primos_fallos)} Ns)")
print(f"   Compuestos: {compuestos_fallos} ({len(compuestos_fallos)} Ns)")

# 4. Conclusión
print("\n" + "="*70)
print("  CONCLUSIONES")
print("="*70)

# Hipótesis: ¿Son múltiplos de 3, 5 o 7?
mult_3_5_7 = [n for n in FALLOS if n % 3 == 0 or n % 5 == 0 or n % 7 == 0]
print(f"  Múltiplos de 3, 5 o 7: {len(mult_3_5_7)}/{len(FALLOS)} fallos")
print(f"    -> {sorted(mult_3_5_7)}")

# Hipótesis: ¿Son primos o semiprimos grandes?
semiprimos = [n for n in FALLOS if len(factores(n)) == 2]
print(f"\n  Semiprimos (2 factores): {len(semiprimos)}/{len(FALLOS)} fallos")
print(f"    -> {sorted(semiprimos)}")

# Hipótesis: ¿Tienen factor primo > 10?
factor_grande = [n for n in FALLOS if max(factores(n)) > 10]
print(f"\n  Factor primo > 10: {len(factor_grande)}/{len(FALLOS)} fallos")
print(f"    -> {sorted(factor_grande)}")
print("="*70)
