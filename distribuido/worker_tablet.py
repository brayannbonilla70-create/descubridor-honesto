#!/usr/bin/env python3
import sys, os, ctypes, random, math, time, json
import multiprocessing as mp
from multiprocessing import Value, Array, Lock
try: import requests
except: os.system("pip install requests -q"); import requests

SERVIDOR  = sys.argv[1] if len(sys.argv)>1 else "http://192.168.1.206:5000"
NOMBRE    = sys.argv[2] if len(sys.argv)>2 else "Tablet-S2"
N_WORKERS = int(sys.argv[3]) if len(sys.argv)>3 else 4

info = requests.get(f"{SERVIDOR}/mejor", timeout=5).json()
N   = info.get('N', 90)
OPT = info.get('OPT', 500)
print(f"Conectado: N={N} OPT={OPT} usando {N_WORKERS} núcleos")

DIR = os.path.dirname(os.path.abspath(__file__))

def compilar():
    lib_path = os.path.join(DIR, 'labs_motor.so')
    l = ctypes.CDLL(lib_path)
    l.labs_rng_seed.restype  = None
    l.labs_rng_seed.argtypes = [ctypes.c_uint64]
    l.labs_tabu_run.restype  = ctypes.c_longlong
    l.labs_tabu_run.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_longlong,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_int)]
    return l

def sa(s, N, rng, iters=None):
    if iters is None: iters = max(3000, N*80)
    s = s[:]
    C = [0]*N
    for k in range(1,N): C[k]=sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]**2 for k in range(1,N))
    T0,Tf = 10.0,0.05
    ratio = (Tf/T0)**(1.0/iters)
    T = T0
    for _ in range(iters):
        j=rng.randrange(N); sj=s[j]; dE=0
        for k in range(1,N):
            oc=C[k]; nc=oc
            if j+k<N: nc-=2*sj*s[j+k]
            if j>=k:  nc-=2*sj*s[j-k]
            dE+=nc*nc-oc*oc
        if dE<=0 or rng.random()<math.exp(-dE/T):
            for k in range(1,N):
                if j+k<N: C[k]-=2*sj*s[j+k]
                if j>=k:  C[k]-=2*sj*s[j-k]
            s[j]=-sj; E+=dE
        T*=ratio
    return E, s

def worker(wid, N, OPT, semilla, shared_E, shared_seq, lock, stop_flag):
    lib = compilar()
    rng = random.Random(semilla)
    mejorE = 999999
    mejors = None
    tandas = 0
    t_ping = time.time()
    nombre_w = f"{NOMBRE}-W{wid}"

    try:
        r = requests.get(f"{SERVIDOR}/mejor", timeout=5).json()
        gE = r.get('E', 999999)
        gS = r.get('seq', '')
        # FIX: verificar que la secuencia tenga el largo correcto
        if gS and len(gS) == N and gE < mejorE:
            mejorE = gE
            mejors = [1 if c=='+' else -1 for c in gS]
    except: pass

    while not stop_flag.value:
        with lock:
            gE = shared_E.value
            gs = list(shared_seq[:])
            # FIX: solo usar si tiene el largo correcto
            if gE < mejorE and len(gs) == N:
                mejorE = gE
                mejors = gs

        # Elegir inicio
        r = rng.random()
        # FIX: verificar largo de mejors antes de usar
        if mejors and len(mejors) == N and r < 0.4:
            inicio = mejors[:]
            k = rng.randint(N//4, N//3)
            # FIX: k no puede ser mayor que N
            k = min(k, N-1)
            for p in rng.sample(range(N), k):
                inicio[p] *= -1
        else:
            s0 = [rng.choice([-1,1]) for _ in range(N)]
            _, inicio = sa(s0, N, rng)

        lib.labs_rng_seed(ctypes.c_uint64(rng.randint(1, 2**63)))
        s_in   = (ctypes.c_int*N)(*inicio)
        s_best = (ctypes.c_int*N)()

        try:
            E = lib.labs_tabu_run(
                s_in, N, OPT,
                30_000_000, max(4,N//4),
                2*N, 150, s_best)
        except Exception as e:
            print(f"  [W{wid}] Error tabú: {e}", flush=True)
            continue

        s_res = list(s_best)
        tandas += 1

        if E < mejorE:
            mejorE = E
            mejors = s_res[:]
            seq = ''.join('+' if x>0 else '-' for x in s_res)
            with lock:
                if mejorE < shared_E.value:
                    shared_E.value = mejorE
                    for i,v in enumerate(mejors):
                        shared_seq[i] = v
            try:
                requests.post(f"{SERVIDOR}/reportar", json={
                    'E': int(E), 'seq': seq,
                    'worker_id': nombre_w, 'tandas': tandas,
                    'cpu_pct': 95, 'dispositivo': 'Tablet-ARM',
                    'estrategia': 'tabu-tablet'
                }, timeout=5)
            except: pass
            print(f"  [W{wid} t={tandas}] NUEVO E={mejorE} F={N*N/(2.0*mejorE):.4f}", flush=True)
            if mejorE <= OPT:
                stop_flag.value = 1; break

        if time.time() - t_ping > 15:
            t_ping = time.time()
            try:
                r = requests.post(f"{SERVIDOR}/ping", json={
                    'worker_id': nombre_w, 'tandas': tandas,
                    'cpu_pct': 95, 'E_local': mejorE,
                    'dispositivo': 'Tablet-ARM', 'estrategia': 'tabu-tablet'
                }, timeout=5).json()
                gE = r.get('mejor_E', 999999)
                gS = r.get('mejor_seq', '')
                # FIX: verificar largo
                if gS and len(gS) == N and gE < mejorE:
                    mejorE = gE
                    mejors = [1 if c=='+' else -1 for c in gS]
            except: pass
            print(f"  [W{wid} t={tandas}] local={mejorE}", flush=True)

def main():
    shared_E   = Value(ctypes.c_int, 999999)
    shared_seq = Array(ctypes.c_int, N)
    lock       = Lock()
    stop_flag  = Value(ctypes.c_int, 0)
    semillas   = [42+i*111 for i in range(N_WORKERS)]

    procs = []
    for i in range(N_WORKERS):
        p = mp.Process(target=worker,
                       args=(i, N, OPT, semillas[i],
                             shared_E, shared_seq, lock, stop_flag),
                       daemon=True)
        p.start(); procs.append(p)
        print(f"  Worker {i} PID={p.pid}")

    print(f"\n  {N_WORKERS} workers corriendo... (Ctrl+C para detener)\n")
    try:
        while True:
            time.sleep(10)
            activos = sum(1 for p in procs if p.is_alive())
            gE = shared_E.value
            print(f"  Global E={gE if gE<999999 else '—'}  Activos:{activos}/{N_WORKERS}", flush=True)
            if activos == 0 or stop_flag.value: break
    except KeyboardInterrupt:
        print("\nDetenido.")
    finally:
        stop_flag.value = 1
        for p in procs: p.join(timeout=3)

if __name__ == "__main__":
    mp.set_start_method('fork')
    main()
