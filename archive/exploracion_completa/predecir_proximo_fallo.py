#!/usr/bin/env python3
"""
⚡ PREDECIR EL PRÓXIMO FALLO
Usa el patrón de fallos para predecir el siguiente.
"""

import math

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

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
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

print("=" * 70)
print("  ⚡ PREDECIR EL PRÓXIMO FALLO")
print("=" * 70)

# Encontrar patrones en los fallos
print("\n  📊 ANÁLISIS DE PATRONES:")

# 1. Distribución por mod4
print("\n  1. DISTRIBUCIÓN POR MOD4:")
for m in range(4):
    f = [n for n in FALLOS if n % 4 == m]
    print(f"    N≡{m} mod4: {len(f)} fallos")

# 2. Fallos recientes
print("\n  2. FALLOS RECIENTES (N>180):")
recientes = [n for n in FALLOS if n > 180]
print(f"    {recientes}")

# 3. Predicción
print("\n  🔮 PREDICCIÓN DEL PRÓXIMO FALLO:")
# Buscar el siguiente N que cumple las condiciones
for N in range(200, 250):
    if N % 4 == 0 or N % 4 == 1 or (N % 4 == 3 and any(f in FALLOS for f in factores(N-1))):
        print(f"    N={N} (mod4={N%4}) es CANDIDATO A FALLO")
        break

print("\n" + "=" * 70)
