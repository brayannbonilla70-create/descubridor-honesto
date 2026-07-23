#!/usr/bin/env python3
"""
🔥 HÍBRIDO EXTREMO — Versión con más poder de cómputo
"""

import os
import sys
import json
import random
import math
import ctypes
import subprocess
import time
from collections import Counter

DIR = os.path.dirname(os.path.abspath(__file__))

# ==================================================================
# 1. CONOCIMIENTO BASE
# ==================================================================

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

# ==================================================================
# 2. MOTOR C
# ==================================================================

def compilar_motor():
    src = os.path.join(DIR, 'labs_motor.c')
    lib = os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src) > os.path.getmtime(lib):
        subprocess.run(['gcc','-O3','-march=native','-ffast-math',
                        '-shared','-fPIC','-o',lib,src], check=True)
    l = ctypes.CDLL(lib)
    l.labs_rng_seed.restype = None
    l.labs_rng_seed.argtypes = [ctypes.c_uint64]
    l.labs_tabu_run.restype = ctypes.c_longlong
    l.labs_tabu_run.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_longlong,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_int)]
    return l

def refinar(s, N, OPT=0, iters=15_000_000):
    lib = compilar_motor()
    rng = random.Random(42)
    lib.labs_rng_seed(ctypes.c_uint64(rng.randint(1, 2**63)))
    s_in = (ctypes.c_int * N)(*s)
    s_best = (ctypes.c_int * N)()
    E = lib.labs_tabu_run(s_in, N, OPT, iters, max(4, N//4), 2*N, 150, s_best)
    return int(E), list(s_best)

# ==================================================================
# 3. GENÉTICO MEJORADO
# ==================================================================

def generar_individuo(N, rng):
    if N in FALLOS:
        fs = factores(N - 1)
        s = [1 if i in fs else -1 for i in range(N)]
        for i in range(N // 2):
            if rng.random() < 0.3:
                s[i] = -s[i]
        return s
    else:
        s = [1 if i < N // 2 else -1 for i in range(N)]
        rng.shuffle(s)
        return s

def energia(s):
    n = len(s)
    E = 0
    for k in range(1, n):
        c = 0
        for i in range(n - k):
            c += s[i] * s[i + k]
        E += c * c
    return E

def fitness(s):
    return -energia(s)

def seleccion(poblacion, fitnesses, rng):
    idx1 = rng.randint(0, len(poblacion) - 1)
    idx2 = rng.randint(0, len(poblacion) - 1)
    return poblacion[idx1 if fitnesses[idx1] > fitnesses[idx2] else idx2]

def cruce(s1, s2, N, rng):
    hijo = []
    for i in range(N):
        if rng.random() < 0.5:
            hijo.append(s1[i])
        else:
            hijo.append(s2[i])
    return hijo

def mutar(s, N, rng, tasa=0.02):
    for i in range(N):
        if rng.random() < tasa:
            s[i] = -s[i]
    return s

def evolucionar_genetico(N, generaciones=100, poblacion_size=30, rng=None):
    if rng is None:
        rng = random.Random(42)
    poblacion = [generar_individuo(N, rng) for _ in range(poblacion_size)]
    mejor_global = None
    mejor_energia_global = float('inf')

    for gen in range(generaciones):
        fitnesses = [fitness(s) for s in poblacion]
        idx_mejor = max(range(len(fitnesses)), key=lambda i: fitnesses[i])
        mejor_local = poblacion[idx_mejor]
        energia_local = -fitnesses[idx_mejor]

        if energia_local < mejor_energia_global:
            mejor_energia_global = energia_local
            mejor_global = mejor_local[:]

        nueva_poblacion = [mejor_local]
        while len(nueva_poblacion) < poblacion_size:
            padre1 = seleccion(poblacion, fitnesses, rng)
            padre2 = seleccion(poblacion, fitnesses, rng)
            hijo = cruce(padre1, padre2, N, rng)
            hijo = mutar(hijo, N, rng, 0.02)
            nueva_poblacion.append(hijo)
        poblacion = nueva_poblacion

    return mejor_global, mejor_energia_global

# ==================================================================
# 4. HÍBRIDO EXTREMO
# ==================================================================

def hibrido_extremo(N):
    print(f"\n  🔥 HÍBRIDO EXTREMO N={N}")
    print(f"    Genético: 100 gens, 30 individuos")
    print(f"    Refinamientos: 3 (15M iteraciones c/u)")

    rng = random.Random(42)
    
    # Fase 1: Genético
    s_gen, E_gen = evolucionar_genetico(N, generaciones=100, poblacion_size=30, rng=rng)
    print(f"    Genético: E={E_gen:.0f}")

    # Fase 2: Refinar
    for i in range(3):
        E_ref, s_ref = refinar(s_gen, N, iters=15_000_000)
        print(f"    Refinamiento {i+1}: E={E_ref}")
        if E_ref < E_gen:
            E_gen = E_ref
            s_gen = s_ref

    return s_gen, E_gen

# ==================================================================
# 5. MAIN
# ==================================================================

def main():
    print("\n" + "=" * 70)
    print("  🔥 HÍBRIDO EXTREMO")
    print("  Versión con más poder de cómputo")
    print("=" * 70)

    resultados = {}

    for N in [90, 100]:
        s, E = hibrido_extremo(N)
        resultados[N] = {'E': E, 'seq': s}

    print("\n" + "=" * 70)
    print("  📊 RESULTADOS FINALES")
    print("=" * 70)

    for N, data in resultados.items():
        seq = ''.join('+' if x > 0 else '-' for x in data['seq'])
        print(f"  N={N}: E={data['E']}")
        print(f"    Secuencia: {seq[:60]}...")

    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()
