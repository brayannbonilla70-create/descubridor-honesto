#!/usr/bin/env python3
"""
buscar_turbo.py — Motor LABS en C + Python multiprocessing.

Flujo:
  1. Compila labs_motor.c automáticamente si no existe labs_motor.so
  2. Lanza 2 procesos (uno por núcleo) que llaman al loop tabú en C
  3. Dashboard en terminal que se refresca cada 5 segundos
  4. Los 2 workers comparten el mejor resultado en tiempo real

Velocidad esperada vs Python puro:
  Python:     ~500k  flips/seg
  C (-O3):    ~25-50M flips/seg   (40-100x más rápido)

Uso:
  python3 buscar_turbo.py [N] [OPT] [tandas]
  python3 buscar_turbo.py 70 308
  python3 buscar_turbo.py 70 308 500
"""
import sys
import os
import ctypes
import subprocess
import random
import math
import time
import json
import multiprocessing as mp
from multiprocessing import Value, Array, Lock
import re


# ─────────────────────── persistencia en disco ────────────────────────────────

def guardar_mejor(N, E, s, dir_base):
    """Guarda la mejor secuencia en JSON. Nunca se pierde aunque cierres."""
    data = {
        "N": N, "E": E,
        "F": round(N * N / (2.0 * E), 6),
        "seq": "".join("+" if x > 0 else "-" for x in s),
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    path = os.path.join(dir_base, f"mejor_N{N}.json")
    tmp  = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, path)   # atómico — no corrompe si se cierra a mitad


def cargar_mejor(N, dir_base):
    """Carga la mejor secuencia guardada. Devuelve (E, s) o (None, None)."""
    path = os.path.join(dir_base, f"mejor_N{N}.json")
    if not os.path.exists(path):
        return None, None
    try:
        with open(path) as f:
            data = json.load(f)
        s = [1 if c == "+" else -1 for c in data["seq"]]
        return data["E"], s
    except Exception:
        return None, None

# ─────────────────────── compilar motor C ─────────────────────────────────────

def compilar_motor(dir_base):
    src = os.path.join(dir_base, 'labs_motor.c')
    lib = os.path.join(dir_base, 'labs_motor.so')

    if not os.path.exists(src):
        print(f"ERROR: no encuentro {src}", flush=True)
        sys.exit(1)

    necesita_compilar = (
        not os.path.exists(lib) or
        os.path.getmtime(src) > os.path.getmtime(lib)
    )

    if necesita_compilar:
        print("  Compilando motor C...", flush=True)
        cmd = [
            'gcc', '-O3', '-march=native', '-ffast-math',
            '-shared', '-fPIC',
            '-o', lib, src
        ]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print("ERROR compilando:", r.stderr)
            sys.exit(1)
        print(f"  Compilado OK → {lib}", flush=True)
    else:
        print(f"  Motor C ya compilado ({lib})", flush=True)

    return lib


def cargar_motor(lib_path):
    lib = ctypes.CDLL(lib_path)

    lib.labs_energia.restype  = ctypes.c_longlong
    lib.labs_energia.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int
    ]

    lib.labs_init_C.restype  = None
    lib.labs_init_C.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int,
        ctypes.POINTER(ctypes.c_int)
    ]

    lib.labs_rng_seed.restype  = None
    lib.labs_rng_seed.argtypes = [ctypes.c_uint64]

    lib.labs_tabu_run.restype  = ctypes.c_longlong
    lib.labs_tabu_run.argtypes = [
        ctypes.POINTER(ctypes.c_int),   # s_in
        ctypes.c_int,                   # N
        ctypes.c_longlong,              # OPT
        ctypes.c_int,                   # max_iters
        ctypes.c_int,                   # tenure
        ctypes.c_int,                   # kick_umbral
        ctypes.c_int,                   # max_kicks
        ctypes.POINTER(ctypes.c_int),   # s_best (output)
    ]

    return lib


# ─────────────────────── utilidades Python ────────────────────────────────────

