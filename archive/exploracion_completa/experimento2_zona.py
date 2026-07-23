#!/usr/bin/env python3
"""
experimento2_zona.py — Inicializador dirigido por zona de energía.

OBSERVACIÓN: En la huella E=311, la zona k_media_larga (k=35..52) carga
97/311 = 31% de la energía total, desproporcionadamente.

HIPÓTESIS: Si generamos puntos de inicio donde esa zona ya está baja,
el tabú tiene menos trabajo para llegar al óptimo.

Cómo funciona:
  1. Genera N secuencias aleatorias
  2. Las ordena por E_zona_media_larga (no por E total)
  3. Usa las mejores como semillas para el tabú
  4. Compara convergencia con el inicio aleatorio estándar

Uso:
  python3 experimento2_zona.py [N] [OPT]
  python3 experimento2_zona.py 70 308
"""

import sys
import os
import json
import math
import random
import time

DIR = os.path.dirname(os.path.abspath(__file__))
N   = int(sys.argv[1]) if len(sys.argv) > 1 else 70
OPT = int(sys.argv[2]) if len(sys.argv) > 2 else 308


# ── energía y autocorrelaciones ───────────────────────────────────────────────

def calcular_C(s):
    n = len(s)
    C = [0] * n
    for k in range(1, n):
        c = sum(s[i] * s[i+k] for i in range(n-k))
        C[k] = c
    return C


def energia_total(C, N):
    return sum(C[k]*C[k] for k in range(1, N))


def energia_zona(C, N, zona_inicio, zona_fin):
    """Energía acumulada en el rango de lags [zona_inicio, zona_fin)."""
    return sum(C[k]*C[k] for k in range(zona_inicio, min(zona_fin, N)))


def zonas(N):
    q = N // 4
    return {
        'corta':       (1,     q),
        'media_corta': (q,     2*q),
        'media_larga': (2*q,   3*q),
        'larga':       (3*q,   N),
    }


# ── tabú simple (Python) para medir convergencia ─────────────────────────────

