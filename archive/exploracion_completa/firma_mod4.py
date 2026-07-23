#!/usr/bin/env python3
"""
¿Existe una firma estructural para N≡2 mod4?
Analiza densidad, rachas, y distribución de energía.
"""

import os
import json
import glob
from collections import Counter
import math

print("="*70)
print("  FIRMA ESTRUCTURAL SEGÚN N MOD 4")
print("="*70)

def analizar_seq(seq_str):
    s = [1 if c=='+' else -1 for c in seq_str]
    n = len(s)
    
    # Densidad
    densidad = sum(1 for x in s if x > 0) / n
    
    # Rachas
    rachas = []
    actual = s[0]
    largo = 1
    for x in s[1:]:
        if x == actual:
            largo += 1
        else:
            rachas.append(largo)
            actual = x
            largo = 1
    rachas.append(largo)
    
    # Autocorrelaciones
    C = [0]*n
    for k in range(1,n):
        C[k] = sum(s[i]*s[i+k] for i in range(n-k))
    
    # Energía por zona
    zona = n//4
    E_k_corta = sum(C[k]**2 for k in range(1, zona+1))
    E_k_media = sum(C[k]**2 for k in range(zona+1, 2*zona+1))
    E_k_larga = sum(C[k]**2 for k in range(3*zona+1, n))
    
    # Proporción de energía en lags cortos vs largos
    E_ratio = E_k_corta / E_k_larga if E_k_larga > 0 else 0
    
    # Primeras autocorrelaciones
    C_primeras = [C[1], C[2], C[3], C[4], C[5]] if n > 5 else []
    
    return {
        'N': n,
        'densidad': densidad,
        'racha_max': max(rachas),
        'racha_mean': sum(rachas)/len(rachas),
        'E_k_corta': E_k_corta,
        'E_k_media': E_k_media,
        'E_k_larga': E_k_larga,
        'E_ratio': E_ratio,
        'C_primeras': C_primeras
    }

# Cargar todas las secuencias de mejores
resultados = {0: [], 1: [], 2: [], 3: []}
secuencias_por_N = {}

for N in [70, 80, 90, 100, 110, 120]:
    path = f'mejor_N{N}.json'
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            seq = data['seq']
            mod4 = N % 4
            stats = analizar_seq(seq)
            stats['E'] = data['E']
            stats['F'] = data['F']
            resultados[mod4].append(stats)
            secuencias_por_N[N] = seq

print("\n  📊 ESTADÍSTICAS POR N MOD 4:")
print(f"  {'mod4':>5} {'N':>6} {'E':>8} {'densidad':>10} {'racha_max':>10} {'E_ratio':>10} {'C1':>6} {'C2':>6}")
print("-"*80)

for mod4 in sorted(resultados.keys()):
    if resultados[mod4]:
        for stats in resultados[mod4]:
            C_str = ""
            if len(stats['C_primeras']) >= 2:
                C_str = f"{stats['C_primeras'][0]:>6} {stats['C_primeras'][1]:>6}"
            print(f"  {mod4:>5} {stats['N']:>6} {stats['E']:>8} {stats['densidad']:>10.3f} {stats['racha_max']:>10} {stats['E_ratio']:>10.2f} {C_str}")

# Análisis comparativo
print("\n  🔍 ANÁLISIS COMPARATIVO:")

# 1. Densidad promedio por mod4
for mod4 in sorted(resultados.keys()):
    if resultados[mod4]:
        densidades = [s['densidad'] for s in resultados[mod4]]
        print(f"    mod4={mod4}: densidad media = {sum(densidades)/len(densidades):.3f} (N={[s['N'] for s in resultados[mod4]]})")

# 2. Rachas por mod4
for mod4 in sorted(resultados.keys()):
    if resultados[mod4]:
        rachas = [s['racha_max'] for s in resultados[mod4]]
        print(f"    mod4={mod4}: racha_max media = {sum(rachas)/len(rachas):.1f}")

# 3. ¿Hay diferencias claras?
print("\n  📌 CONCLUSIONES:")
mod2_Ns = [s['N'] for s in resultados[2]]
mod0_Ns = [s['N'] for s in resultados[0]]
mod1_Ns = [s['N'] for s in resultados[1]]
mod3_Ns = [s['N'] for s in resultados[3]]

if len(mod2_Ns) >= 2 and len(mod0_Ns) >= 2:
    dens_mod2 = sum(s['densidad'] for s in resultados[2]) / len(resultados[2])
    dens_mod0 = sum(s['densidad'] for s in resultados[0]) / len(resultados[0])
    print(f"    N≡2 mod4: densidad promedio = {dens_mod2:.3f} (N={mod2_Ns})")
    print(f"    N≡0 mod4: densidad promedio = {dens_mod0:.3f} (N={mod0_Ns})")
    if abs(dens_mod2 - dens_mod0) > 0.02:
        print("    ✅ ¡DIFERENCIA DETECTADA! N≡2 mod4 parece tener densidad distinta.")
    else:
        print("    ~ No hay diferencia clara en densidad.")

# 4. Verificar la regla de C1
print("\n  📊 PRIMERAS AUTOCORRELACIONES (C1, C2):")
for N in [70, 80, 90, 100, 110, 120]:
    if N in secuencias_por_N:
        stats = analizar_seq(secuencias_por_N[N])
        if len(stats['C_primeras']) >= 2:
            print(f"    N={N}: C1={stats['C_primeras'][0]:+3d}, C2={stats['C_primeras'][1]:+3d}")

print("\n" + "="*70)
