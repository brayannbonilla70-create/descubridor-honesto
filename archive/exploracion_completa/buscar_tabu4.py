#!/usr/bin/env python3
"""
buscar_tabu4.py — motor v4 optimizado para N≥70.

Problemas identificados en v3 para N=70:
  - Se atascó en E=367 (objetivo=308, brecha=59) después de 20 tandas / ~21h.
  - kick_umbral=4*N=280 es demasiado paciente: 280 pasos sin mejora antes de patear.
  - Perturbaciones demasiado pequeñas (N//5 a N//3 = 14-23 bits de 70).
  - SA de precalentamiento solo 2000 iters, muy poca para N=70.
  - max_iters=400000 por tanda: mucho tiempo en el mismo valle.

Mejoras en v4:
  1. SA de precalentamiento más larga (20000 iters) y temperatura bien calibrada.
  2. Perturbaciones más agresivas: segmentos de N//3 a N//2, y "sacudón" (40% flip).
  3. kick_umbral más corto: 2*N (en vez de 4*N) → escapa antes del valle.
  4. Reinicio total desde el pool cada ~5 tandas para diversificar.
  5. Operador de inversión de segmento (reverse): no solo flip de bits, sino
     invertir el orden de un bloque — explora vecinos estructuralmente distintos.
  6. Múltiples kicks por estancamiento prolongado antes de reinicio total.
  7. Parámetros tenure ajustados a N (más grandes para N grande).

Uso: python buscar_tabu4.py <N> <óptimo> [tandas] [semilla]
     python buscar_tabu4.py 70 308
     python buscar_tabu4.py 70 308 300 42
"""
import sys
import math
import random
import labs
from buscar2 import init_C, delta_flip, aplicar


# ─────────────────────────── utilidades ────────────────────────────

def energia_de(s):
    C = init_C(s)
    return sum(C[k] * C[k] for k in range(1, len(s))), C


# ─────────────────────── precalentamiento SA ───────────────────────

def sa_calentar(s, N, rng, iters=20000, T0=12.0, Tf=0.05):
    """
    Simulated annealing de precalentamiento.
    Más largo que v3 (20k vs 2k) y con temperaturas calibradas para N=70.
    Devuelve (E, s_calentado).
    """
    s = s[:]
    C = init_C(s)
    E = sum(C[k] * C[k] for k in range(1, N))
    ratio = (Tf / T0) ** (1.0 / iters)
    T = T0
    for _ in range(iters):
        j = rng.randrange(N)
        dE, dC = delta_flip(s, C, j)
        if dE <= 0 or rng.random() < math.exp(-dE / T):
            aplicar(s, C, j, dC)
            E += dE
        T *= ratio
    return E, s


def semillas_iniciales(N, rng, n_semillas=30):
    """
    Genera n_semillas arranques precalentados con SA más larga.
    Para N=70 usa 20000 iters; escala con N.
    """
    iters_sa = max(5000, N * 280)   # ~20000 para N=70
    seeds = []
    for _ in range(n_semillas):
        s = [rng.choice([-1, 1]) for _ in range(N)]
        E, s = sa_calentar(s, N, rng, iters=iters_sa)
        seeds.append((E, s))
    seeds.sort()
    return seeds


# ──────────────────────── perturbaciones ──────────────────────────

