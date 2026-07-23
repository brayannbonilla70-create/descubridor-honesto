#!/usr/bin/env python3
"""
buscar_memetico_v2.py — Memético con diversidad forzada.

Corrección vs v1:
  - Pool con criterio de diversidad: no acepta secuencias demasiado
    similares (distancia Hamming < N//4) aunque sean mejores en E
  - Si div=0, inyecta automáticamente secuencias SA frescas
  - Selección por torneo con presión de diversidad

Uso:
  python3 buscar_memetico_v2.py [N] [OPT] [tandas]
  python3 buscar_memetico_v2.py 90 500 2000
"""

import sys, os, ctypes, subprocess, random, math, time, json, re
import multiprocessing as mp
from multiprocessing import Value, Array, Lock

DIR = os.path.dirname(os.path.abspath(__file__))


def compilar_motor():
    src = os.path.join(DIR, 'labs_motor.c')
    lib = os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src) > os.path.getmtime(lib):
        r = subprocess.run(['gcc','-O3','-march=native','-ffast-math',
                            '-shared','-fPIC','-o',lib,src],
                           capture_output=True, text=True)
        if r.returncode != 0: print("ERROR:", r.stderr); sys.exit(1)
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
    data = {"N":N,"E":E,"F":round(N*N/(2.0*E),6),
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


def hamming(s1, s2):
    return sum(a!=b for a,b in zip(s1,s2))


def sa_calentar(s, N, rng, iters=None):
    if iters is None: iters = max(3000, N*80)
    s = s[:]
    C = [0]*N
    for k in range(1,N):
        C[k] = sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]*C[k] for k in range(1,N))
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


# ── pool con diversidad forzada ───────────────────────────────────────────────

class PoolDiverso:
    def __init__(self, max_size, N, dist_min=None):
        self.max_size  = max_size
        self.N         = N
        self.dist_min  = dist_min or N // 5
        self.miembros  = []  # lista de [E, s]

    def intentar_agregar(self, E, s):
        """
        Agrega si:
          - El pool no está lleno, O
          - Es mejor que el peor Y suficientemente diferente de todos
        Devuelve True si se agregó.
        """
        # Verificar diversidad contra todos los miembros
        for m in self.miembros:
            if hamming(s, m[1]) < self.dist_min:
                # Demasiado similar — solo reemplazar si es mejor
                if E < m[0]:
                    m[0] = E; m[1] = s[:]
                    self.miembros.sort(key=lambda x: x[0])
                return False

        if len(self.miembros) < self.max_size:
            self.miembros.append([E, s[:]])
            self.miembros.sort(key=lambda x: x[0])
            return True

        # Pool lleno — reemplazar el peor si mejora E
        if E < self.miembros[-1][0]:
            self.miembros[-1] = [E, s[:]]
            self.miembros.sort(key=lambda x: x[0])
            return True

        return False

    def mejor_E(self):
        return self.miembros[0][0] if self.miembros else 99999

    def diversidad(self):
        if len(self.miembros) < 2: return 0
        return self.miembros[-1][0] - self.miembros[0][0]

    def hamming_medio(self):
        if len(self.miembros) < 2: return 0
        pares = [(i,j) for i in range(len(self.miembros))
                       for j in range(i+1,len(self.miembros))]
        if not pares: return 0
        return sum(hamming(self.miembros[i][1], self.miembros[j][1])
                   for i,j in pares) / len(pares)

    def seleccionar(self, rng, presion=0.7):
        """Torneo: con prob presion elige al mejor, sino aleatorio."""
        if rng.random() < presion:
            return self.miembros[0]
        return rng.choice(self.miembros)

    def necesita_frescura(self):
        """True si el pool está convergido."""
        return self.hamming_medio() < self.N // 8


# ── operadores de cruce ───────────────────────────────────────────────────────

