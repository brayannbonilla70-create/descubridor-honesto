#!/usr/bin/env python3
"""
Confirmar los resultados de cuencas para N=110 y N=120
Con solo 50 semillas (rápido) para verificar la tendencia.
"""

import os, json, random, math, time, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool
from collections import Counter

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
            if j >= k: nc -= 2*sj*s[j-k]
            dE += nc*nc - oc*oc
        if dE <= 0 or rng.random() < math.exp(-dE/T):
            for k in range(1,N):
                if j+k < N: C[k] -= 2*sj*s[j+k]
                if j >= k: C[k] -= 2*sj*s[j-k]
            s[j], E = -sj, E + dE
        T *= ratio
    return E, s

def buscar_cuenca(args):
    N, semilla = args
    rng = random.Random(semilla)
    lib = compilar_motor()
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar(s0, N, rng, iters=max(4000, N*120))
    lib.labs_rng_seed(ctypes.c_uint64(semilla))
    s_in = (ctypes.c_int*N)(*inicio)
    s_best = (ctypes.c_int*N)()
    E = lib.labs_tabu_run(s_in, N, 0, 40_000_000, max(4,N//4), 2*N, 200, s_best)
    return int(E)

def main():
    print("\n" + "="*60)
    print("  CONFIRMACIÓN DE CUENCAS — N=110 y N=120")
    print("  50 semillas cada uno (rápido)")
    print("="*60)
    
    Ns = [110, 120]
    N_SEMILLAS = 50
    
    for N in Ns:
        print(f"\n  N={N} — {N_SEMILLAS} búsquedas...")
        semillas = [N * 1000000 + i * 1234567 for i in range(N_SEMILLAS)]
        
        with Pool(processes=min(8, N_SEMILLAS)) as pool:
            resultados = pool.map(buscar_cuenca, [(N, s) for s in semillas])
        
        frecuencias = Counter(resultados)
        E_min = min(resultados)
        E_max = max(resultados)
        n_cuencas = len(frecuencias)
        prob_min = frecuencias[E_min] / N_SEMILLAS * 100
        
        print(f"\n  N={N}:")
        print(f"    Cuencas: {n_cuencas}")
        print(f"    Rango: [{E_min}, {E_max}]")
        print(f"    Mínimo: E={E_min} ({prob_min:.1f}%)")
        print(f"    Distribución: {sorted(frecuencias.items())[:8]}")
    
    print("\n" + "="*60)
    print("  COMPARACIÓN CON EXPERIMENTO EXTREMO:")
    print("  N=110: esperado 29 cuencas, E_min=1003")
    print("  N=120: esperado 50 cuencas, E_min=1240")
    print("  (Verificar si los resultados coinciden)")
    print("="*60)

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
