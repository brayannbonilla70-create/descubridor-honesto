#!/usr/bin/env python3
"""
buscar4.py — Búsqueda Local Iterada (ILS) para cerrar el hueco de N=40.

ILS: en vez de reiniciar al azar, PERTURBA la mejor solución (voltea unos pocos
bits) y la vuelve a pulir. Así explora el paisaje de óptimos locales, mucho más
potente que los reinicios ciegos. Es el caballo de batalla real para LABS.

Objetivo medible y exacto: N=40, óptimo conocido (OEIS A102780) = E 108.
Para temprano si lo alcanza. Verdad, no humo.
"""
import random
import labs
from buscar3 import pulir, recocido

N = 40
OPT = 108


def perturbar(s, rng, k):
    s = s[:]
    for j in rng.sample(range(len(s)), k):
        s[j] = -s[j]
    return s


def main():
    rng = random.Random(12345)
    # Arranque: recocido + pulido
    s = recocido(N, rng, iters=200000, T0=2.0 * N, T1=0.1)
    bestE, bests = pulir(s)
    print(f"Arranque: E={bestE}  (óptimo conocido {OPT})", flush=True)

    sin_mejora = 0
    for it in range(1, 40001):
        k = rng.randint(2, 6)
        Ec, sc = pulir(perturbar(bests, rng, k))
        if Ec < bestE:
            bestE, bests = Ec, sc[:]
            sin_mejora = 0
            print(f"  it {it}: NUEVO mejor E={bestE}  F={(N*N)/(2.0*bestE):.4f}", flush=True)
            if bestE <= OPT:
                print("  >>> ¡ALCANZÓ EL ÓPTIMO CONOCIDO!", flush=True)
                break
        else:
            sin_mejora += 1
            if sin_mejora >= 500:   # diversificar con recocido fresco
                s = recocido(N, rng, iters=150000, T0=2.0 * N, T1=0.1)
                E2, s2 = pulir(s)
                if E2 < bestE:
                    bestE, bests = E2, s2[:]
                    print(f"  (diversif. it {it}) mejor E={bestE}", flush=True)
                sin_mejora = 0
        if it % 1000 == 0:
            print(f"  ...it {it}, mejor E={bestE}", flush=True)

    assert bestE == labs.energia(bests), "incremental != exacto"
    print(f"\nFIN N={N}: mejor E={bestE}  F={(N*N)/(2.0*bestE):.4f}  óptimo conocido={OPT}", flush=True)
    print("ÓPTIMO ALCANZADO ✓" if bestE == OPT
          else f"se quedó a {bestE - OPT} del óptimo (E={bestE})", flush=True)
    if bestE == OPT:
        print("secuencia óptima:", "".join("+" if x > 0 else "-" for x in bests), flush=True)


if __name__ == "__main__":
    main()
