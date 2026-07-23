#!/usr/bin/env python3
"""
buscar_tabu5.py — motor v5 con multiprocessing real.

Usa los 2 núcleos al 100% cada uno:
  - Proceso 0 anclado al núcleo 0 (semilla 42)
  - Proceso 1 anclado al núcleo 1 (semilla 777)
  - Comparten el mejor resultado via memoria compartida (Value + Array)
  - Si uno encuentra un nuevo récord, el otro lo sabe en la siguiente tanda
  - Dashboard en terminal que se refresca solo

Uso: python3 buscar_tabu5.py [N] [OPT]
     python3 buscar_tabu5.py 70 308
"""
import sys
import os
import math
import random
import time
import multiprocessing as mp
from multiprocessing import Value, Array, Lock
import ctypes

import labs
from buscar2 import init_C, delta_flip, aplicar


# ───────────────────────────── utilidades ─────────────────────────────────────

def energia_de(s):
    C = init_C(s)
    return sum(C[k] * C[k] for k in range(1, len(s))), C


def sa_calentar(s, N, rng, iters=None):
    if iters is None:
        iters = max(5000, N * 280)
    s = s[:]
    C = init_C(s)
    E = sum(C[k] * C[k] for k in range(1, N))
    T0, Tf = 12.0, 0.05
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


