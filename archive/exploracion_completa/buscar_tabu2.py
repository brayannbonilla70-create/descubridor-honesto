#!/usr/bin/env python3
"""
buscar_tabu2.py — tabú REFORZADA y DIVERSA para romper el muro de N=50.

La tabú simple se clavó en 161 (óptimo 153) porque cada tanda hacía lo mismo.
Aquí diversificamos: variamos la MEMORIA (tenure), alternamos perturbar desde la
mejor solución vs desde cero, damos patadas de tamaño variable, y mucho más
presupuesto. Grind paciente. Para temprano si alcanza el óptimo.

Uso: python buscar_tabu2.py <N> <óptimo> [tandas]
"""
import sys
import random
import labs
from buscar2 import init_C, delta_flip, aplicar


def energia_de(s):
    C = init_C(s)
    return sum(C[k] * C[k] for k in range(1, len(s))), C


def tabu(N, OPT, rng, max_iters, tenure, umbral, desde_mejor, kick):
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
                base = bests[:] if desde_mejor else [rng.choice([-1, 1]) for _ in range(N)]
                for _ in range(rng.randint(*kick)):
                    base[rng.randrange(N)] *= -1
                s = base
                E, C = energia_de(s)
                tabu_h = [-1] * N
                sin = 0
    return bestE, bests


def main():
    N = int(sys.argv[1])
    OPT = int(sys.argv[2])
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    rng = random.Random(99)
    mejorE, mejors = None, None
    tenures = [max(2, N // 6), max(2, N // 4), max(2, N // 3), max(2, N // 2)]
    for t in range(1, tandas + 1):
        tenure = tenures[t % len(tenures)]
        desde_mejor = (t % 3 != 0)              # 2/3 desde la mejor, 1/3 desde cero
        kick = (3, 14) if t % 4 == 0 else (3, 8)
        E, s = tabu(N, OPT, rng, max_iters=400000, tenure=tenure,
                    umbral=4 * N, desde_mejor=desde_mejor, kick=kick)
        if mejorE is None or E < mejorE:
            mejorE, mejors = E, s[:]
            print(f"  tanda {t}: NUEVO mejor E={mejorE}  F={(N*N)/(2.0*mejorE):.4f}", flush=True)
        if t % 10 == 0:
            print(f"  ...tanda {t}, mejor global E={mejorE}  (óptimo {OPT})", flush=True)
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