def to_c_array(lst):
    arr = (ctypes.c_int * len(lst))(*lst)
    return arr


def sa_calentar_python(s, N, rng, iters=None):
    """SA de precalentamiento en Python (se llama pocas veces, ok)."""
    if iters is None:
        iters = max(5000, N * 280)
    s = s[:]

    # Calcular C y E desde cero
    C = [0] * N
    for k in range(1, N):
        c = 0
        for i in range(N - k):
            c += s[i] * s[i + k]
        C[k] = c
    E = sum(C[k] * C[k] for k in range(1, N))

    T0, Tf = 12.0, 0.05
    ratio = (Tf / T0) ** (1.0 / iters)
    T = T0

    for _ in range(iters):
        j = rng.randrange(N)
        sj = s[j]
        dE = 0
        for k in range(1, N):
            old_c = C[k]
            new_c = old_c
            if j + k < N:
                new_c -= 2 * sj * s[j + k]
            if j >= k:
                new_c -= 2 * sj * s[j - k]
            dE += new_c * new_c - old_c * old_c
        if dE <= 0 or rng.random() < math.exp(-dE / T):
            # aplicar
            for k in range(1, N):
                if j + k < N:
                    C[k] -= 2 * sj * s[j + k]
                if j >= k:
                    C[k] -= 2 * sj * s[j - k]
            s[j] = -sj
            E += dE
        T *= ratio

    return E, s


# ─────────────────────── worker (1 por núcleo) ────────────────────────────────

