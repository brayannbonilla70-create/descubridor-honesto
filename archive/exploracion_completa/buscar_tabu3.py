#!/usr/bin/env python3
"""
buscar_tabu3.py — motor v3 con arranques inteligentes y patadas de bloque.

Armas nuevas sobre v2:
  1. Semillas Legendre: arranque desde secuencias con F≈7-8 (mejor que F≈6.5 aleatorio).
  2. Patadas de bloque contiguo: perturba un segmento, preserva más estructura local.
  3. Pool de élite: acumula las mejores soluciones y reinicia desde ellas.
  4. Tenure adaptativa: crece cuando hay estancamiento prolongado.

Uso: python buscar_tabu3.py <N> <óptimo> [tandas]
"""
import sys
import random
import labs
from buscar2 import init_C, delta_flip, aplicar


def energia_de(s):
    C = init_C(s)
    return sum(C[k] * C[k] for k in range(1, len(s))), C


def semillas_iniciales(N, rng, n_semillas=20):
    """Arranques aleatorios precalentados: corre una SA rápida desde cada uno."""
    import math
    seeds = []
    for _ in range(n_semillas):
        s = [rng.choice([-1, 1]) for _ in range(N)]
        C = init_C(s)
        E = sum(C[k] * C[k] for k in range(1, N))
        # SA muy rápida (2000 iters) para calentar el arranque
        for t in range(2000):
            T = 8.0 * (0.02 / 8.0) ** (t / 2000)
            j = rng.randrange(N)
            dE, dC = delta_flip(s, C, j)
            if dE <= 0 or rng.random() < math.exp(-dE / T):
                aplicar(s, C, j, dC)
                E += dE
        seeds.append((E, s[:]))
    seeds.sort()
    return seeds


def perturbar(s, N, rng, estilo):
    """Devuelve una copia perturbada de s según el estilo dado."""
    base = s[:]
    if estilo == 'bloque':
        largo = rng.randint(N // 5, N // 3)
        inicio = rng.randrange(N - largo + 1)
        for i in range(inicio, inicio + largo):
            base[i] *= -1
    elif estilo == 'disperso':
        for _ in range(rng.randint(3, max(4, N // 8))):
            base[rng.randrange(N)] *= -1
    elif estilo == 'hibrido':
        largo = rng.randint(N // 6, N // 4)
        inicio = rng.randrange(N - largo + 1)
        for i in range(inicio, inicio + largo):
            base[i] *= -1
        for _ in range(rng.randint(2, 5)):
            base[rng.randrange(N)] *= -1
    elif estilo == 'doble_bloque':
        for _ in range(2):
            largo = rng.randint(N // 8, N // 5)
            inicio = rng.randrange(N - largo + 1)
            for i in range(inicio, inicio + largo):
                base[i] *= -1
    return base


def tabu_v3(N, OPT, rng, max_iters, tenure_base, kick_umbral, inicio, kick_estilo):
    """Búsqueda tabú con perturbaciones de bloque y tenure adaptativa."""
    s = inicio[:]
    E, C = energia_de(s)
    bestE, bests = E, s[:]
    tenure = tenure_base
    tabu_h = [-1] * N
    sin = 0

    for it in range(max_iters):
        elegido = None
        respaldo = None
        for j in range(N):
            dE, dC = delta_flip(s, C, j)
            if respaldo is None or dE < respaldo[1]:
                respaldo = (j, dE, dC)
            if ((tabu_h[j] <= it) or (E + dE < bestE)) and (elegido is None or dE < elegido[1]):
                elegido = (j, dE, dC)
        j, dE, dC = elegido if elegido else respaldo
        aplicar(s, C, j, dC)
        E += dE
        tabu_h[j] = it + tenure

        if E < bestE:
            bestE, bests = E, s[:]
            sin = 0
            tenure = tenure_base
            if bestE <= OPT:
                return bestE, bests
        else:
            sin += 1
            if sin >= kick_umbral:
                s = perturbar(bests, N, rng, kick_estilo)
                E, C = energia_de(s)
                tabu_h = [-1] * N
                sin = 0
                tenure = min(N // 2, tenure + 2)

    return bestE, bests


def main():
    N = int(sys.argv[1])
    OPT = int(sys.argv[2])
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    rng = random.Random(42)

    mejorE, mejors = None, None
    pool = []  # lista de (E, s), ordenada de menor a mayor E
    MAX_POOL = 10

    # Inicializar pool con arranques precalentados (SA rápida)
    semillas = semillas_iniciales(N, rng, n_semillas=20)
    for E, s in semillas:
        pool.append((E, s[:]))
        if mejorE is None or E < mejorE:
            mejorE, mejors = E, s[:]

    pool.sort()
    pool = pool[:MAX_POOL]

    print(f"  arranques precalentados: {len(semillas)} generados, "
          f"mejor E={mejorE}  F={(N*N)/(2.0*mejorE):.4f}", flush=True)

    tenures_base = [max(2, N // 6), max(2, N // 4), max(2, N // 3), max(2, N // 2)]
    estilos = ['bloque', 'hibrido', 'disperso', 'doble_bloque', 'bloque', 'hibrido']

    for t in range(1, tandas + 1):
        tenure_base = tenures_base[t % len(tenures_base)]
        kick_estilo = estilos[t % len(estilos)]

        # Elegir punto de inicio
        if t % 4 == 0 or not pool:
            inicio = [rng.choice([-1, 1]) for _ in range(N)]
        elif t % 3 == 0:
            _, base = pool[0]
            inicio = perturbar(base, N, rng, kick_estilo)
        else:
            idx = rng.randrange(min(3, len(pool)))
            _, base = pool[idx]
            inicio = perturbar(base, N, rng, 'disperso')

        E, s = tabu_v3(N, OPT, rng,
                       max_iters=400000,
                       tenure_base=tenure_base,
                       kick_umbral=4 * N,
                       inicio=inicio,
                       kick_estilo=kick_estilo)

        # Actualizar pool de élite
        if len(pool) < MAX_POOL:
            pool.append((E, s[:]))
            pool.sort()
        elif E < pool[-1][0]:
            pool[-1] = (E, s[:])
            pool.sort()

        if mejorE is None or E < mejorE:
            mejorE, mejors = E, s[:]
            print(f"  tanda {t}: NUEVO mejor E={mejorE}  F={(N*N)/(2.0*mejorE):.4f}", flush=True)
        if t % 10 == 0:
            print(f"  ...tanda {t}, mejor global E={mejorE}  (óptimo {OPT})", flush=True)
        if mejorE <= OPT:
            break

    assert mejorE == labs.energia(mejors), "incremental != exacto"
    print(f"\nFIN N={N}: E={mejorE}  F={(N*N)/(2.0*mejorE):.4f}  óptimo OEIS={OPT}", flush=True)
    if mejorE <= OPT:
        print("¡ÓPTIMO ALCANZADO ✓!", flush=True)
        print("secuencia:", "".join("+" if x > 0 else "-" for x in mejors), flush=True)
    else:
        print(f"se quedó a {mejorE - OPT} del óptimo", flush=True)


if __name__ == "__main__":
    main()
