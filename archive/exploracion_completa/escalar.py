#!/usr/bin/env python3
"""
escalar.py — sube la escalera LABS peldaño a peldaño, sin parar.

Cuando alcanza el mejor conocido para N, avanza automáticamente al siguiente.
Si no hay óptimo de referencia para un N, busca lo mejor posible y avanza
al agotar las tandas (reporta honestamente que no tenía blanco).

Uso: python escalar.py <N_inicio> [N_fin] [tandas_por_N]
  N_inicio     : primer peldaño a subir (ej. 70)
  N_fin        : último peldaño (default 200)
  tandas_por_N : intentos de búsqueda por cada N (default 300)

Ejemplo: python escalar.py 70 150 300
"""
import sys
import random
import math
import labs
from buscar2 import init_C, delta_flip, aplicar

# Mejores conocidos de OEIS A102780 (verificados o reportados en literatura).
# None = sin referencia confiable; el programa buscará y avanzará sin blanco.
MEJOR_CONOCIDO = {
    20:  26,
    30:  59,
    40:  108,
    50:  153,
    60:  218,
    70:  308,
    # A partir de aquí los valores son "mejor conocido" en literatura,
    # no necesariamente óptimo probado. Iremos completando esta tabla.
}


def energia_de(s):
    C = init_C(s)
    return sum(C[k] * C[k] for k in range(1, len(s))), C


