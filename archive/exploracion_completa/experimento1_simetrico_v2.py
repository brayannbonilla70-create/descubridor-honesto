#!/usr/bin/env python3
"""
experimento1_simetrico_v2.py — Búsqueda antisimétrica usando el motor C.

IDEA: En vez de reimplementar tabú en Python (lento), usamos labs_tabu_run
en C pero solo generamos inicios antisimétricos y filtramos resultados.

El motor C explora libremente, pero:
  1. Todos los puntos de inicio cumplen s[i] = -s[N-1-i]
  2. Si el paisaje antisimétrico domina, el motor convergirá a soluciones
     que también lo cumplan (como pasó con E=311)

Esto es un test de hipótesis: ¿el motor C, arrancando siempre desde
un punto antisimétrico, encuentra E menor o igual que arrancando aleatorio?

Uso:
  python3 experimento1_simetrico_v2.py [N] [OPT] [tandas]
"""

import sys, os, json, random, time, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Value, Array, Lock

DIR = os.path.dirname(os.path.abspath(__file__))


def compilar_motor():
    src = os.path.join(DIR, 'labs_motor.c')
    lib = os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src) > os.path.getmtime(lib):
        subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math',
                        '-shared', '-fPIC', '-o', lib, src], check=True)
    l = ctypes.CDLL(lib)
    l.labs_energia.restype  = ctypes.c_longlong
    l.labs_energia.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_int]
    l.labs_rng_seed.restype  = None
    l.labs_rng_seed.argtypes = [ctypes.c_uint64]
    l.labs_tabu_run.restype  = ctypes.c_longlong
    l.labs_tabu_run.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_longlong,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_int),
    ]
    return l


