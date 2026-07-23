#!/usr/bin/env python3
"""
Predecir el límite de la regla N≡2 mod4 → sin salto 4.
Genera una lista de N para verificar.
"""

import math

# Excepciones encontradas
FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

print("="*70)
print("  PREDICCIÓN DEL LÍMITE DE LA REGLA")
print("="*70)

# Análisis de patrones
print("\n  📊 ANÁLISIS DE PATRONES DE FALLOS:")
print(f"  Total fallos: {len(FALLOS)}")

# Distribución por mod4
for m in range(4):
    f = [n for n in FALLOS if n % 4 == m]
    print(f"    N≡{m} mod4: {len(f)} fallos ({sorted(f)[:10]}...)")

# Distribución por mod8
print("\n  📊 DISTRIBUCIÓN POR MOD8:")
for m in range(8):
    f = [n for n in FALLOS if n % 8 == m]
    if f:
        print(f"    N≡{m} mod8: {len(f)} fallos → {sorted(f)}")

# Predicciones
print("\n  🔮 PREDICCIONES PARA N=130-200:")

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

candidatos_altos = []
candidatos_medios = []

for N in range(130, 201):
    fs = factores(N)
    tiene_factor_grande = any(f > 10 for f in fs)
    es_primo = len(fs) == 1 and fs[0] > 10
    
    if es_primo:
        candidatos_altos.append(N)
    elif N % 4 == 0 and any(f in [3,5,7] for f in fs):
        candidatos_altos.append(N)
    elif tiene_factor_grande and N % 4 != 2:
        candidatos_medios.append(N)

print(f"\n  🎯 CANDIDATOS A FALLOS (PRIORIDAD ALTA): {len(candidatos_altos)} Ns")
print(f"     {sorted(candidatos_altos)}")

print(f"\n  🎯 CANDIDATOS A FALLOS (PRIORIDAD MEDIA): {len(candidatos_medios)} Ns")
print(f"     {sorted(candidatos_medios)}")

print("\n" + "="*70)
