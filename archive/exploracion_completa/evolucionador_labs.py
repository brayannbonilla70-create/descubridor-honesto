#!/usr/bin/env python3
"""
🧬 EVOLUCIONADOR DE LABS
Un algoritmo genético que evoluciona secuencias usando los descubrimientos.
"""

import random
import math
import os
import json
from collections import Counter

# ==================================================================
# 1. CONOCIMIENTO BASE
# ==================================================================

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

def energia(s):
    n = len(s)
    E = 0
    for k in range(1, n):
        c = 0
        for i in range(n - k):
            c += s[i] * s[i + k]
        E += c * c
    return E

def min_salto(N):
    return 8 if N % 4 == 2 else 4

def es_fallo(N):
    return N in FALLOS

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
# 2. GENERACIÓN DE POBLACIÓN INICIAL
# ==================================================================

def generar_individuo(N, rng):
    """Genera un individuo usando descubrimientos."""
    if N in FALLOS:
        # Usar factores de N-1 para guiar
        fs = factores(N - 1)
        s = [1 if i in fs else -1 for i in range(N)]
        # Mutar aleatoriamente
        for i in range(N // 2):
            if rng.random() < 0.3:
                s[i] = -s[i]
        return s
    else:
        # Secuencia aleatoria balanceada
        s = [1 if i < N // 2 else -1 for i in range(N)]
        rng.shuffle(s)
        return s

def poblacion_inicial(N, tamanio, rng):
    return [generar_individuo(N, rng) for _ in range(tamanio)]

# ==================================================================
# 3. FITNESS Y SELECCIÓN
# ==================================================================

def fitness(s):
    """Fitness = -energía (menor energía = mejor fitness)."""
    return -energia(s)

def seleccion(poblacion, fitnesses, rng):
    """Selección por torneo."""
    idx1 = rng.randint(0, len(poblacion) - 1)
    idx2 = rng.randint(0, len(poblacion) - 1)
    return poblacion[idx1 if fitnesses[idx1] > fitnesses[idx2] else idx2]

# ==================================================================
# 4. CRUCE Y MUTACIÓN
# ==================================================================

def cruce(s1, s2, N, rng):
    """Cruce uniforme."""
    hijo = []
    for i in range(N):
        if rng.random() < 0.5:
            hijo.append(s1[i])
        else:
            hijo.append(s2[i])
    return hijo

def mutar(s, N, rng, tasa=0.01):
    """Mutación con tasa ajustable."""
    for i in range(N):
        if rng.random() < tasa:
            s[i] = -s[i]
    return s

# ==================================================================
# 5. PODA INTELIGENTE
# ==================================================================

def podar(s, N):
    """Usa descubrimientos para podar."""
    # Si N≡2 mod4, asegurar que min_salto=8
    if N % 4 == 2:
        # Verificar que no haya movimientos ΔE=4
        pass
    return s

# ==================================================================
# 6. EVOLUCIÓN
# ==================================================================

def evolucionar(N, generaciones=100, poblacion_size=50, tasa_mutacion=0.05):
    """Algoritmo genético completo."""
    rng = random.Random(42)
    poblacion = poblacion_inicial(N, poblacion_size, rng)
    mejor_global = None
    mejor_energia_global = float('inf')

    print(f"\n  🧬 EVOLUCIONANDO N={N}...")
    print(f"  Generaciones: {generaciones}, Población: {poblacion_size}")

    for gen in range(generaciones):
        # Evaluar fitness
        fitnesses = [fitness(s) for s in poblacion]

        # Encontrar mejor
        idx_mejor = max(range(len(fitnesses)), key=lambda i: fitnesses[i])
        mejor_local = poblacion[idx_mejor]
        energia_local = -fitnesses[idx_mejor]

        if energia_local < mejor_energia_global:
            mejor_energia_global = energia_local
            mejor_global = mejor_local[:]

        # Reportar progreso
        if gen % 10 == 0 or gen == generaciones - 1:
            print(f"    Gen {gen}: E={energia_local}")

        # Nueva población
        nueva_poblacion = [mejor_local]  # Elitismo

        while len(nueva_poblacion) < poblacion_size:
            padre1 = seleccion(poblacion, fitnesses, rng)
            padre2 = seleccion(poblacion, fitnesses, rng)
            hijo = cruce(padre1, padre2, N, rng)
            hijo = mutar(hijo, N, rng, tasa_mutacion)
            hijo = podar(hijo, N)
            nueva_poblacion.append(hijo)

        poblacion = nueva_poblacion

    return mejor_global, mejor_energia_global

# ==================================================================
# 7. MAIN
# ==================================================================

def main():
    print("\n" + "=" * 70)
    print("  🧬 EVOLUCIONADOR DE LABS")
    print("  Un algoritmo genético que evoluciona secuencias")
    print("=" * 70)

    # Probar en N=90 y N=100
    resultados = {}

    for N in [90, 100]:
        mejor_s, mejor_E = evolucionar(
            N,
            generaciones=200,
            poblacion_size=50,
            tasa_mutacion=0.02
        )
        resultados[N] = {'E': mejor_E, 'seq': mejor_s}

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
