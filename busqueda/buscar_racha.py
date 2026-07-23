#!/usr/bin/env python3
"""
buscar_racha.py — Motor turbo con inicialización informada por racha_max.

Basado en la observación empírica: racha_max r=-0.835 con E.
Las secuencias con rachas más largas tienden a tener E más baja.

Estrategia:
  - 40% de los inicios: racha alta garantizada (racha_min = N//6)
  - 30% de los inicios: racha distribuida (bloques de largo N//8)
  - 30% de los inicios: SA estándar (exploración libre)

Uso:
  python3 buscar_racha.py [N] [OPT] [tandas]
  python3 buscar_racha.py 90 500 2000
"""

import sys, os, ctypes, subprocess, random, math, time, json, re
import multiprocessing as mp
from multiprocessing import Value, Array, Lock

DIR = os.path.dirname(os.path.abspath(__file__))


def compilar_motor():
    src = os.path.join(DIR, 'labs_motor.c')
    lib = os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src) > os.path.getmtime(lib):
        print("  Compilando motor C...", flush=True)
        r = subprocess.run(['gcc','-O3','-march=native','-ffast-math',
                            '-shared','-fPIC','-o',lib,src],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("ERROR:", r.stderr); sys.exit(1)
    l = ctypes.CDLL(lib)
    l.labs_energia.restype  = ctypes.c_longlong
    l.labs_energia.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_int]
    l.labs_rng_seed.restype  = None
    l.labs_rng_seed.argtypes = [ctypes.c_uint64]
    l.labs_tabu_run.restype  = ctypes.c_longlong
    l.labs_tabu_run.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_longlong,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_int)]
    return l


def guardar(N, E, s):
    data = {"N":N, "E":E, "F":round(N*N/(2.0*E),6),
            "seq":"".join("+" if x>0 else "-" for x in s),
            "ts":time.strftime("%Y-%m-%d %H:%M:%S")}
    path = os.path.join(DIR, f"mejor_N{N}.json")
    with open(path+".tmp","w") as f: json.dump(data,f,indent=2)
    os.replace(path+".tmp", path)


def cargar(N):
    path = os.path.join(DIR, f"mejor_N{N}.json")
    if not os.path.exists(path): return None, None
    try:
        with open(path) as f: data = json.load(f)
        return data["E"], [1 if c=="+" else -1 for c in data["seq"]]
    except: return None, None


# ── inicializadores informados por racha ──────────────────────────────────────

def inicio_racha_minima(N, racha_min, rng):
    """Secuencia aleatoria con al menos una racha de largo racha_min."""
    s = [rng.choice([-1,1]) for _ in range(N)]
    val = rng.choice([-1,1])
    ini = rng.randrange(N - racha_min + 1)
    for i in range(ini, ini + racha_min):
        s[i] = val
    return s


def inicio_racha_distribuida(N, racha_obj, rng):
    """Construye la secuencia bloque a bloque con largo ~racha_obj/2."""
    s = []
    while len(s) < N:
        val   = rng.choice([-1,1])
        largo = max(1, int(rng.gauss(racha_obj/2, racha_obj/4)))
        largo = min(largo, racha_obj, N - len(s))
        s.extend([val] * largo)
    return s[:N]


def sa_calentar(s, N, rng, iters=None):
    if iters is None: iters = max(3000, N*80)
    s = s[:]
    C = [0]*N
    for k in range(1,N):
        C[k] = sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]*C[k] for k in range(1,N))
    T0,Tf = 10.0, 0.05
    ratio = (Tf/T0)**(1.0/iters)
    T = T0
    for _ in range(iters):
        j = rng.randrange(N); sj = s[j]; dE = 0
        for k in range(1,N):
            oc=C[k]; nc=oc
            if j+k<N: nc -= 2*sj*s[j+k]
            if j>=k:  nc -= 2*sj*s[j-k]
            dE += nc*nc - oc*oc
        if dE<=0 or rng.random()<math.exp(-dE/T):
            for k in range(1,N):
                if j+k<N: C[k] -= 2*sj*s[j+k]
                if j>=k:  C[k] -= 2*sj*s[j-k]
            s[j]=-sj; E+=dE
        T*=ratio
    return E, s