def semillas_iniciales(N, rng, n_semillas=20):
    """Arranques precalentados con SA rápida para dar F alto de salida."""
    seeds = []
    for _ in range(n_semillas):
        s = [rng.choice([-1, 1]) for _ in range(N)]
        C = init_C(s)
        E = sum(C[k] * C[k] for k in range(1, N))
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
    """Copia perturbada de s según estilo. Kicks más agresivos para N grande."""
    base = s[:]
    # Para N>=60 los bloques son más grandes para escapar cuencas profundas
    escala = max(1.0, N / 50.0)
    if estilo == 'bloque':
        largo = rng.randint(int(N // 4), int(N // 2))   # antes N//5..N//3
        inicio = rng.randrange(N - largo + 1)
        for i in range(inicio, inicio + largo):
            base[i] *= -1
    elif estilo == 'disperso':
        n_bits = rng.randint(int(N // 6), int(N // 4))   # antes 3..N//8
        for _ in range(n_bits):
            base[rng.randrange(N)] *= -1
    elif estilo == 'hibrido':
        largo = rng.randint(int(N // 5), int(N // 3))
        inicio = rng.randrange(N - largo + 1)
        for i in range(inicio, inicio + largo):
            base[i] *= -1
        for _ in range(rng.randint(3, 8)):
            base[rng.randrange(N)] *= -1
    elif estilo == 'doble_bloque':
        for _ in range(2):
            largo = rng.randint(int(N // 6), int(N // 4))
            inicio = rng.randrange(N - largo + 1)
            for i in range(inicio, inicio + largo):
                base[i] *= -1
    elif estilo == 'terremoto':
        # Kick extremo: voltear N//2 bits aleatorios — escapa cualquier cuenca
        for _ in range(N // 2):
            base[rng.randrange(N)] *= -1
    elif estilo == 'inverso':
        # Invertir toda la segunda mitad de la secuencia
        mitad = N // 2
        base[mitad:] = [-x for x in base[mitad:]]
    return base


def tabu_v3(N, OPT, rng, max_iters, tenure_base, kick_umbral, inicio, kick_estilo):
    """Búsqueda tabú con bloque + tenure adaptativa. Para cuando E <= OPT."""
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
            if OPT is not None and bestE <= OPT:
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


def buscar_N(N, OPT, tandas, rng):
    """Corre la búsqueda completa para un N dado. Devuelve (mejorE, mejors)."""
    tiene_blanco = OPT is not None
    blanco_str = f"óptimo={OPT}" if tiene_blanco else "sin óptimo de referencia"
    print(f"\n{'='*60}", flush=True)
    print(f"  PELDAÑO N={N}  ({blanco_str})", flush=True)
    print(f"{'='*60}", flush=True)

    mejorE, mejors = None, None
    pool = []
    MAX_POOL = 10

    semillas = semillas_iniciales(N, rng, n_semillas=20)
    for E, s in semillas:
        pool.append((E, s[:]))
        if mejorE is None or E < mejorE:
            mejorE, mejors = E, s[:]
    pool.sort()
    pool = pool[:MAX_POOL]
    print(f"  arranques precalentados: mejor E={mejorE}  F={(N*N)/(2.0*mejorE):.4f}", flush=True)

    tenures_base = [max(2, N // 6), max(2, N // 4), max(2, N // 3), max(2, N // 2)]
    estilos = ['bloque', 'hibrido', 'disperso', 'doble_bloque',
               'bloque', 'terremoto', 'hibrido', 'inverso']

    for t in range(1, tandas + 1):
        tenure_base = tenures_base[t % len(tenures_base)]
        kick_estilo = estilos[t % len(estilos)]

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
            print(f"  ...tanda {t}, mejor global E={mejorE}  ({blanco_str})", flush=True)
        if tiene_blanco and mejorE <= OPT:
            break

    assert mejorE == labs.energia(mejors), f"N={N}: incremental != exacto"
    F = (N * N) / (2.0 * mejorE)
    print(f"\n  RESULTADO N={N}: E={mejorE}  F={F:.4f}", flush=True)

    if tiene_blanco and mejorE <= OPT:
        print(f"  ¡ÓPTIMO ALCANZADO ✓! (en tanda {t})", flush=True)
    elif tiene_blanco:
        print(f"  quedó a {mejorE - OPT} del óptimo tras {tandas} tandas", flush=True)
    else:
        print(f"  mejor hallado tras {tandas} tandas (sin referencia conocida)", flush=True)

    print(f"  secuencia: {''.join('+' if x > 0 else '-' for x in mejors)}", flush=True)
    return mejorE, mejors


def main():
    N_inicio = int(sys.argv[1]) if len(sys.argv) > 1 else 70
    N_fin    = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    tandas   = int(sys.argv[3]) if len(sys.argv) > 3 else 300

    semilla  = int(sys.argv[4]) if len(sys.argv) > 4 else 42
    rng = random.Random(semilla)

    print(f"ESCALERA LABS: N={N_inicio}..{N_fin}, {tandas} tandas  semilla={semilla}", flush=True)
    print(f"Motor: tabú v3 (bloque + pool élite + tenure adaptativa)", flush=True)

    resultados = []
    N = N_inicio
    paso = 10  # avanzar de 10 en 10

    while N <= N_fin:
        OPT = MEJOR_CONOCIDO.get(N)
        mejorE, mejors = buscar_N(N, OPT, tandas, rng)
        resultados.append((N, mejorE, (N * N) / (2.0 * mejorE), OPT))

        # Si encontramos mejor que el conocido, actualizar tabla para el log
        if OPT is None or mejorE < OPT:
            MEJOR_CONOCIDO[N] = mejorE

        N += paso

    print(f"\n{'='*60}", flush=True)
    print(f"  RESUMEN ESCALERA", flush=True)
    print(f"{'='*60}", flush=True)
    print(f"  {'N':>4}  {'E':>6}  {'F':>7}  {'ref':>6}  estado", flush=True)
    for N, E, F, ref in resultados:
        if ref is None:
            estado = "mejor hallado"
        elif E <= ref:
            estado = "✓ óptimo"
        else:
            estado = f"a {E-ref} del ref"
        ref_str = str(ref) if ref is not None else "  ?"
        print(f"  {N:>4}  {E:>6}  {F:>7.4f}  {ref_str:>6}  {estado}", flush=True)


if __name__ == "__main__":
    main()
