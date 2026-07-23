#!/usr/bin/env python3
"""
buscar2.py — motor LABS fuerte: energía INCREMENTAL + RECOCIDO SIMULADO.

Mejoras sobre el Día 1:
  - Energía incremental: al voltear el bit j, actualizamos las autocorrelaciones
    en O(N) en vez de recalcular todo en O(N^2). Miles de veces más iteraciones.
  - Recocido simulado (simulated annealing): acepta a veces movimientos peores
    para escapar de óptimos locales — justo lo que nos faltó en N=20.
  - Anti-bug: al final verificamos que la energía incremental == labs.energia()
    exacta. Si no coinciden, hay error y no confiamos.

Objetivo de validación: cerrar la brecha de N=20 (Día 1 dio E=34; óptimo E=26).
"""
import math
import random
import labs

OPTIMO = {13: 6, 20: 26}   # óptimos conocidos para validar


def init_C(s):
    n = len(s)
    C = [0] * n
    for k in range(1, n):
        c = 0
        for i in range(n - k):
            c += s[i] * s[i + k]
        C[k] = c
    return C


def delta_flip(s, C, j):
    """Cambio en energía y en cada C[k] al voltear el bit j (sin aplicarlo)."""
    n = len(s)
    dC = [0] * n
    dE = 0
    sj = s[j]
    for k in range(1, n):
        d = 0
        if j + k < n:
            d -= 2 * sj * s[j + k]
        if j - k >= 0:
            d -= 2 * s[j - k] * sj
        if d:
            nk = C[k] + d
            dE += nk * nk - C[k] * C[k]
            dC[k] = d
    return dE, dC


def aplicar(s, C, j, dC):
    n = len(s)
    for k in range(1, n):
        if dC[k]:
            C[k] += dC[k]
    s[j] = -s[j]


def recocido(N, rng, iters=30000, T0=6.0, T1=0.04):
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
    return bestE, bests


def buscar(N, reinicios=60, semilla=0):
    rng = random.Random(semilla)
    mejorE, mejors = None, None
    for _ in range(reinicios):
        E, s = recocido(N, rng)
        if mejorE is None or E < mejorE:
            mejorE, mejors = E, s
    return mejorE, mejors


if __name__ == "__main__":
    print("=== VALIDACIÓN: ¿cierra la brecha de N=20 (óptimo E=26)? ===")
    for N in (13, 20):
        E, s = buscar(N, reinicios=60)
        E_exacta = labs.energia(s)            # anti-bug: incremental vs exacto
        consistente = (E == E_exacta)
        opt = OPTIMO[N]
        F = (N * N) / (2.0 * E)
        marca = "ÓPTIMO ✓" if E == opt else ("mejor que Día1" if (N == 20 and E < 34) else "")
        print(f"  N={N}: E={E} (exacta={E_exacta} {'OK' if consistente else 'BUG!'}) "
              f"F={F:.4f}  óptimo={opt}  {marca}")

    print("\n=== BÚSQUEDA mar adentro (mejor factor de mérito hallado) ===")
    print(f"{'N':>4s} {'E':>8s} {'F':>9s}")
    for N in (30, 40, 50, 60, 70):
        E, s = buscar(N, reinicios=40)
        assert E == labs.energia(s), "incremental != exacto"
        print(f"{N:>4d} {E:>8d} {(N*N)/(2.0*E):>9.4f}", flush=True)
    print("\nDía 2: motor fuerte (incremental + recocido) operativo y consistente.")
