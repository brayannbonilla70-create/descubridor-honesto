#!/usr/bin/env python3
"""
buscar_tabu.py — solver TABÚ parametrizable, para subir la escalera de OEIS.

Uso: python buscar_tabu.py <N> <óptimo_OEIS> [tandas]
La tabú alcanzó N=40 (108). Aquí la reusamos para N=50, 60, ... validando cada
peldaño contra la verdad de OEIS A102780.
"""
import sys
import random
import labs
from buscar2 import init_C, delta_flip, aplicar


def energia_de(s):
    C = init_C(s)
    return sum(C[k] * C[k] for k in range(1, len(s))), C


def tabu(N, OPT, rng, max_iters, tenure, umbral):
    s = [rng.choice([-1, 1]) for _ in range(N)]
    E, C = energia_de(s)
    bestE, bests = E, s[:]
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
            if bestE <= OPT:
                return bestE, bests
        else:
            sin += 1
            if sin >= umbral:
                s = bests[:]
                for _ in range(rng.randint(3, 8)):
                    s[rng.randrange(N)] *= -1
                E, C = energia_de(s)
                tabu_h = [-1] * N
                sin = 0
    return bestE, bests


def main():
    N = int(sys.argv[1])
    OPT = int(sys.argv[2])
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    rng = random.Random(7)
    mejorE, mejors = None, None
    for t in range(1, tandas + 1):
        E, s = tabu(N, OPT, rng, max_iters=200000, tenure=N // 4, umbral=3 * N)
        if mejorE is None or E < mejorE:
            mejorE, mejors = E, s[:]
        print(f"  tanda {t}: mejor E={mejorE}  F={(N*N)/(2.0*mejorE):.4f}  (óptimo {OPT})", flush=True)
        if mejorE <= OPT:
            break
    assert mejorE == labs.energia(mejors), "incremental != exacto"
    print(f"\nFIN N={N}: E={mejorE}  F={(N*N)/(2.0*mejorE):.4f}  óptimo OEIS={OPT}", flush=True)
    if mejorE == OPT:
        print("¡ÓPTIMO ALCANZADO ✓!", flush=True)
        print("secuencia:", "".join("+" if x > 0 else "-" for x in mejors), flush=True)
    else:
        print(f"se quedó a {mejorE - OPT} del óptimo", flush=True)


if __name__ == "__main__":
    main()
