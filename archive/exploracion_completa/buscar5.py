#!/usr/bin/env python3
"""
buscar5.py — BÚSQUEDA TABÚ (el arma pesada para LABS).

La ILS se clavó en 120 (N=40) porque caía siempre al mismo valle. La tabú lo
evita con MEMORIA: tras voltear un bit, lo marca "tabú" por un tiempo (no se
puede deshacer), forzando a explorar cuesta arriba y salir del valle. Con
"aspiración" (se permite un movimiento tabú si bate el récord global) y
perturbaciones al estancarse.

Objetivo medible y exacto: N=40, óptimo OEIS = 108. Para temprano si lo alcanza.
"""
import random
import labs
from buscar2 import init_C, delta_flip, aplicar

N = 40
OPT = 108


def energia_de(s):
    C = init_C(s)
    return sum(C[k] * C[k] for k in range(1, len(s))), C


def tabu(N, rng, max_iters, tenure, umbral_reinicio):
    s = [rng.choice([-1, 1]) for _ in range(N)]
    E, C = energia_de(s)
    bestE, bests = E, s[:]
    tabu_hasta = [-1] * N
    sin = 0
    for it in range(max_iters):
        elegido = None      # (j, dE, dC)
        respaldo = None     # mejor movimiento ignorando tabú (por si todo tabú)
        for j in range(N):
            dE, dC = delta_flip(s, C, j)
            if respaldo is None or dE < respaldo[1]:
                respaldo = (j, dE, dC)
            permitido = (tabu_hasta[j] <= it) or (E + dE < bestE)  # aspiración
            if permitido and (elegido is None or dE < elegido[1]):
                elegido = (j, dE, dC)
        j, dE, dC = elegido if elegido else respaldo
        aplicar(s, C, j, dC)
        E += dE
        tabu_hasta[j] = it + tenure
        if E < bestE:
            bestE, bests = E, s[:]
            sin = 0
            if bestE <= OPT:
                return bestE, bests
        else:
            sin += 1
            if sin >= umbral_reinicio:           # perturbar desde la mejor
                s = bests[:]
                for _ in range(rng.randint(3, 8)):
                    s[rng.randrange(N)] *= -1
                E, C = energia_de(s)
                tabu_hasta = [-1] * N
                sin = 0
    return bestE, bests


def main():
    rng = random.Random(2024)
    mejorE, mejors = None, None
    presupuesto = 12        # tandas de tabú
    for tanda in range(1, presupuesto + 1):
        E, s = tabu(N, rng, max_iters=120000, tenure=N // 4, umbral_reinicio=3 * N)
        if mejorE is None or E < mejorE:
            mejorE, mejors = E, s[:]
        print(f"  tanda {tanda}: mejor global E={mejorE}  "
              f"F={(N*N)/(2.0*mejorE):.4f}  (óptimo {OPT})", flush=True)
        if mejorE <= OPT:
            break
    assert mejorE == labs.energia(mejors), "incremental != exacto"
    print(f"\nFIN N={N}: E={mejorE}  F={(N*N)/(2.0*mejorE):.4f}  óptimo OEIS={OPT}", flush=True)
    if mejorE == OPT:
        print("¡ÓPTIMO ALCANZADO ✓!  La tabú lo logró.", flush=True)
        print("secuencia:", "".join("+" if x > 0 else "-" for x in mejors), flush=True)
    else:
        print(f"se quedó a {mejorE - OPT} (mejor que la ILS, que dio 120)" if mejorE < 120
              else f"se quedó a {mejorE - OPT}", flush=True)


if __name__ == "__main__":
    main()
