#!/usr/bin/env python3
"""
experimento1_simetrico.py — Búsqueda restringida al subespacio antisimétrico.

HIPÓTESIS: Las secuencias óptimas LABS satisfacen s[i] = -s[N-1-i] para todo i.
Si es cierto, el espacio real de búsqueda es 2^(N/2) en vez de 2^N.
Para N=70 eso es 2^35 ≈ 34 mil millones vs 2^70 ≈ 1.18 sextillones.

La secuencia E=311 que tienes CUMPLE esta propiedad (sim_complemento=0.0).

Cómo funciona:
  - Solo los primeros N//2 bits son libres
  - Los últimos N//2 bits se derivan: s[N-1-i] = -s[i]
  - El tabú solo flipea bits en [0, N//2) y propaga el cambio

Uso:
  python3 experimento1_simetrico.py [N] [OPT]
  python3 experimento1_simetrico.py 70 308
"""

import sys
import os
import json
import math
import random
import time
import ctypes
import subprocess
import multiprocessing as mp
from multiprocessing import Value, Array, Lock

DIR = os.path.dirname(os.path.abspath(__file__))


# ── compilar motor C (reutiliza el existente) ─────────────────────────────────

def compilar_motor():
    src = os.path.join(DIR, 'labs_motor.c')
    lib = os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src) > os.path.getmtime(lib):
        print("Compilando motor C...", flush=True)
        r = subprocess.run(
            ['gcc', '-O3', '-march=native', '-ffast-math',
             '-shared', '-fPIC', '-o', lib, src],
            capture_output=True, text=True)
        if r.returncode != 0:
            print("ERROR:", r.stderr); sys.exit(1)
    lib_obj = ctypes.CDLL(lib)
    lib_obj.labs_energia.restype  = ctypes.c_longlong
    lib_obj.labs_energia.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_int]
    lib_obj.labs_init_C.restype   = None
    lib_obj.labs_init_C.argtypes  = [ctypes.POINTER(ctypes.c_int), ctypes.c_int,
                                      ctypes.POINTER(ctypes.c_int)]
    return lib_obj


# ── utilidades simétricas ─────────────────────────────────────────────────────

