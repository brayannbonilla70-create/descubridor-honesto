#!/usr/bin/env python3
"""
Escalera automática para N=110 y N=120.
"""

import os, sys, json, time, subprocess, ctypes, random, math, signal

DIR = os.path.dirname(os.path.abspath(__file__))

def compilar_motor():
    src = os.path.join(DIR, 'labs_motor.c')
    lib = os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src) > os.path.getmtime(lib):
        subprocess.run(['gcc','-O3','-march=native','-ffast-math',
                        '-shared','-fPIC','-o',lib,src], check=True)
    l = ctypes.CDLL(lib)
    l.labs_rng_seed.restype = None
    l.labs_rng_seed.argtypes = [ctypes.c_uint64]
    l.labs_tabu_run.restype = ctypes.c_longlong
    l.labs_tabu_run.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_longlong,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_int)]
    return l

def sa_calentar(s, N, rng, iters=None):
    if iters is None: iters = max(3000, N*100)
    s = s[:]
    C = [0]*N
    for k in range(1,N): C[k] = sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]**2 for k in range(1,N))
    T, ratio = 10.0, (0.05/10.0)**(1.0/iters)
    for _ in range(iters):
        j = rng.randrange(N); sj = s[j]; dE = 0
        for k in range(1,N):
            oc, nc = C[k], C[k]
            if j+k < N: nc -= 2*sj*s[j+k]
            if j >= k:  nc -= 2*sj*s[j-k]
            dE += nc*nc - oc*oc
        if dE <= 0 or rng.random() < math.exp(-dE/T):
            for k in range(1,N):
                if j+k < N: C[k] -= 2*sj*s[j+k]
                if j >= k:  C[k] -= 2*sj*s[j-k]
            s[j], E = -sj, E + dE
        T *= ratio
    return E, s

def buscar(N, OPT, timeout_min=30):
    print(f"\n  BUSCANDO N={N} (objetivo E={OPT})")
    lib = compilar_motor()
    rng = random.Random(42)
    
    mejorE = 999999
    mejors = None
    t_ultimo = time.time()
    t_inicio = time.time()
    tandas = 0
    
    while True:
        if mejors and rng.random() < 0.4:
            inicio = mejors[:]
            k = rng.randint(N//4, N//3)
            for p in rng.sample(range(N), k):
                inicio[p] *= -1
        else:
            s0 = [rng.choice([-1,1]) for _ in range(N)]
            _, inicio = sa_calentar(s0, N, rng)
        
        lib.labs_rng_seed(ctypes.c_uint64(rng.randint(1, 2**63)))
        s_in = (ctypes.c_int*N)(*inicio)
        s_best = (ctypes.c_int*N)()
        
        E = lib.labs_tabu_run(s_in, N, OPT, 40_000_000, max(4,N//4), 2*N, 200, s_best)
        s_res = list(s_best)
        tandas += 1
        
        if E < mejorE:
            mejorE = E
            mejors = s_res[:]
            t_ultimo = time.time()
            F = N*N/(2.0*mejorE)
            seq = ''.join('+' if x>0 else '-' for x in s_res)
            elapsed = int(time.time()-t_inicio)
            print(f"    ★ t={tandas} E={mejorE} F={F:.4f} [{elapsed//60:02d}:{elapsed%60:02d}]")
            
            # Guardar
            with open(f'mejor_N{N}.json', 'w') as f:
                json.dump({'N':N,'E':mejorE,'F':F,'seq':seq,'ts':time.strftime('%Y-%m-%d %H:%M:%S')}, f, indent=2)
            
            if mejorE <= OPT:
                print(f"  ¡ÓPTIMO ALCANZADO! E={mejorE}")
                break
        
        if (time.time() - t_ultimo) / 60 > timeout_min:
            print(f"  Sin mejora por {timeout_min} min → finalizando")
            break
        
        if tandas % 50 == 0:
            sin = (time.time()-t_ultimo)/60
            print(f"    [t={tandas}] E={mejorE} sin_mejora={sin:.1f}min")

def main():
    print("\n" + "="*60)
    print("  ESCALERA — N=110 y N=120")
    print("  OPT estimados: 110→950, 120→1100")
    print("="*60)
    
    buscar(110, 950, timeout_min=30)
    buscar(120, 1100, timeout_min=30)
    
    print("\n" + "="*60)
    print("  COMPLETADO")
    print("="*60)

if __name__ == '__main__':
    main()