def perturbar(s, N, rng, estilo):
    """
    Perturbaciones más agresivas que v3 para escapar valles profundos en N≥70.
    """
    base = s[:]

    if estilo == 'bloque':
        # flip de un segmento grande: N//3 a N//2
        largo = rng.randint(N // 3, N // 2)
        inicio = rng.randrange(N - largo + 1)
        for i in range(inicio, inicio + largo):
            base[i] *= -1

    elif estilo == 'bloque_pequeño':
        # flip de un segmento más pequeño: N//6 a N//4
        largo = rng.randint(N // 6, N // 4)
        inicio = rng.randrange(N - largo + 1)
        for i in range(inicio, inicio + largo):
            base[i] *= -1

    elif estilo == 'disperso':
        # flip aleatorio de N//6 bits dispersos
        k = rng.randint(N // 6, N // 4)
        for pos in rng.sample(range(N), k):
            base[pos] *= -1

    elif estilo == 'sacudon':
        # Flip de ~40% de los bits: perturbación grande, reinicio parcial
        k = rng.randint(N * 3 // 8, N * 5 // 8)
        for pos in rng.sample(range(N), k):
            base[pos] *= -1

    elif estilo == 'hibrido':
        # bloque mediano + disperso
        largo = rng.randint(N // 5, N // 3)
        inicio = rng.randrange(N - largo + 1)
        for i in range(inicio, inicio + largo):
            base[i] *= -1
        k = rng.randint(2, max(3, N // 10))
        for pos in rng.sample(range(N), k):
            base[pos] *= -1

    elif estilo == 'doble_bloque':
        # dos bloques en posiciones distintas
        for _ in range(2):
            largo = rng.randint(N // 6, N // 4)
            inicio = rng.randrange(N - largo + 1)
            for i in range(inicio, inicio + largo):
                base[i] *= -1

    elif estilo == 'invertir':
        # Inversa de orden (reverse) de un segmento: distinto a flip de bits
        largo = rng.randint(N // 4, N // 2)
        inicio = rng.randrange(N - largo + 1)
        base[inicio:inicio + largo] = base[inicio:inicio + largo][::-1]

    elif estilo == 'complemento_bloque':
        # Igual que flip, pero el bloque se elige cerca de la mitad
        # (la mitad de la secuencia tiene más impacto en correlaciones largas)
        centro = N // 2
        largo = rng.randint(N // 5, N // 3)
        inicio = max(0, min(N - largo, centro - largo // 2 + rng.randint(-N // 8, N // 8)))
        for i in range(inicio, inicio + largo):
            base[i] *= -1

    return base


# ───────────────────────── búsqueda tabú ──────────────────────────

def tabu_v4(N, OPT, rng, max_iters, tenure_base, kick_umbral, inicio, kick_estilo,
            max_kicks=6):
    """
    Búsqueda tabú v4.
    Novedades sobre v3:
      - kick_umbral más corto → escapa antes.
      - Escalada de patadas: tras max_kicks patadas sin mejorar, devuelve lo mejor
        (el llamador decide si reiniciar totalmente).
      - Tenure adaptativa mejorada: sube más rápido y tiene techo dinámico.
    """
    s = inicio[:]
    E, C = energia_de(s)
    bestE, bests = E, s[:]
    tenure = tenure_base
    tenure_max = max(N // 2, tenure_base * 2)
    tabu_h = [-1] * N
    sin = 0
    kicks = 0

    estilos_escalada = [kick_estilo, 'sacudon', 'doble_bloque', 'hibrido',
                        'sacudon', 'invertir']

    for it in range(max_iters):
        elegido = None
        respaldo = None
        for j in range(N):
            dE, dC = delta_flip(s, C, j)
            if respaldo is None or dE < respaldo[1]:
                respaldo = (j, dE, dC)
            permitido = (tabu_h[j] <= it) or (E + dE < bestE)   # aspiración
            if permitido and (elegido is None or dE < elegido[1]):
                elegido = (j, dE, dC)
        j, dE, dC = elegido if elegido else respaldo
        aplicar(s, C, j, dC)
        E += dE
        tabu_h[j] = it + tenure

        if E < bestE:
            bestE, bests = E, s[:]
            sin = 0
            kicks = 0
            tenure = tenure_base          # resetear tenure al mejorar
            if bestE <= OPT:
                return bestE, bests
        else:
            sin += 1
            if sin >= kick_umbral:
                kicks += 1
                if kicks > max_kicks:
                    # Demasiadas patadas sin éxito → salir y reiniciar afuera
                    break
                # Escalada de perturbaciones: cada kick es más agresivo
                estilo_k = estilos_escalada[min(kicks - 1, len(estilos_escalada) - 1)]
                s = perturbar(bests, N, rng, estilo_k)
                E, C = energia_de(s)
                tabu_h = [-1] * N
                sin = 0
                # Tenure sube con cada kick, hasta el techo
                tenure = min(tenure_max, tenure_base + kicks * (N // 10))

    return bestE, bests


# ───────────────────────────── main ───────────────────────────────

def main():
    N      = int(sys.argv[1])
    OPT    = int(sys.argv[2])
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    semilla = int(sys.argv[4]) if len(sys.argv) > 4 else 42
    rng = random.Random(semilla)

    mejorE, mejors = None, None
    pool = []
    MAX_POOL = 12

    # ── precalentamiento ──
    n_semillas = max(20, N // 3)    # más semillas para N grande
    print(f"  generando {n_semillas} arranques precalentados...", flush=True)
    semillas = semillas_iniciales(N, rng, n_semillas=n_semillas)
    for E, s in semillas:
        pool.append((E, s[:]))
        if mejorE is None or E < mejorE:
            mejorE, mejors = E, s[:]
    pool.sort()
    pool = pool[:MAX_POOL]
    print(f"  arranques precalentados: {len(semillas)} generados, "
          f"mejor E={mejorE}  F={(N*N)/(2.0*mejorE):.4f}", flush=True)

    # ── configuración de parámetros para N grande ──
    # Tenures más grandes que v3 para N≥70
    tenures_base = [
        max(4, N // 8),
        max(4, N // 6),
        max(4, N // 4),
        max(4, N // 3),
    ]
    # Estilos rotativos, incluyendo los nuevos agresivos
    estilos = ['bloque', 'hibrido', 'sacudon', 'doble_bloque',
               'complemento_bloque', 'invertir', 'disperso', 'bloque']
    # kick_umbral más corto que v3: 2*N en vez de 4*N
    kick_umbral = 2 * N

    for t in range(1, tandas + 1):
        tenure_base = tenures_base[t % len(tenures_base)]
        kick_estilo = estilos[t % len(estilos)]

        # ── elegir punto de inicio ──
        if t % 5 == 0 or not pool:
            # Cada 5 tandas: reinicio total con SA
            s0 = [rng.choice([-1, 1]) for _ in range(N)]
            _, inicio = sa_calentar(s0, N, rng, iters=max(5000, N * 280))
        elif t % 3 == 0:
            # Desde el mejor del pool con perturbación agresiva
            _, base = pool[0]
            inicio = perturbar(base, N, rng, 'sacudon')
        else:
            # Desde uno de los top-3 del pool con perturbación variada
            idx = rng.randrange(min(3, len(pool)))
            _, base = pool[idx]
            inicio = perturbar(base, N, rng, kick_estilo)

        E, s = tabu_v4(
            N, OPT, rng,
            max_iters=300000,          # menos iters por tanda, más tandas
            tenure_base=tenure_base,
            kick_umbral=kick_umbral,
            inicio=inicio,
            kick_estilo=kick_estilo,
            max_kicks=6,
        )

        # ── actualizar pool ──
        if len(pool) < MAX_POOL:
            pool.append((E, s[:]))
            pool.sort()
        elif E < pool[-1][0]:
            pool[-1] = (E, s[:])
            pool.sort()

        # ── reportar ──
        if mejorE is None or E < mejorE:
            mejorE, mejors = E, s[:]
            print(f"  tanda {t}: NUEVO mejor E={mejorE}  "
                  f"F={(N*N)/(2.0*mejorE):.4f}  (objetivo {OPT})", flush=True)
        if t % 10 == 0:
            print(f"  ...tanda {t}, mejor global E={mejorE}  "
                  f"F={(N*N)/(2.0*mejorE):.4f}  (óptimo {OPT})", flush=True)
        if mejorE <= OPT:
            break

    # ── verificación final ──
    assert mejorE == labs.energia(mejors), "energía incremental ≠ exacta"
    print(f"\nFIN N={N}: E={mejorE}  F={(N*N)/(2.0*mejorE):.4f}  óptimo={OPT}",
          flush=True)
    if mejorE <= OPT:
        print("¡ÓPTIMO ALCANZADO ✓!", flush=True)
        print("secuencia:", "".join("+" if x > 0 else "-" for x in mejors), flush=True)
    else:
        brecha = mejorE - OPT
        print(f"brecha: {brecha} ({brecha/OPT*100:.1f}% sobre el óptimo)", flush=True)


if __name__ == "__main__":
    main()