# ── worker ────────────────────────────────────────────────────────────────────

def worker(wid, N, OPT, semilla, tandas,
           shared_E, shared_seq, lock, stop_flag, log_path):
    try: os.sched_setaffinity(0, {wid})
    except: pass

    lib = compilar_motor()
    rng = random.Random(semilla)

    tenures = [max(4,N//4), max(4,N//3), max(4,N//2)]
    kick_umbral = 2*N
    racha_min  = max(4, N//6)
    racha_obj  = max(4, N//5)

    mejorE, mejors = cargar(N)
    if mejorE is None: mejorE = 999999

    contadores = {'racha_min':0, 'racha_dist':0, 'sa':0, 'global':0}

    with open(log_path, 'w') as f:
        f.write(f"[racha] W{wid} S={semilla} N={N} racha_min={racha_min}\n")
        f.flush()

        with lock:
            if mejorE < shared_E.value:
                shared_E.value = mejorE
                if mejors:
                    for i,v in enumerate(mejors): shared_seq[i]=v

        for t in range(1, tandas+1):
            if stop_flag.value: break

            with lock:
                gE = shared_E.value
                if gE < mejorE:
                    mejorE = gE
                    mejors = list(shared_seq[:])
                    contadores['global'] += 1

            lib.labs_rng_seed(ctypes.c_uint64(
                (semilla*1000003 + t*6364136223846793005) & 0xFFFFFFFFFFFFFFFF))

            # Elegir tipo de inicio según distribución 40/30/30
            r = rng.random()
            if r < 0.40:
                s0 = inicio_racha_minima(N, racha_min, rng)
                contadores['racha_min'] += 1
            elif r < 0.70:
                s0 = inicio_racha_distribuida(N, racha_obj, rng)
                contadores['racha_dist'] += 1
            else:
                s0 = [rng.choice([-1,1]) for _ in range(N)]
                _, s0 = sa_calentar(s0, N, rng)
                contadores['sa'] += 1

            # Si hay un mejor conocido, 20% de las veces partir desde él
            if mejors and rng.random() < 0.20:
                s0 = mejors[:]
                k  = rng.randint(N//4, N//3)
                for p in rng.sample(range(N), k): s0[p] *= -1

            s_in   = (ctypes.c_int*N)(*s0)
            s_best = (ctypes.c_int*N)()
            tenure = tenures[t % len(tenures)]

            E = lib.labs_tabu_run(
                s_in, ctypes.c_int(N), ctypes.c_longlong(OPT),
                ctypes.c_int(40_000_000), ctypes.c_int(tenure),
                ctypes.c_int(kick_umbral), ctypes.c_int(200), s_best)

            s_res = list(s_best)

            if E < mejorE:
                mejorE = E; mejors = s_res[:]
                guardar(N, E, s_res)
                with lock:
                    if mejorE < shared_E.value:
                        shared_E.value = mejorE
                        for i,v in enumerate(mejors): shared_seq[i]=v
                f.write(f"  [t={t}] NUEVO E={mejorE}  F={N*N/(2.0*mejorE):.4f}"
                        f"  {'¡OPT!' if mejorE<=OPT else ''}\n")
                f.flush()
                if mejorE <= OPT:
                    stop_flag.value = 1; break

            if t % 20 == 0:
                f.write(f"  [t={t}] E={mejorE}  F={N*N/(2.0*mejorE):.4f}"
                        f"  rm={contadores['racha_min']} rd={contadores['racha_dist']}"
                        f" sa={contadores['sa']}\n")
                f.flush()

        f.write(f"\nFIN W{wid}: E={mejorE}  F={N*N/(2.0*mejorE):.4f}\n")
        f.write(f"Inicios: racha_min={contadores['racha_min']} "
                f"racha_dist={contadores['racha_dist']} sa={contadores['sa']}\n")


def cpu_pct(pid):
    try:
        with open(f'/proc/{pid}/stat') as f: f1 = f.read().split()
        t1 = int(f1[13])+int(f1[14])
        with open('/proc/uptime') as f: u1 = float(f.read().split()[0])
        time.sleep(0.2)
        with open(f'/proc/{pid}/stat') as f: f2 = f.read().split()
        t2 = int(f2[13])+int(f2[14])
        with open('/proc/uptime') as f: u2 = float(f.read().split()[0])
        clk = os.sysconf('SC_CLK_TCK')
        return f"{100*(t2-t1)/clk/(u2-u1):.0f}"
    except: return '?'


def main():
    N      = int(sys.argv[1]) if len(sys.argv) > 1 else 90
    OPT    = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 2000

    print(f"\n╔══════════════════════════════════════════════════════╗")
    print(f"║  BUSCAR RACHA — N={N}  OPT={OPT}                   ║")
    print(f"║  40% racha_min  30% racha_dist  30% SA libre        ║")
    print(f"╚══════════════════════════════════════════════════════╝\n")

    shared_E   = Value(ctypes.c_int, 99999)
    shared_seq = Array(ctypes.c_int, N)
    lock       = Lock()
    stop_flag  = Value(ctypes.c_int, 0)
    semillas   = [42, 777]
    logs       = [os.path.join(DIR, f'racha_{s}.out') for s in semillas]

    E_disco, _ = cargar(N)
    if E_disco:
        shared_E.value = E_disco
        print(f"  Cargado del disco: E={E_disco}")

    procs = []
    for i,(sem,log) in enumerate(zip(semillas,logs)):
        p = mp.Process(target=worker,
                       args=(i,N,OPT,sem,tandas,
                             shared_E,shared_seq,lock,stop_flag,log),
                       daemon=True)
        p.start(); procs.append(p)
        print(f"  Worker {i} (S{sem}) PID={p.pid}")

    t0 = time.time()
    INICIO = 650 if N==90 else 543
    print("\n  Corriendo... (Ctrl+C para detener)\n")

    try:
        while True:
            time.sleep(4.8)
            activos = sum(1 for p in procs if p.is_alive())
            elapsed = int(time.time()-t0)
            h,m = elapsed//3600, (elapsed%3600)//60
            gE = shared_E.value
            gF = N*N/(2.0*gE) if gE<99999 else 0

            cpus = [cpu_pct(p.pid) if p.is_alive() else '✗' for p in procs]

            print(f"\033[2J\033[H", end='')
            print(f"╔══════════════════════════════════════════════════════╗")
            print(f"║  BUSCAR RACHA — N={N}  (objetivo E={OPT})           ║")
            print(f"╚══════════════════════════════════════════════════════╝")

            RANGO = INICIO - OPT
            for i,(log,sem,cpu) in enumerate(zip(logs,semillas,cpus)):
                try:
                    cont = open(log).read()
                    es = re.findall(r'E=(\d+)', cont)
                    ts = re.findall(r't=(\d+)', cont)
                    Ew = int(es[-1]) if es else INICIO
                    tw = ts[-1] if ts else '0'
                except: Ew,tw = INICIO,'0'
                avance = max(0, RANGO-(Ew-OPT))
                pct = avance*100//RANGO
                bar = '█'*min(35,pct*35//100) + '░'*(35-min(35,pct*35//100))
                print(f"   S{sem:<5} │{bar}│ {pct}%  E={Ew}  t={tw}  CPU:{cpu}%")

            print(f"\n  ▶ Global: E={gE}  F={gF:.4f}  (OPT={OPT})")
            print(f"  Activos: {activos}/2  │  {h:02d}:{m:02d} transcurrido")

            for log,sem in zip(logs,semillas):
                try:
                    lines = [l.strip() for l in open(log)
                             if 'NUEVO' in l or 'FIN' in l]
                    if lines: print(f"    S{sem}: {lines[-1]}")
                except: pass

            if activos==0 or stop_flag.value: break

    except KeyboardInterrupt:
        print("\nDetenido.")
    finally:
        stop_flag.value=1
        for p in procs: p.join(timeout=3)

    gE = shared_E.value
    print(f"\n  RESULTADO: E={gE}  F={N*N/(2.0*gE):.4f}")


if __name__=="__main__":
    mp.set_start_method('fork')
    main()
