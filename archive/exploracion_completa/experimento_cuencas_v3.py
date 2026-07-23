#!/usr/bin/env python3
"""
experimento_cuencas_v3.py — 200 semillas para N=90 y N=100.
Estima distribución real de cuencas.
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
    if iters is None: iters = max(2000, N*60)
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
    
    # Generar inicio
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar(s0, N, rng, iters=max(3000, N*80))
    
    # Tabú principal
    lib.labs_rng_seed(ctypes.c_uint64(semilla))
    s_in = (ctypes.c_int*N)(*inicio)
    s_best = (ctypes.c_int*N)()
    
    E = lib.labs_tabu_run(
        s_in, N, 0,
        30_000_000,           # 30M iteraciones
        max(4, N//4),
        2*N,
        150,
        s_best
    )
    
    return int(E)

def main():
    print("\n" + "="*60)
    print("  EXPERIMENTO CUENCAS V3 — 200 semillas")
    print("  N=90 y N=100")
    print("="*60)
    
    Ns = [90, 100]
    N_SEMILLAS = 200
    
    for N in Ns:
        print(f"\n  N={N} — {N_SEMILLAS} búsquedas...")
        
        semillas = [N * 1000000 + i * 1234567 for i in range(N_SEMILLAS)]
        
        with Pool(processes=min(cpu_count(), 8)) as pool:
            resultados = pool.map(buscar_cuenca, [(N, s) for s in semillas])
        
        # Análisis
        frecuencias = Counter(resultados)
        E_min = min(resultados)
        E_max = max(resultados)
        n_cuencas = len(frecuencias)
        
        # Distribución ordenada
        distribucion = sorted(frecuencias.items())
        
        # Probabilidad de la cuenca más profunda
        prob_min = frecuencias[E_min] / N_SEMILLAS * 100
        
        print(f"\n  RESULTADOS N={N}:")
        print(f"    Búsquedas: {N_SEMILLAS}")
        print(f"    Cuencas distintas: {n_cuencas}")
        print(f"    Rango E: [{E_min}, {E_max}]")
        print(f"    Cuenca más profunda (E={E_min}): {frecuencias[E_min]} veces ({prob_min:.1f}%)")
        print(f"    Distribución (E -> frecuencia):")
        for E, freq in distribucion[:10]:
            barra = '█' * int(freq / N_SEMILLAS * 50)
            print(f"      E={E}: {freq:3d} veces ({freq/N_SEMILLAS*100:4.1f}%) {barra}")
        
        # Guardar
        with open(f'cuencas_N{N}_200.json', 'w') as f:
            json.dump({
                'N': N,
                'semillas': N_SEMILLAS,
                'E_min': E_min,
                'E_max': E_max,
                'n_cuencas': n_cuencas,
                'probabilidad_cuenca_profunda_pct': prob_min,
                'distribucion': distribucion,
                'todos_E': resultados
            }, f, indent=2)
        
        print(f"\n  Guardado: cuencas_N{N}_200.json")
    
    print("\n" + "="*60)
    print("  COMPLETADO")
    print("="*60)

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
