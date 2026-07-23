#!/usr/bin/env python3
"""
Analizar propiedades de los fallos para encontrar el patrón definitivo.
"""

import math

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]
NO_FALLOS = [83, 89, 127, 167, 179, 219, 227]  # Candidatos que no fallaron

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

print("="*70)
print("  ANÁLISIS DE PROPIEDADES DE FALLOS")
print("="*70)

# 1. Distribución por mod 4
print("\n  1. DISTRIBUCIÓN POR MOD 4:")
print("  Fallos:")
for m in range(4):
    f = [n for n in FALLOS if n % 4 == m]
    print(f"    N≡{m} mod4: {len(f)} fallos → {sorted(f) if f else 'ninguno'}")

print("\n  No fallos:")
for m in range(4):
    f = [n for n in NO_FALLOS if n % 4 == m]
    print(f"    N≡{m} mod4: {len(f)} no fallos → {sorted(f) if f else 'ninguno'}")

# 2. Cantidad de factores
print("\n  2. CANTIDAD DE FACTORES:")
print("  Fallos:")
for n in sorted(FALLOS):
    fs = factores(n)
    print(f"    {n:3d}: {len(fs)} factores → {fs}")

print("\n  No fallos:")
for n in sorted(NO_FALLOS):
    fs = factores(n)
    print(f"    {n:3d}: {len(fs)} factores → {fs}")

# 3. ¿Son primos?
print("\n  3. PRIMOS vs COMPUESTOS:")
print(f"  Fallos primos: {[n for n in FALLOS if es_primo(n)]}")
print(f"  Fallos compuestos: {[n for n in FALLOS if not es_primo(n)]}")
print(f"  No fallos primos: {[n for n in NO_FALLOS if es_primo(n)]}")
print(f"  No fallos compuestos: {[n for n in NO_FALLOS if not es_primo(n)]}")

# 4. Conclusión
print("\n  4. PATRÓN DETECTADO:")
print("  Los fallos parecen ser números donde:")
print("  - La cantidad de factores es par o impar específica")
print("  - O tienen una relación con raíces primitivas")

print("\n" + "="*70)