def perturbar(s, N, rng, estilo):
    base = s[:]
    if estilo == 'bloque':
        largo = rng.randint(N // 3, N // 2)
        inicio = rng.randrange(N - largo + 1)
        for i in range(inicio, inicio + largo):
            base[i] *= -1
    elif estilo == 'bloque_pequeño':
        largo = rng.randint(N // 6, N // 4)
        inicio = rng.randrange(N - largo + 1)
        for i in range(inicio, inicio + largo):
            base[i] *= -1
    elif estilo == 'disperso':
        k = rng.randint(N // 6, N // 4)
        for pos in rng.sample(range(N), k):
            base[pos] *= -1
    elif estilo == 'sacudon':
        k = rng.randint(N * 3 // 8, N * 5 // 8)
        for pos in rng.sample(range(N), k):
            base[pos] *= -1
    elif estilo == 'hibrido':
        largo = rng.randint(N // 5, N // 3)
        inicio = rng.randrange(N - largo + 1)
        for i in range(inicio, inicio + largo):
            base[i] *= -1
        k = rng.randint(2, max(3, N // 10))
        for pos in rng.sample(range(N), k):
            base[pos] *= -1
    elif estilo == 'doble_bloque':
        for _ in range(2):
            largo = rng.randint(N // 6, N // 4)
            inicio = rng.randrange(N - largo + 1)
            for i in range(inicio, inicio + largo):
                base[i] *= -1
    elif estilo == 'invertir':
        largo = rng.randint(N // 4, N // 2)
        inicio = rng.randrange(N - largo + 1)
        base[inicio:inicio + largo] = base[inicio:inicio + largo][::-1]
    elif estilo == 'complemento_bloque':
        centro = N // 2
        largo = rng.randint(N // 5, N // 3)
        inicio = max(0, min(N - largo,
                    centro - largo // 2 + rng.randint(-N // 8, N // 8)))
        for i in range(inicio, inicio + largo):
            base[i] *= -1
    return base


# ───────────────────────────── búsqueda tabú ──────────────────────────────────

def tabu_v5(N, OPT, rng, max_iters, tenure_base, kick_umbral, inicio,
            kick_estilo, max_kicks=6):
    s = inicio[:]
    E, C = energia_de(s)
    bestE, bests = E, s[:]
    tenure = tenure_base
    tenure_max = max(N // 2, tenure_base * 2)
    tabu_h = [-1] * N
    sin = 0
    kicks = 0
    estilos_escalada = [kick_estilo, 'sacudon', 'doble_bloque',
                        'hibrido', 'sacudon', 'invertir']

    for it in range(max_iters):
        elegido = respaldo = None
        for j in range(N):
            dE, dC = delta_flip(s, C, j)
            if respaldo is None or dE < respaldo[1]:
                respaldo = (j, dE, dC)
            if ((tabu_h[j] <= it) or (E + dE < bestE)) and \
               (elegido is None or dE < elegido[1]):
                elegido = (j, dE, dC)
        j, dE, dC = elegido if elegido else respaldo
        aplicar(s, C, j, dC)
        E += dE
        tabu_h[j] = it + tenure

        if E < bestE:
            bestE, bests = E, s[:]
            sin = 0
            kicks = 0
            tenure = tenure_base
            if bestE <= OPT:
                return bestE, bests
        else:
            sin += 1
            if sin >= kick_umbral:
                kicks += 1
                if kicks > max_kicks:
                    break
                estilo_k = estilos_escalada[min(kicks - 1, len(estilos_escalada) - 1)]
                s = perturbar(bests, N, rng, estilo_k)
                E, C = energia_de(s)
                tabu_h = [-1] * N
                sin = 0
                tenure = min(tenure_max, tenure_base + kicks * (N // 10))

    return bestE, bests


# ─────────────────────────── worker (1 por núcleo) ────────────────────────────

def worker(worker_id, N, OPT, semilla, tandas,
           shared_E, shared_seq, lock,
           log_path, stop_flag):
    """
    Corre en su propio proceso. Ancla al núcleo worker_id con taskset si existe.
    Escribe progreso en log_path. Lee shared_E para saber si el otro worker
    encontró algo mejor.
    """
    # Anclar al núcleo
    try:
        os.sched_setaffinity(0, {worker_id})
    except Exception:
        pass  # en macOS o sin permisos, ignorar

    rng = random.Random(semilla)

    tenures_base = [max(4, N // 8), max(4, N // 6),
                    max(4, N // 4), max(4, N // 3)]
    estilos = ['bloque', 'hibrido', 'sacudon', 'doble_bloque',
               'complemento_bloque', 'invertir', 'disperso', 'bloque']
    kick_umbral = 2 * N

    mejorE = None
    mejors = None
    pool = []
    MAX_POOL = 12

    # Precalentamiento
    n_semillas = max(20, N // 3)
    seeds = []
    for _ in range(n_semillas):
        s0 = [rng.choice([-1, 1]) for _ in range(N)]
        E0, s0 = sa_calentar(s0, N, rng)
        seeds.append((E0, s0))
    seeds.sort()
    for E0, s0 in seeds:
        pool.append((E0, s0[:]))
        if mejorE is None or E0 < mejorE:
            mejorE, mejors = E0, s0[:]
    pool = pool[:MAX_POOL]

    with open(log_path, 'w') as f:
        f.write(f"  Worker {worker_id} (semilla={semilla}): "
                f"precalentamiento done, mejor E={mejorE}\n")
        f.flush()

        # Actualizar shared si somos mejores
        with lock:
            if mejorE < shared_E.value:
                shared_E.value = mejorE
                for i, v in enumerate(mejors):
                    shared_seq[i] = v

        for t in range(1, tandas + 1):
            if stop_flag.value:
                break

            tenure_base = tenures_base[t % len(tenures_base)]
            kick_estilo = estilos[t % len(estilos)]

            # Leer si el otro worker encontró algo mejor → usar como base
            with lock:
                global_E = shared_E.value
                if global_E < mejorE:
                    mejorE = global_E
                    mejors = list(shared_seq[:])

            # Elegir inicio
            if t % 5 == 0:
                s0 = [rng.choice([-1, 1]) for _ in range(N)]
                _, inicio = sa_calentar(s0, N, rng)
            elif t % 3 == 0:
                _, base = pool[0]
                inicio = perturbar(base, N, rng, 'sacudon')
            else:
                idx = rng.randrange(min(3, len(pool)))
                _, base = pool[idx]
                inicio = perturbar(base, N, rng, kick_estilo)

            E, s = tabu_v5(
                N, OPT, rng,
                max_iters=300000,
                tenure_base=tenure_base,
                kick_umbral=kick_umbral,
                inicio=inicio,
                kick_estilo=kick_estilo,
                max_kicks=6,
            )

            # Actualizar pool
            if len(pool) < MAX_POOL:
                pool.append((E, s[:]))
                pool.sort()
            elif E < pool[-1][0]:
                pool[-1] = (E, s[:])
                pool.sort()

            nuevo_global = False
            if E < mejorE:
                mejorE, mejors = E, s[:]
                nuevo_global = True
                with lock:
                    if mejorE < shared_E.value:
                        shared_E.value = mejorE
                        for i, v in enumerate(mejors):
                            shared_seq[i] = v

            if nuevo_global:
                linea = (f"  tanda {t}: NUEVO mejor E={mejorE}  "
                         f"F={(N*N)/(2.0*mejorE):.4f}  (objetivo {OPT})\n")
                f.write(linea)
                f.flush()
            if t % 10 == 0:
                linea = (f"  ...tanda {t}, mejor E={mejorE}  "
                         f"F={(N*N)/(2.0*mejorE):.4f}  (óptimo {OPT})\n")
                f.write(linea)
                f.flush()

            if mejorE <= OPT:
                f.write(f"  ¡ÓPTIMO ALCANZADO en tanda {t}!\n")
                f.flush()
                stop_flag.value = 1
                break

        f.write(f"\nFIN worker {worker_id}: E={mejorE}  "
                f"F={(N*N)/(2.0*mejorE):.4f}\n")
        f.flush()


# ──────────────────────────────── dashboard ───────────────────────────────────

def barra(E, INICIO, OPT, ancho=35):
    RANGO = INICIO - OPT
    avance = max(0, RANGO - (E - OPT))
    pct = avance * 100 // RANGO
    b = min(ancho, pct * ancho // 100)
    return '█' * b + '░' * (ancho - b), pct


def dashboard(N, OPT, INICIO, log_paths, semillas, shared_E, procs, t_inicio):
    """Refresca el dashboard cada 5 segundos en el terminal principal."""
    nombres = [f" S{s:<5}" for s in semillas]
    while True:
        time.sleep(5)
        activos = sum(1 for p in procs if p.is_alive())
        elapsed = int(time.time() - t_inicio)
        h, m = elapsed // 3600, (elapsed % 3600) // 60

        lines = []
        lines.append("\033[2J\033[H")  # limpiar pantalla
        lines.append("╔══════════════════════════════════════════════════════╗")
        lines.append("║    ESCALERA LABS v5 — N={:<3d}  (objetivo E={:<4d})      ║".format(N, OPT))
        lines.append("╚══════════════════════════════════════════════════════╝")
        lines.append("")

        for i, (log, nombre) in enumerate(zip(log_paths, nombres)):
            try:
                with open(log) as f:
                    contenido = f.read()
                import re
                es = re.findall(r'mejor E=(\d+)', contenido)
                ts = re.findall(r'tanda (\d+)', contenido)
                E_w = int(es[-1]) if es else INICIO
                t_w = ts[-1] if ts else '0'
                opt_flag = '¡ÓPTIMO!' if 'ÓPTIMO ALCANZADO' in contenido else ''
            except Exception:
                E_w, t_w, opt_flag = INICIO, '0', ''

            bar, pct = barra(E_w, INICIO, OPT)
            estado = f"✓ {opt_flag}" if opt_flag else f"{pct}%  E={E_w}  t={t_w}"
            lines.append(f"  {nombre} │{bar}│ {estado}")

        lines.append("")
        lines.append(f"  Global mejor E={shared_E.value}  "
                     f"F={(N*N)/(2.0*shared_E.value):.4f}")
        lines.append(f"  Inicio E={INICIO} → Objetivo E={OPT}")
        lines.append(f"  Activos: {activos}/2  │  {h:02d}:{m:02d} transcurrido  │  "
                     f"{time.strftime('%H:%M:%S')}")

        print('\n'.join(lines), flush=True)

        if activos == 0:
            print("\n  Todos los workers terminaron.", flush=True)
            break


# ──────────────────────────────────── main ────────────────────────────────────

def main():
    N      = int(sys.argv[1]) if len(sys.argv) > 1 else 70
    OPT    = int(sys.argv[2]) if len(sys.argv) > 2 else 308
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 300

    DIR = os.path.dirname(os.path.abspath(__file__))

    # Matar workers viejos
    os.system("pkill -f 'buscar_tabu[34].py' 2>/dev/null")
    time.sleep(1)

    INICIO = 543   # E inicial típica para N=70 (para la barra de progreso)
    semillas = [42, 777]
    log_paths = [
        os.path.join(DIR, 'escalera.out'),
        os.path.join(DIR, 'escalera_s777.out'),
    ]

    # Memoria compartida: mejor E global + mejor secuencia
    shared_E   = Value(ctypes.c_int, 99999)
    shared_seq = Array(ctypes.c_int, N)
    lock       = Lock()
    stop_flag  = Value(ctypes.c_int, 0)

    print(f"Lanzando 2 workers en 2 núcleos  N={N}  OPT={OPT}", flush=True)
    print(f"Logs: {log_paths[0]}", flush=True)
    print(f"       {log_paths[1]}", flush=True)
    print("Dashboard en 5 segundos...\n", flush=True)

    procs = []
    for i, (sem, log) in enumerate(zip(semillas, log_paths)):
        p = mp.Process(
            target=worker,
            args=(i, N, OPT, sem, tandas,
                  shared_E, shared_seq, lock,
                  log, stop_flag),
            daemon=True,
        )
        p.start()
        procs.append(p)
        print(f"  Worker {i} (S{sem}) PID={p.pid} → núcleo {i}", flush=True)

    t_inicio = time.time()

    try:
        dashboard(N, OPT, INICIO, log_paths, semillas, shared_E, procs, t_inicio)
    except KeyboardInterrupt:
        print("\n\nInterrumpido por el usuario.", flush=True)
    finally:
        stop_flag.value = 1
        for p in procs:
            p.join(timeout=3)

    # Resultado final
    mejor_E_final = shared_E.value
    mejor_s_final = list(shared_seq[:])
    print(f"\nRESULTADO FINAL: E={mejor_E_final}  "
          f"F={(N*N)/(2.0*mejor_E_final):.4f}  (óptimo={OPT})", flush=True)
    if mejor_E_final <= OPT:
        print("¡ÓPTIMO ALCANZADO ✓!", flush=True)
        print("secuencia:", "".join("+" if x > 0 else "-" for x in mejor_s_final),
              flush=True)
    else:
        print(f"brecha: {mejor_E_final - OPT} del óptimo", flush=True)


if __name__ == "__main__":
    mp.set_start_method('fork')
    main()
