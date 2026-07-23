#!/usr/bin/env python3
"""
buscar3.py — buscador LABS reforzado, validado contra ÓPTIMOS REALES.

Mejoras sobre buscar2:
  - Recocido con muchas más iteraciones (la energía incremental lo permite).
  - Temperatura inicial escalada con N, enfriamiento geométrico.
  - PULIDO final: descenso local más-pronunciado (incremental) tras el recocido,
    para asentar en el fondo del valle.

Examen de validación = óptimos EXACTOS calculados por fuerza bruta (verdad
absoluta, no memoria): N13=6, N18=25, N19=29, N20=26.
"""
import math
import random
import labs
from buscar2 import init_C, delta_flip, aplicar

OPT_REAL = {13: 6, 18: 25, 19: 29, 20: 26}


def recocido(N, rng, iters, T0, T1):
    s = [rng.choice([-1, 1]) for _ in range(N)]
    C = init_C(s)
    E = sum(C[k] * C[k] for k in range(1, N))
    bestE, bests = E, s[:]
    for t in range(iters):
        T = T0 * (T1 / T0) ** (t / iters)
        j = rng.randrange(N)
        dE, dC = delta_flip(s, C, j)
        if dE <= 0 or rng.random() < math.exp(-dE / T):
            aplicar(s, C, j, dC)
            E += dE
            if E < bestE:
                bestE, bests = E, s[:]
    return bests


def pulir(s):
    """Descenso local más-pronunciado (incremental) hasta óptimo local."""
    C = init_C(s)
    E = sum(C[k] * C[k] for k in range(1, len(s)))
    mejorando = True
    while mejorando:
        mejorando = False
        bdE, bj, bdC = 0, -1, None
        for j in range(len(s)):
            dE, dC = delta_flip(s, C, j)
            if dE < bdE:
                bdE, bj, bdC = dE, j, dC
        if bj >= 0:
            aplicar(s, C, bj, bdC)
            E += bdE
            mejorando = True
    return E, s


def buscar(N, reinicios=60, iters=80000, semilla=0):
    rng = random.Random(semilla)
    mejorE, mejors = None, None
    for _ in range(reinicios):
        s = recocido(N, rng, iters, T0=2.0 * N, T1=0.1)
        E, s = pulir(s)
        if mejorE is None or E < mejorE:
            mejorE, mejors = E, s[:]
    return mejorE, mejors


if __name__ == "__main__":
    print("=== VALIDACIÓN contra óptimos REALES (fuerza bruta) ===")
    todos_ok = True
    for N, opt in OPT_REAL.items():
        E, s = buscar(N, reinicios=60, iters=80000)
        assert E == labs.energia(s), "incremental != exacto"
        ok = (E == opt)
        todos_ok &= ok
        print(f"  N={N}: E={E}  F={(N*N)/(2.0*E):.4f}  óptimo real={opt}  "
              f"{'ÓPTIMO ✓' if ok else 'le falta'}")
    print(f"\n{'PASA: el buscador alcanza los óptimos reales' if todos_ok else 'aún le falta fuerza'}")

    print("\n=== Mar adentro (mejor F hallado) ===")
    print(f"{'N':>4s} {'E':>8s} {'F':>9s}")
    for N in (30, 40, 50, 60):
        E, s = buscar(N, reinicios=40, iters=100000)
        assert E == labs.energia(s)
        print(f"{N:>4d} {E:>8d} {(N*N)/(2.0*E):>9.4f}", flush=True)