def expandir(mitad, N):
    """Convierte los N//2 bits libres en la secuencia completa antisimétrica."""
    s = list(mitad[:])
    for i in range(N // 2):
        s.append(-mitad[i])
    # Si N es impar, el bit central puede ser +1 o -1 (lo fijamos en +1)
    if N % 2 == 1:
        s.insert(N // 2, 1)
    return s


def energia_simetrica(mitad, N):
    """Energía de la secuencia expandida."""
    s = expandir(mitad, N)
    arr = (ctypes.c_int * N)(*s)
    E = 0
    for k in range(1, N):
        c = sum(s[i] * s[i+k] for i in range(N-k))
        E += c * c
    return E, s


def calcular_C(s, N):
    C = [0] * N
    for k in range(1, N):
        c = sum(s[i] * s[i+k] for i in range(N-k))
        C[k] = c
    return C


def energia_de_C(C, N):
    return sum(C[k]*C[k] for k in range(1, N))


def flipear_simetrico(s, C, N, j):
    """
    Flipea s[j] y su espejo s[N-1-j] simultáneamente.
    Actualiza C y retorna delta_E.
    Retorna (delta_E, nuevo_s, nuevo_C).
    """
    espejo = N - 1 - j
    ns = s[:]
    ns[j] *= -1
    if espejo != j:
        ns[espejo] *= -1

    nC = calcular_C(ns, N)
    E_vieja = energia_de_C(C, N)
    E_nueva  = energia_de_C(nC, N)
    return E_nueva - E_vieja, ns, nC


# ── tabú restringido al subespacio simétrico ──────────────────────────────────

def tabu_simetrico(N, OPT, rng, max_iters, tenure_base, kick_umbral, inicio_mitad):
    """
    Búsqueda tabú donde solo se flipean pares (j, N-1-j).
    El espacio efectivo tiene N//2 variables binarias.
    """
    M = N // 2  # variables libres
    s = expandir(inicio_mitad, N)
    C = calcular_C(s, N)
    E = energia_de_C(C, N)

    bestE = E
    bests = s[:]
    best_mitad = inicio_mitad[:]

    tabu_h = [-1] * M
    sin = 0
    kicks = 0
    estilos_kick = ['bloque', 'disperso', 'sacudon', 'bloque', 'disperso']

    for it in range(max_iters):
        mejor_j   = -1
        mejor_dE  = float('inf')
        resp_j    = 0
        resp_dE   = float('inf')

        for j in range(M):
            dE, ns, nC = flipear_simetrico(s, C, N, j)
            if dE < resp_dE:
                resp_dE = dE; resp_j = j
            permitido = (tabu_h[j] <= it) or (E + dE < bestE)
            if permitido and dE < mejor_dE:
                mejor_dE = dE; mejor_j = j

        j  = mejor_j if mejor_j >= 0 else resp_j
        dE, s, C = flipear_simetrico(s, C, N, j)
        E += dE
        tabu_h[j] = it + tenure_base

        if E < bestE:
            bestE = E
            bests = s[:]
            best_mitad = [s[i] for i in range(M)]
            sin = 0; kicks = 0
            if bestE <= OPT:
                return bestE, bests

        else:
            sin += 1
            if sin >= kick_umbral:
                kicks += 1
                if kicks > 8:
                    break
                # Perturbar solo la mitad libre
                mitad = best_mitad[:]
                estilo = estilos_kick[kicks % len(estilos_kick)]
                if estilo == 'bloque':
                    largo = rng.randint(M // 4, M // 2)
                    ini   = rng.randrange(M - largo + 1)
                    for i in range(ini, ini + largo): mitad[i] *= -1
                elif estilo == 'disperso':
                    k = rng.randint(M // 5, M // 3)
                    for p in rng.sample(range(M), k): mitad[p] *= -1
                else:  # sacudon
                    k = rng.randint(M * 2 // 5, M * 3 // 5)
                    for p in rng.sample(range(M), k): mitad[p] *= -1

                s = expandir(mitad, N)
                C = calcular_C(s, N)
                E = energia_de_C(C, N)
                tabu_h = [-1] * M
                sin = 0

    return bestE, bests


# ── guardar resultado ─────────────────────────────────────────────────────────

def guardar(N, E, s):
    data = {
        "N": N, "E": E,
        "F": round(N*N/(2.0*E), 6),
        "seq": "".join("+" if x > 0 else "-" for x in s),
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "metodo": "simetrico_antisimetrico",
    }
    path = os.path.join(DIR, f"mejor_N{N}.json")
    tmp  = path + ".tmp"
    with open(tmp, "w") as f: json.dump(data, f, indent=2)
    os.replace(tmp, path)
    return data


# ── worker ────────────────────────────────────────────────────────────────────

def worker(wid, N, OPT, semilla, tandas, shared_E, shared_seq, lock, stop_flag, log_path):
    try:
        os.sched_setaffinity(0, {wid})
    except Exception:
        pass

    rng = random.Random(semilla)
    M   = N // 2
    kick_umbral = N
    mejorE = 99999
    mejors = None

    # Cargar mejor guardado
    path = os.path.join(DIR, f"mejor_N{N}.json")
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
        if data["E"] < mejorE:
            mejorE = data["E"]
            mejors = [1 if c == "+" else -1 for c in data["seq"]]

    with open(log_path, 'w') as f:
        f.write(f"[sim] Worker {wid} S={semilla}  N={N}  M={M} vars libres\n")
        f.flush()

        for t in range(1, tandas + 1):
            if stop_flag.value:
                break

            # Leer global
            with lock:
                gE = shared_E.value
                if gE < mejorE:
                    mejorE = gE
                    mejors = list(shared_seq[:])

            # Generar inicio
            if t % 6 == 0 and mejors is not None:
                # Usar la mejor conocida como base, perturbar la mitad
                mitad = [mejors[i] for i in range(M)]
                k = rng.randint(M // 4, M // 2)
                for p in rng.sample(range(M), k): mitad[p] *= -1
            else:
                mitad = [rng.choice([-1, 1]) for _ in range(M)]

            tenure = [max(3, M // 6), max(3, M // 4), max(3, M // 3)][t % 3]

            E, s = tabu_simetrico(N, OPT, rng,
                                  max_iters=200_000,
                                  tenure_base=tenure,
                                  kick_umbral=kick_umbral,
                                  inicio_mitad=mitad)

            nuevo = False
            if E < mejorE:
                mejorE = E
                mejors = s[:]
                nuevo  = True
                data   = guardar(N, E, s)
                with lock:
                    if mejorE < shared_E.value:
                        shared_E.value = mejorE
                        for i, v in enumerate(mejors):
                            shared_seq[i] = v
                f.write(f"  [t={t}] NUEVO E={mejorE}  F={N*N/(2.0*mejorE):.4f}  "
                        f"{'¡ÓPTIMO!' if mejorE<=OPT else ''}\n")
                f.flush()
                if mejorE <= OPT:
                    stop_flag.value = 1
                    break

            if t % 20 == 0:
                f.write(f"  [t={t}] mejor E={mejorE}  F={N*N/(2.0*mejorE):.4f}\n")
                f.flush()

        f.write(f"\nFIN w{wid}: E={mejorE}  F={N*N/(2.0*mejorE):.4f}\n")


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    N      = int(sys.argv[1]) if len(sys.argv) > 1 else 70
    OPT    = int(sys.argv[2]) if len(sys.argv) > 2 else 308
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 500

    M = N // 2
    print(f"\n╔══════════════════════════════════════════════════════╗")
    print(f"║  EXPERIMENTO 1 — Búsqueda Antisimétrica             ║")
    print(f"║  N={N}  M={M} vars libres  OPT={OPT}               ║")
    print(f"║  Espacio: 2^{M} vs 2^{N} (reducción x2^{N-M})         ║")
    print(f"╚══════════════════════════════════════════════════════╝\n")

    shared_E   = Value(ctypes.c_int, 99999)
    shared_seq = Array(ctypes.c_int, N)
    lock       = Lock()
    stop_flag  = Value(ctypes.c_int, 0)

    semillas   = [42, 777]
    logs       = [os.path.join(DIR, f'sim_{s}.out') for s in semillas]

    procs = []
    for i, (sem, log) in enumerate(zip(semillas, logs)):
        p = mp.Process(target=worker,
                       args=(i, N, OPT, sem, tandas,
                             shared_E, shared_seq, lock, stop_flag, log),
                       daemon=True)
        p.start()
        procs.append(p)
        print(f"  Worker {i} (S{sem}) PID={p.pid}")

    t0 = time.time()
    print("\n  Corriendo... (Ctrl+C para detener)\n")

    try:
        while True:
            time.sleep(10)
            activos = sum(1 for p in procs if p.is_alive())
            elapsed = int(time.time() - t0)
            h, m = elapsed // 3600, (elapsed % 3600) // 60
            gE = shared_E.value
            gF = N*N/(2.0*gE) if gE < 99999 else 0

            print(f"  [{h:02d}:{m:02d}]  Global E={gE}  F={gF:.4f}  "
                  f"Activos:{activos}/2", flush=True)

            # Leer logs para ver tandas
            for log, sem in zip(logs, semillas):
                try:
                    lines = open(log).readlines()
                    ultima = [l.strip() for l in lines if 'mejor' in l or 'NUEVO' in l]
                    if ultima:
                        print(f"    S{sem}: {ultima[-1]}")
                except Exception:
                    pass

            if activos == 0 or stop_flag.value:
                break

    except KeyboardInterrupt:
        print("\nDetenido.")
    finally:
        stop_flag.value = 1
        for p in procs: p.join(timeout=3)

    gE = shared_E.value
    print(f"\n{'='*50}")
    print(f"  RESULTADO: E={gE}  F={N*N/(2.0*gE):.4f}")
    if gE <= OPT:
        seq = list(shared_seq[:])
        print(f"  ¡ÓPTIMO! seq: {''.join('+' if x>0 else '-' for x in seq)}")
    else:
        print(f"  Brecha: {gE - OPT} del óptimo")


if __name__ == "__main__":
    mp.set_start_method('fork')
    main()