def tabu_simple(s_inicio, N, OPT, max_iters=80_000, tenure=None):
    if tenure is None:
        tenure = max(4, N // 8)

    s = s_inicio[:]
    C = calcular_C(s)
    E = energia_total(C, N)

    bestE = E
    bests = s[:]
    tabu_h = [-1] * N

    for it in range(max_iters):
        mejor_j  = -1
        mejor_dE = float('inf')
        resp_j   = 0
        resp_dE  = float('inf')

        for j in range(N):
            sj = s[j]
            dE = 0
            for k in range(1, N):
                old_c = C[k]
                new_c = old_c
                if j + k < N: new_c -= 2 * sj * s[j+k]
                if j >= k:    new_c -= 2 * sj * s[j-k]
                dE += new_c*new_c - old_c*old_c

            if dE < resp_dE:
                resp_dE = dE; resp_j = j
            if (tabu_h[j] <= it or E + dE < bestE) and dE < mejor_dE:
                mejor_dE = dE; mejor_j = j

        j = mejor_j if mejor_j >= 0 else resp_j
        sj = s[j]
        for k in range(1, N):
            if j + k < N: C[k] -= 2 * sj * s[j+k]
            if j >= k:    C[k] -= 2 * sj * s[j-k]
        s[j] = -sj
        E += mejor_dE if mejor_j >= 0 else resp_dE
        tabu_h[j] = it + tenure

        if E < bestE:
            bestE = E
            bests = s[:]
            if bestE <= OPT:
                return bestE, bests, it

    return bestE, bests, max_iters


# ── generar candidatos optimizados por zona ───────────────────────────────────

def generar_candidatos_zona(N, n_candidatos, zona_target, rng, n_pool=500):
    """
    Genera n_pool secuencias aleatorias y devuelve las n_candidatos
    con menor energía en la zona_target.
    """
    z_ini, z_fin = zona_target

    pool = []
    for _ in range(n_pool):
        s = [rng.choice([-1, 1]) for _ in range(N)]
        C = calcular_C(s)
        E_zona = energia_zona(C, N, z_ini, z_fin)
        E_total = energia_total(C, N)
        pool.append((E_zona, E_total, s))

    pool.sort(key=lambda x: x[0])
    return pool[:n_candidatos]


def generar_candidatos_aleatorios(N, n_candidatos, rng):
    """Control: candidatos seleccionados por E_total (método estándar)."""
    pool = []
    for _ in range(n_candidatos * 10):
        s = [rng.choice([-1, 1]) for _ in range(N)]
        C = calcular_C(s)
        E = energia_total(C, N)
        pool.append((E, s))
    pool.sort()
    return [(e, s) for e, s in pool[:n_candidatos]]


# ── experimento: comparar convergencia ───────────────────────────────────────

def correr_experimento(N, OPT, n_rondas=30, rng_seed=42):
    rng = random.Random(rng_seed)
    z = zonas(N)

    zona_ml = z['media_larga']  # la zona problemática

    print(f"\n  N={N}  OPT={OPT}  rondas={n_rondas}")
    print(f"  Zona problemática: k={zona_ml[0]}..{zona_ml[1]-1}\n")
    print(f"  {'Método':<25} {'E_media':>8} {'E_min':>7} "
          f"{'F_min':>8} {'iters_media':>12}")
    print(f"  {'-'*65}")

    resultados = {}

    for nombre, gen_fn in [
        ("aleatorio_standard",
         lambda: [(e, s) for e, s in generar_candidatos_aleatorios(N, 1, rng)]),
        ("zona_media_larga_baja",
         lambda: [(ez, et, s) for ez, et, s in generar_candidatos_zona(N, 1, zona_ml, rng)]),
    ]:
        Es = []
        its = []

        for ronda in range(n_rondas):
            cands = gen_fn()
            if len(cands[0]) == 3:
                _, _, s0 = cands[0]
            else:
                _, s0 = cands[0]

            E, _, it = tabu_simple(s0, N, OPT, max_iters=50_000)
            Es.append(E)
            its.append(it)

            if (ronda + 1) % 5 == 0:
                print(f"    {nombre[:25]}: ronda {ronda+1}/{n_rondas}  "
                      f"E={E}  F={N*N/(2.0*E):.3f}", flush=True)

        e_media = sum(Es) / len(Es)
        e_min   = min(Es)
        it_med  = sum(its) / len(its)
        resultados[nombre] = {'E_media': e_media, 'E_min': e_min,
                              'F_min': N*N/(2.0*e_min), 'iters_media': it_med,
                              'todas': Es}

        print(f"\n  {nombre:<25} {e_media:>8.1f} {e_min:>7}  "
              f"{N*N/(2.0*e_min):>7.4f}  {it_med:>12.0f}")

    # ── análisis comparativo ──────────────────────────────────────────────────
    print(f"\n{'='*65}")
    E_al  = resultados['aleatorio_standard']['E_media']
    E_zo  = resultados['zona_media_larga_baja']['E_media']
    mejora = (E_al - E_zo) / E_al * 100

    if mejora > 0:
        print(f"\n  ✓ Inicio por zona reduce E_media en {mejora:.1f}%")
        print(f"  → La hipótesis se sostiene: atacar k_media_larga primero ayuda")
    else:
        print(f"\n  ✗ Inicio por zona NO mejora el resultado ({mejora:.1f}%)")
        print(f"  → El tabú corrige la zona rápidamente de todas formas")

    # Guardar resultados
    out = os.path.join(DIR, f'exp2_zona_N{N}.json')
    with open(out, 'w') as f:
        json.dump({k: {kk: vv for kk, vv in v.items() if kk != 'todas'}
                   for k, v in resultados.items()}, f, indent=2)
    print(f"\n  Resultados guardados en {out}")

    return resultados


# ── main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════╗")
    print("║  EXPERIMENTO 2 — Inicializador Dirigido por Zona    ║")
    print("╚══════════════════════════════════════════════════════╝")

    t0 = time.time()
    resultados = correr_experimento(N, OPT, n_rondas=20)
    elapsed = time.time() - t0
    print(f"\n  Tiempo total: {elapsed:.1f}s")