def worker(worker_id, N, OPT, semilla, tandas,
           shared_E, shared_seq, lock, stop_flag,
           log_path, lib_path, dir_base):

    # Anclar al núcleo
    try:
        os.sched_setaffinity(0, {worker_id})
    except Exception:
        pass

    # Cargar motor C en este proceso
    lib = cargar_motor(lib_path)
    # semilla inicial — se re-siembra por tanda abajo
    lib.labs_rng_seed(ctypes.c_uint64(semilla * 6364136223846793005 + 1442695040888963407))

    rng = random.Random(semilla)

    tenures_base = [max(4, N // 8), max(4, N // 6),
                    max(4, N // 4), max(4, N // 3)]
    kick_umbral = 2 * N
    pool = []
    MAX_POOL = 12
    mejorE = None
    mejors = None

    # ── Cargar mejor guardado en disco (no perder trabajo previo) ─────────────
    E_disco, s_disco = cargar_mejor(N, dir_base)

    # ── Precalentamiento ──────────────────────────────────────────────────────
    n_sem = max(15, N // 4)
    seeds = []
    for _ in range(n_sem):
        s0 = [rng.choice([-1, 1]) for _ in range(N)]
        E0, s0 = sa_calentar_python(s0, N, rng, iters=max(3000, N * 100))
        seeds.append((E0, s0))
    seeds.sort()
    for E0, s0 in seeds:
        pool.append((E0, s0[:]))
        if mejorE is None or E0 < mejorE:
            mejorE, mejors = E0, s0[:]
    pool = pool[:MAX_POOL]

    # Inyectar el mejor del disco al pool si es mejor que el precalentamiento
    if E_disco is not None and E_disco < mejorE:
        mejorE, mejors = E_disco, s_disco[:]
        pool.insert(0, (mejorE, mejors[:]))
        pool = pool[:MAX_POOL]
    elif E_disco is not None:
        # aunque no sea mejor global, meterlo al pool para diversidad
        pool.append((E_disco, s_disco[:]))
        pool.sort()
        pool = pool[:MAX_POOL]

    with open(log_path, 'w') as f:
        disco_str = f" (disco: E={E_disco})" if E_disco else ""
        f.write(f"  Worker {worker_id} (S{semilla}): "
                f"precalentamiento OK, mejor E={mejorE}{disco_str}\n")
        f.flush()

        with lock:
            if mejorE < shared_E.value:
                shared_E.value = mejorE
                for i, v in enumerate(mejors):
                    shared_seq[i] = v

        # ── Bucle de tandas ───────────────────────────────────────────────────
        for t in range(1, tandas + 1):
            if stop_flag.value:
                break

            tenure_base = tenures_base[t % len(tenures_base)]

            # Leer si el otro worker mejoró
            with lock:
                g_E = shared_E.value
                if g_E < mejorE:
                    mejorE = g_E
                    mejors = list(shared_seq[:])
                    pool.insert(0, (mejorE, mejors[:]))
                    pool = pool[:MAX_POOL]

            # Re-sembrar RNG de C con semilla única por tanda → escapa del patrón
            nueva_semilla = (semilla * 1000003 + t * 6364136223846793005) & 0xFFFFFFFFFFFFFFFF
            lib.labs_rng_seed(ctypes.c_uint64(nueva_semilla))

            # Elegir inicio con perturbación variada según tanda
            estilo = t % 8
            if estilo == 0 or t % 5 == 0:
                # SA fresco — exploración nueva cada ~5 tandas
                s0 = [rng.choice([-1, 1]) for _ in range(N)]
                _, inicio = sa_calentar_python(s0, N, rng,
                                               iters=max(3000, N * 100))
            else:
                idx = rng.randrange(min(3, len(pool)))
                _, base = pool[idx]
                inicio = base[:]
                if estilo == 1:
                    # sacudón fuerte: 40-60% bits
                    for p in rng.sample(range(N), rng.randint(N * 2 // 5, N * 3 // 5)):
                        inicio[p] *= -1
                elif estilo == 2:
                    # doble bloque
                    for _ in range(2):
                        l = rng.randint(N // 5, N // 3)
                        i = rng.randrange(N - l + 1)
                        for x in range(i, i + l): inicio[x] *= -1
                elif estilo == 3:
                    # invertir segmento largo
                    l = rng.randint(N // 3, N // 2)
                    i = rng.randrange(N - l + 1)
                    inicio[i:i + l] = inicio[i:i + l][::-1]
                elif estilo == 4:
                    # complemento del centro
                    inicio[N // 4:3 * N // 4] = [-x for x in inicio[N // 4:3 * N // 4]]
                elif estilo == 5:
                    # bloque + disperso
                    l = rng.randint(N // 4, N // 3)
                    i = rng.randrange(N - l + 1)
                    for x in range(i, i + l): inicio[x] *= -1
                    for p in rng.sample(range(N), max(2, N // 8)): inicio[p] *= -1
                elif estilo == 6:
                    # bloque clásico (el original — lo mantenemos como uno de los estilos)
                    largo = rng.randint(N // 4, N // 2)
                    ini_b = rng.randrange(N - largo + 1)
                    for i in range(ini_b, ini_b + largo): inicio[i] *= -1
                else:
                    # desde el mejor global con sacudón medio
                    inicio = mejors[:]
                    for p in rng.sample(range(N), rng.randint(N // 4, N // 3)):
                        inicio[p] *= -1

            # ── Llamada al motor C ────────────────────────────────────────────
            s_in   = to_c_array(inicio)
            s_best = (ctypes.c_int * N)()

            E_result = lib.labs_tabu_run(
                s_in,
                ctypes.c_int(N),
                ctypes.c_longlong(OPT),
                ctypes.c_int(50_000_000),    # 50M iters — C hace ~25M/seg → ~2 min/tanda
                ctypes.c_int(tenure_base),   # tenure
                ctypes.c_int(kick_umbral),   # kick_umbral
                ctypes.c_int(200),           # max_kicks — muchas más patadas antes de rendirse
                s_best,
            )

            s_result = list(s_best)

            # Actualizar pool
            if len(pool) < MAX_POOL:
                pool.append((E_result, s_result[:]))
                pool.sort()
            elif E_result < pool[-1][0]:
                pool[-1] = (E_result, s_result[:])
                pool.sort()

            nuevo = False
            if E_result < mejorE:
                mejorE, mejors = E_result, s_result[:]
                nuevo = True
                guardar_mejor(N, mejorE, mejors, dir_base)   # ← persist en disco
                with lock:
                    if mejorE < shared_E.value:
                        shared_E.value = mejorE
                        for i, v in enumerate(mejors):
                            shared_seq[i] = v

            if nuevo:
                F = (N * N) / (2.0 * mejorE)
                linea = (f"  tanda {t}: NUEVO mejor E={mejorE}  "
                         f"F={F:.4f}  (objetivo {OPT})\n")
                f.write(linea)
                f.flush()

            if t % 10 == 0:
                F = (N * N) / (2.0 * mejorE)
                f.write(f"  ...tanda {t}, mejor E={mejorE}  "
                        f"F={F:.4f}  (óptimo {OPT})\n")
                f.flush()

            if mejorE <= OPT:
                f.write(f"\n  ¡ÓPTIMO ALCANZADO en tanda {t}!\n")
                seq_str = "".join("+" if x > 0 else "-" for x in mejors)
                f.write(f"  secuencia: {seq_str}\n")
                f.flush()
                stop_flag.value = 1
                break

        F = (N * N) / (2.0 * mejorE)
        f.write(f"\nFIN worker {worker_id}: E={mejorE}  F={F:.4f}\n")
        f.flush()


# ─────────────────────────── dashboard ───────────────────────────────────────

def barra(E, INICIO, OPT, ancho=35):
    RANGO = INICIO - OPT
    avance = max(0, RANGO - (E - OPT))
    pct = avance * 100 // RANGO
    b = min(ancho, pct * ancho // 100)
    return '█' * b + '░' * (ancho - b), pct


def leer_log(log_path, INICIO):
    try:
        with open(log_path) as f:
            contenido = f.read()
        es = re.findall(r'mejor E=(\d+)', contenido)
        ts = re.findall(r'tanda (\d+)', contenido)
        E_w = int(es[-1]) if es else INICIO
        t_w = ts[-1] if ts else '0'
        opt = 'ÓPTIMO ALCANZADO' in contenido
        return E_w, t_w, opt
    except Exception:
        return INICIO, '0', False


def cpu_pct(pid):
    """Lee CPU% de /proc/<pid>/stat de forma instantánea y liviana."""
    try:
        with open(f'/proc/{pid}/stat') as f:
            fields = f.read().split()
        utime  = int(fields[13])
        stime  = int(fields[14])
        with open('/proc/uptime') as f:
            uptime = float(f.read().split()[0])
        with open(f'/proc/{pid}/status') as f:
            for line in f:
                if line.startswith('VmRSS'):
                    break
        # Segunda lectura 0.2s después para calcular delta
        time.sleep(0.2)
        with open(f'/proc/{pid}/stat') as f:
            fields2 = f.read().split()
        utime2 = int(fields2[13])
        stime2 = int(fields2[14])
        with open('/proc/uptime') as f:
            uptime2 = float(f.read().split()[0])
        clk = os.sysconf('SC_CLK_TCK')
        delta_proc   = (utime2 + stime2) - (utime + stime)
        delta_uptime = uptime2 - uptime
        if delta_uptime <= 0:
            return '?'
        pct = 100.0 * (delta_proc / clk) / delta_uptime
        return f"{pct:.0f}"
    except Exception:
        return '?'


def dashboard(N, OPT, INICIO, log_paths, semillas, shared_E, procs, t_inicio):
    while True:
        activos = sum(1 for p in procs if p.is_alive())
        elapsed = int(time.time() - t_inicio)
        h, m, s = elapsed // 3600, (elapsed % 3600) // 60, elapsed % 60

        # Leer CPU% de cada worker (una sola vez por ciclo)
        cpus = [cpu_pct(p.pid) if p.is_alive() else '✗' for p in procs]

        print("\033[2J\033[H", end='', flush=True)
        print("╔══════════════════════════════════════════════════════╗")
        print("║  ESCALERA LABS TURBO — N={:<3d}  (objetivo E={:<4d})    ║".format(N, OPT))
        print("╚══════════════════════════════════════════════════════╝")
        print()

        for (log, sem), cpu in zip(zip(log_paths, semillas), cpus):
            E_w, t_w, opt_flag = leer_log(log, INICIO)
            bar, pct = barra(E_w, INICIO, OPT)
            nombre = f" S{sem:<5}"
            if opt_flag:
                print(f"  {nombre} │{bar}│ ✓ ¡ÓPTIMO!  CPU:{cpu}%")
            else:
                print(f"  {nombre} │{bar}│ {pct}%  E={E_w}  t={t_w}  CPU:{cpu}%")

        # Global mejor: usar el mínimo real de los logs si shared_E aún no actualizó
        gE = shared_E.value
        for log in log_paths:
            E_log, _, _ = leer_log(log, INICIO)
            if E_log < gE:
                gE = E_log
        gF = (N * N) / (2.0 * gE) if gE > 0 else 0
        print()
        print(f"  ▶ Global mejor:  E={gE}  F={gF:.4f}  "
              f"(objetivo E={OPT}  F≥{N*N/(2.0*OPT):.4f})")
        print(f"  Inicio E={INICIO} → Objetivo E={OPT}")
        print(f"  Activos: {activos}/2  │  "
              f"{h:02d}:{m:02d}:{s:02d} transcurrido  │  "
              f"{time.strftime('%H:%M:%S')}")

        if activos == 0:
            print("\n  Todos los workers terminaron.")
            break

        time.sleep(4.8)  # ~5s por ciclo (0.2s ya usados en cpu_pct)


# ──────────────────────────────── main ───────────────────────────────────────

def main():
    N      = int(sys.argv[1]) if len(sys.argv) > 1 else 70
    OPT    = int(sys.argv[2]) if len(sys.argv) > 2 else 308
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 500

    DIR = os.path.dirname(os.path.abspath(__file__))

    # Matar procesos viejos
    os.system("pkill -f 'buscar_tabu[345].py' 2>/dev/null")
    time.sleep(1)

    # Compilar motor C
    lib_path = compilar_motor(DIR)

    INICIO   = 543
    semillas = [42, 777]
    logs     = [
        os.path.join(DIR, 'escalera.out'),
        os.path.join(DIR, 'escalera_s777.out'),
    ]

    shared_E   = Value(ctypes.c_int, 99999)
    shared_seq = Array(ctypes.c_int, N)
    lock       = Lock()
    stop_flag  = Value(ctypes.c_int, 0)

    print(f"\n  LABS TURBO  N={N}  OPT={OPT}  tandas={tandas}")
    print(f"  Motor: C (-O3 -march=native)  |  2 núcleos\n")

    procs = []
    for i, (sem, log) in enumerate(zip(semillas, logs)):
        p = mp.Process(
            target=worker,
            args=(i, N, OPT, sem, tandas,
                  shared_E, shared_seq, lock, stop_flag,
                  log, lib_path, DIR),
            daemon=True,
        )
        p.start()
        procs.append(p)
        print(f"  Worker {i} (S{sem}) PID={p.pid} → núcleo {i}")

    print("\n  Dashboard en 5 segundos... (Ctrl+C para detener)\n")
    t_inicio = time.time()

    try:
        dashboard(N, OPT, INICIO, logs, semillas, shared_E, procs, t_inicio)
    except KeyboardInterrupt:
        print("\n\nDetenido por el usuario.")
    finally:
        stop_flag.value = 1
        for p in procs:
            p.join(timeout=3)

    gE = shared_E.value
    gF = (N * N) / (2.0 * gE)
    print(f"\n══════════════════════════════════════")
    print(f"  RESULTADO FINAL")
    print(f"  E={gE}  F={gF:.4f}  óptimo={OPT}")
    if gE <= OPT:
        print("  ¡ÓPTIMO ALCANZADO ✓!")
        seq = list(shared_seq[:])
        print("  " + "".join("+" if x > 0 else "-" for x in seq))
    else:
        print(f"  brecha: {gE - OPT} del óptimo")
    print(f"══════════════════════════════════════")


if __name__ == "__main__":
    mp.set_start_method('fork')
    main()
