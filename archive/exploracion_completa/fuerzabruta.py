#!/usr/bin/env python3
"""
fuerzabruta.py — VERDAD ABSOLUTA por enumeración exacta (para N pequeño).

En vez de confiar en valores "conocidos" de memoria (que pueden estar mal),
calculamos el óptimo LABS REAL enumerando TODAS las secuencias. Para N<=22 es
factible. Esto nos da el blanco verdadero contra el cual medir al buscador.
Usamos la simetría s[0]=+1 (negar toda la secuencia no cambia la energía) para
recorrer la mitad.
"""
import sys
import itertools


def energia_min(N):
    mejor = None
    # s[0] fijo en +1 (simetría de negación); iteramos s[1..N-1]
    for resto in itertools.product((-1, 1), repeat=N - 1):
        s = (1,) + resto
        E = 0
        for k in range(1, N):
            c = 0
            for i in range(N - k):
                c += s[i] * s[i + k]
            E += c * c
        if mejor is None or E < mejor:
            mejor = E
    return mejor


if __name__ == "__main__":
    Ns = [int(x) for x in sys.argv[1:]] or [13, 18, 19, 20]
    print(f"{'N':>4s} {'E óptima REAL':>14s} {'F óptimo':>10s}")
    for N in Ns:
        E = energia_min(N)
        print(f"{N:>4d} {E:>14d} {(N*N)/(2.0*E):>10.4f}", flush=True)
