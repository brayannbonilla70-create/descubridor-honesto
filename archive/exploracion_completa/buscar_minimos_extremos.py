#!/usr/bin/env python3
"""
Búsqueda extrema de mínimos globales para N=110 y N=120.
1000 semillas cada uno.
"""

import os, sys, json, random, time, math, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool, cpu_count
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
    if iters is None: iters = max(4000, N*120)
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

def buscar_cuenca(args):
    N, semilla = args
    rng = random.Random(semilla)
    lib = compilar_motor()
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar(s0, N, rng, iters=max(5000, N*150))
    lib.labs_rng_seed(ctypes.c_uint64(semilla))
    s_in = (ctypes.c_int*N)(*inicio)
    s_best = (ctypes.c_int*N)()
    E = lib.labs_tabu_run(s_in, N, 0, 50_000_000, max(4,N//4), 2*N, 200, s_best)
    return int(E)

def main():
    print("\n" + "="*70)
    print("  BÚSQUEDA EXTREMA — 1000 SEMILLAS")
    print("  N=110 y N=120")
    print("="*70)
    
    Ns = [110, 120]
    N_SEMILLAS = 1000
    n_cores = cpu_count()
    
    for N in Ns:
        print(f"\n  📊 N={N} — {N_SEMILLAS} búsquedas...")
        t_inicio = time.time()
        
        semillas = [N * 1000000 + i * 1234567 for i in range(N_SEMILLAS)]
        
        with Pool(processes=min(n_cores, 12)) as pool:
            resultados = pool.map(buscar_cuenca, [(N, s) for s in semillas])
        
        t_elapsed = time.time() - t_inicio
        
        frecuencias = Counter(resultados)
        E_min = min(resultados)
        E_max = max(resultados)
        n_cuencas = len(frecuencias)
        prob_min = frecuencias[E_min] / N_SEMILLAS * 100
        
        top_cuencas = sorted(frecuencias.items(), key=lambda x: -x[1])[:10]
        
        print(f"\n  ✅ N={N} completado en {t_elapsed/60:.1f} min")
        print(f"     Cuencas: {n_cuencas}")
        print(f"     Rango: [{E_min}, {E_max}]")
        print(f"     Mínimo global: E={E_min} ({prob_min:.2f}%)")
        print(f"     Top 10 cuencas: {top_cuencas}")
        
        with open(f'minimo_extremo_N{N}.json', 'w') as f:
            json.dump({
                'N': N,
                'semillas': N_SEMILLAS,
                'E_min': E_min,
                'E_max': E_max,
                'n_cuencas': n_cuencas,
                'prob_min': prob_min,
                'top_cuencas': top_cuencas,
                'todos_E': resultados[:100]
            }, f, indent=2)
        print(f"     Guardado: minimo_extremo_N{N}.json")
    
    print("\n" + "="*70)
    print("  COMPLETADO")
    print("="*70)

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