def inicio_antisimetrico(N, rng):
    """Genera inicio que cumple s[i] = -s[N-1-i]. Solo decide N//2 bits."""
    mitad = [rng.choice([-1, 1]) for _ in range(N // 2)]
    s = list(mitad)
    if N % 2 == 1:
        s.append(1)
    s.extend(-x for x in reversed(mitad))
    return s


def verificar_antisim(s):
    N = len(s)
    return all(s[i] == -s[N-1-i] for i in range(N // 2))


def guardar(N, E, s, metodo="antisim_v2"):
    data = {"N": N, "E": E, "F": round(N*N/(2.0*E), 6),
            "seq": "".join("+" if x > 0 else "-" for x in s),
            "ts": time.strftime("%Y-%m-%d %H:%M:%S"), "metodo": metodo}
    path = os.path.join(DIR, f"mejor_N{N}.json")
    with open(path + ".tmp", "w") as f: json.dump(data, f, indent=2)
    os.replace(path + ".tmp", path)


def worker(wid, N, OPT, semilla, tandas, shared_E, shared_seq, lock, stop_flag, log_path):
    try:
        os.sched_setaffinity(0, {wid})
    except Exception:
        pass

    lib = compilar_motor()
    rng = random.Random(semilla)

    tenures = [max(4, N//8), max(4, N//6), max(4, N//4), max(4, N//3)]
    kick_umbral = 2 * N
    mejorE = 99999
    mejors = None

    # Cargar mejor del disco
    p = os.path.join(DIR, f"mejor_N{N}.json")
    if os.path.exists(p):
        with open(p) as f: data = json.load(f)
        mejorE = data["E"]
        mejors = [1 if c=="+" else -1 for c in data["seq"]]

    with open(log_path, 'w') as f:
        f.write(f"[antisim v2] W{wid} S={semilla} N={N}\n"); f.flush()

        with lock:
            if mejorE < shared_E.value:
                shared_E.value = mejorE
                for i, v in enumerate(mejors): shared_seq[i] = v

        n_antisim = 0  # contador de inicios antisimétricos usados
        n_total   = 0

        for t in range(1, tandas + 1):
            if stop_flag.value: break

            with lock:
                gE = shared_E.value
                if gE < mejorE:
                    mejorE = gE
                    mejors = list(shared_seq[:])

            # Semilla C única por tanda
            lib.labs_rng_seed(ctypes.c_uint64(
                (semilla * 1000003 + t * 6364136223846793005) & 0xFFFFFFFFFFFFFFFF))

            # Decidir tipo de inicio
            usar_antisim = (t % 2 == 0)  # 50% antisimétrico, 50% libre
            n_total += 1

            if usar_antisim:
                inicio = inicio_antisimetrico(N, rng)
                n_antisim += 1
            elif t % 5 == 0 and mejors is not None:
                # Perturbación desde el mejor global
                inicio = mejors[:]
                for p2 in rng.sample(range(N), rng.randint(N//4, N//3)):
                    inicio[p2] *= -1
            else:
                inicio = [rng.choice([-1, 1]) for _ in range(N)]

            s_in   = (ctypes.c_int * N)(*inicio)
            s_best = (ctypes.c_int * N)()
            tenure = tenures[t % len(tenures)]

            E = lib.labs_tabu_run(
                s_in, ctypes.c_int(N), ctypes.c_longlong(OPT),
                ctypes.c_int(30_000_000), ctypes.c_int(tenure),
                ctypes.c_int(kick_umbral), ctypes.c_int(150), s_best)

            s_res  = list(s_best)
            es_as  = verificar_antisim(s_res)

            if E < mejorE:
                mejorE = E; mejors = s_res[:]
                guardar(N, E, s_res)
                with lock:
                    if mejorE < shared_E.value:
                        shared_E.value = mejorE
                        for i, v in enumerate(mejors): shared_seq[i] = v

                tipo = "ANTISIM" if usar_antisim else "libre"
                f.write(f"  [t={t}] NUEVO E={mejorE}  F={N*N/(2.0*mejorE):.4f}"
                        f"  inicio={tipo}  resultado_antisim={es_as}"
                        f"  {'¡ÓPTIMO!' if mejorE<=OPT else ''}\n")
                f.flush()
                if mejorE <= OPT:
                    stop_flag.value = 1; break

            if t % 25 == 0:
                pct_as = n_antisim * 100 // n_total
                f.write(f"  [t={t}] E={mejorE}  F={N*N/(2.0*mejorE):.4f}"
                        f"  resultados_antisim={pct_as}%_de_inicios\n")
                f.flush()

        f.write(f"\nFIN W{wid}: E={mejorE}  F={N*N/(2.0*mejorE):.4f}\n")


def main():
    N      = int(sys.argv[1]) if len(sys.argv) > 1 else 70
    OPT    = int(sys.argv[2]) if len(sys.argv) > 2 else 308
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 400

    print(f"\n╔══════════════════════════════════════════════════════╗")
    print(f"║  EXPERIMENTO 1 v2 — Motor C + Inicios Antisim      ║")
    print(f"║  N={N}  OPT={OPT}  50% inicios antisimétricos      ║")
    print(f"║  Logs: antisim_42.out  antisim_777.out              ║")
    print(f"╚══════════════════════════════════════════════════════╝\n")

    shared_E   = Value(ctypes.c_int, 99999)
    shared_seq = Array(ctypes.c_int, N)
    lock       = Lock()
    stop_flag  = Value(ctypes.c_int, 0)
    semillas   = [42, 777]
    logs       = [os.path.join(DIR, f'antisim_{s}.out') for s in semillas]

    procs = []
    for i, (sem, log) in enumerate(zip(semillas, logs)):
        p = mp.Process(target=worker,
                       args=(i, N, OPT, sem, tandas,
                             shared_E, shared_seq, lock, stop_flag, log),
                       daemon=True)
        p.start(); procs.append(p)
        print(f"  Worker {i} (S{sem}) PID={p.pid}")

    t0 = time.time()
    print("\n  Corriendo... (Ctrl+C para detener)\n")

    try:
        while True:
            time.sleep(15)
            activos = sum(1 for p in procs if p.is_alive())
            h = int(time.time()-t0)//3600
            m = (int(time.time()-t0)%3600)//60
            gE = shared_E.value
            gF = N*N/(2.0*gE) if gE < 99999 else 0
            print(f"  [{h:02d}:{m:02d}]  E={gE}  F={gF:.4f}  Activos:{activos}/2",
                  flush=True)
            for log, sem in zip(logs, semillas):
                try:
                    lines = [l.strip() for l in open(log)
                             if any(x in l for x in ['NUEVO','mejor','FIN'])]
                    if lines: print(f"    S{sem}: {lines[-1]}")
                except: pass
            if activos == 0 or stop_flag.value: break
    except KeyboardInterrupt:
        print("\nDetenido.")
    finally:
        stop_flag.value = 1
        for p in procs: p.join(timeout=3)

    gE = shared_E.value
    print(f"\n  RESULTADO FINAL: E={gE}  F={N*N/(2.0*gE):.4f}")
    if gE <= OPT:
        seq = list(shared_seq[:])
        print("  ¡ÓPTIMO!  " + "".join("+" if x>0 else "-" for x in seq))

if __name__ == "__main__":
    mp.set_start_method('fork')
    main()