def cruce_un_punto(s1, s2, N, rng):
    p = rng.randint(N//4, 3*N//4)
    return s1[:p] + s2[p:]

def cruce_uniforme(s1, s2, N, rng):
    return [s1[i] if rng.random()<0.5 else s2[i] for i in range(N)]

def cruce_segmento(s1, s2, N, rng):
    largo = rng.randint(N//5, N//2)
    ini   = rng.randrange(N-largo+1)
    hijo  = s1[:]
    hijo[ini:ini+largo] = s2[ini:ini+largo]
    return hijo

def cruce_mejor_zona(s1, s2, N, rng):
    zona = N//4
    C1=[0]*N; C2=[0]*N
    for k in range(1,N):
        C1[k]=sum(s1[i]*s1[i+k] for i in range(N-k))
        C2[k]=sum(s2[i]*s2[i+k] for i in range(N-k))
    E1z=[sum(C1[k]**2 for k in range(z*zona+1,(z+1)*zona+1)) for z in range(4)]
    E2z=[sum(C2[k]**2 for k in range(z*zona+1,(z+1)*zona+1)) for z in range(4)]
    hijo=s1[:]
    for z in range(4):
        if E2z[z]<E1z[z]:
            ini=z*zona; fin=(z+1)*zona if z<3 else N
            hijo[ini:fin]=s2[ini:fin]
    return hijo


# ── worker ────────────────────────────────────────────────────────────────────

def worker(wid, N, OPT, semilla, tandas,
           shared_E, shared_seq, lock, stop_flag, log_path):
    try: os.sched_setaffinity(0, {wid})
    except: pass

    lib   = compilar_motor()
    rng   = random.Random(semilla)
    pool  = PoolDiverso(max_size=16, N=N)
    tenure    = max(4, N//4)
    kick_umb  = 2*N
    n_inyecciones = 0

    # Inicializar pool con SA diverso
    E_disco, s_disco = cargar(N)
    if E_disco and s_disco:
        pool.intentar_agregar(E_disco, s_disco)

    n_sa_init = 30
    for _ in range(n_sa_init):
        s0 = [rng.choice([-1,1]) for _ in range(N)]
        E0, s0 = sa_calentar(s0, N, rng)
        pool.intentar_agregar(E0, s0)

    mejorE = pool.mejor_E()
    mejors = pool.miembros[0][1][:]

    with open(log_path, 'w') as f:
        f.write(f"[memetico v2] W{wid} S={semilla} N={N}\n")
        f.write(f"  Pool: {len(pool.miembros)} miembros  "
                f"E_mejor={mejorE}  ham_medio={pool.hamming_medio():.1f}\n")
        f.flush()

        with lock:
            if mejorE < shared_E.value:
                shared_E.value = mejorE
                for i,v in enumerate(mejors): shared_seq[i]=v

        for t in range(1, tandas+1):
            if stop_flag.value: break

            with lock:
                gE = shared_E.value
                if gE < mejorE:
                    mejorE = gE
                    mejors = list(shared_seq[:])
                    pool.intentar_agregar(gE, mejors)

            lib.labs_rng_seed(ctypes.c_uint64(
                (semilla*1000003+t*6364136223846793005)&0xFFFFFFFFFFFFFFFF))

            # Detectar convergencia del pool e inyectar frescura
            if pool.necesita_frescura() or t % 50 == 0:
                s0 = [rng.choice([-1,1]) for _ in range(N)]
                _, s0 = sa_calentar(s0, N, rng)
                inicio = s0
                n_inyecciones += 1
            else:
                # Cruce normal
                p1 = pool.seleccionar(rng, presion=0.6)
                p2 = pool.seleccionar(rng, presion=0.3)
                intentos = 0
                while p1 is p2 and intentos < 5:
                    p2 = pool.seleccionar(rng, presion=0.3)
                    intentos += 1

                s1, s2 = p1[1], p2[1]
                op = t % 8
                if op <= 2:   inicio = cruce_un_punto(s1,s2,N,rng)
                elif op <= 4: inicio = cruce_uniforme(s1,s2,N,rng)
                elif op <= 6: inicio = cruce_segmento(s1,s2,N,rng)
                else:         inicio = cruce_mejor_zona(s1,s2,N,rng)

            s_in   = (ctypes.c_int*N)(*inicio)
            s_best = (ctypes.c_int*N)()

            E = lib.labs_tabu_run(
                s_in, ctypes.c_int(N), ctypes.c_longlong(OPT),
                ctypes.c_int(30_000_000), ctypes.c_int(tenure),
                ctypes.c_int(kick_umb), ctypes.c_int(150), s_best)

            s_res = list(s_best)
            pool.intentar_agregar(E, s_res)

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
                    stop_flag.value=1; break

            if t % 20 == 0:
                ham = pool.hamming_medio()
                f.write(f"  [t={t}] E={mejorE}  F={N*N/(2.0*mejorE):.4f}"
                        f"  pool={len(pool.miembros)}  ham={ham:.1f}"
                        f"  inyecc={n_inyecciones}\n")
                f.flush()

        f.write(f"\nFIN W{wid}: E={mejorE}  F={N*N/(2.0*mejorE):.4f}"
                f"  inyecciones={n_inyecciones}\n")


def cpu_pct(pid):
    try:
        with open(f'/proc/{pid}/stat') as f: f1=f.read().split()
        t1=int(f1[13])+int(f1[14])
        with open('/proc/uptime') as f: u1=float(f.read().split()[0])
        time.sleep(0.2)
        with open(f'/proc/{pid}/stat') as f: f2=f.read().split()
        t2=int(f2[13])+int(f2[14])
        with open('/proc/uptime') as f: u2=float(f.read().split()[0])
        clk=os.sysconf('SC_CLK_TCK')
        return f"{100*(t2-t1)/clk/(u2-u1):.0f}"
    except: return '?'


def main():
    N      = int(sys.argv[1]) if len(sys.argv) > 1 else 90
    OPT    = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 2000

    print(f"\n╔══════════════════════════════════════════════════════╗")
    print(f"║  MEMÉTICO v2 — N={N}  OPT={OPT}                    ║")
    print(f"║  Pool diverso + inyección automática de frescura    ║")
    print(f"╚══════════════════════════════════════════════════════╝\n")

    shared_E   = Value(ctypes.c_int, 99999)
    shared_seq = Array(ctypes.c_int, N)
    lock       = Lock()
    stop_flag  = Value(ctypes.c_int, 0)
    semillas   = [42, 777]
    logs       = [os.path.join(DIR, f'memetico2_{s}.out') for s in semillas]

    E_disco, _ = cargar(N)
    if E_disco:
        shared_E.value = E_disco
        print(f"  Cargado: E={E_disco}\n")

    procs = []
    for i,(sem,log) in enumerate(zip(semillas,logs)):
        p = mp.Process(target=worker,
                       args=(i,N,OPT,sem,tandas,
                             shared_E,shared_seq,lock,stop_flag,log),
                       daemon=True)
        p.start(); procs.append(p)
        print(f"  Worker {i} (S{sem}) PID={p.pid}")

    t0=time.time(); INICIO=700
    print("\n  Inicializando (1-2 min)...\n")

    try:
        while True:
            time.sleep(4.8)
            activos = sum(1 for p in procs if p.is_alive())
            elapsed = int(time.time()-t0)
            h,m = elapsed//3600,(elapsed%3600)//60
            gE = shared_E.value
            gF = N*N/(2.0*gE) if gE<99999 else 0
            cpus = [cpu_pct(p.pid) if p.is_alive() else '✗' for p in procs]

            print(f"\033[2J\033[H",end='')
            print(f"╔══════════════════════════════════════════════════════╗")
            print(f"║  MEMÉTICO v2 — N={N}  (objetivo E={OPT})           ║")
            print(f"╚══════════════════════════════════════════════════════╝")

            RANGO = INICIO-OPT
            for log,sem,cpu in zip(logs,semillas,cpus):
                try:
                    cont=open(log).read()
                    es=re.findall(r'E=(\d+)',cont)
                    ts=re.findall(r't=(\d+)\]',cont)
                    hams=re.findall(r'ham=([\d.]+)',cont)
                    inys=re.findall(r'inyecc=(\d+)',cont)
                    Ew=int(es[-1]) if es else INICIO
                    tw=ts[-1] if ts else '0'
                    ham=hams[-1] if hams else '?'
                    iny=inys[-1] if inys else '0'
                except: Ew,tw,ham,iny=INICIO,'0','?','0'
                avance=max(0,RANGO-(Ew-OPT))
                pct=avance*100//RANGO
                bar='█'*min(35,pct*35//100)+'░'*(35-min(35,pct*35//100))
                print(f"   S{sem:<5} │{bar}│ {pct}%  E={Ew}  t={tw}"
                      f"  ham={ham}  inj={iny}  CPU:{cpu}%")

            print(f"\n  ▶ Global: E={gE}  F={gF:.4f}  (OPT={OPT})")
            print(f"  Activos: {activos}/2  │  {h:02d}:{m:02d} transcurrido")
            for log,sem in zip(logs,semillas):
                try:
                    lines=[l.strip() for l in open(log) if 'NUEVO' in l or 'FIN' in l]
                    if lines: print(f"    S{sem}: {lines[-1]}")
                except: pass

            if activos==0 or stop_flag.value: break

    except KeyboardInterrupt:
        print("\nDetenido.")
    finally:
        stop_flag.value=1
        for p in procs: p.join(timeout=3)

    gE=shared_E.value
    print(f"\n  RESULTADO: E={gE}  F={N*N/(2.0*gE):.4f}")


if __name__=="__main__":
    mp.set_start_method('fork')
    main()
