#!/usr/bin/env python3
"""
experimento_saltos_v3.py — 50 descensos por N, 8 núcleos en paralelo.
Ns: 70,80,88,90,92,100,104,112
"""

import os, sys, json, random, time, math, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool, cpu_count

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

def descenso(args):
    N, run = args
    rng = random.Random(run * 1234567 + N * 9876543)
    lib = compilar_motor()
    
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar(s0, N, rng)
    
    mejorE, mejors, descenso_list = 999999, inicio[:], []
    for tanda in range(10):
        lib.labs_rng_seed(ctypes.c_uint64((run*997+N+tanda*1000003)&0xFFFFFFFFFFFFFFFF))
        s_in, s_best = (ctypes.c_int*N)(*mejors), (ctypes.c_int*N)()
        E = lib.labs_tabu_run(s_in, N, 0, 5_000_000, max(4,N//4), 2*N, 30, s_best)
        E = int(E)
        if E < mejorE:
            mejorE, mejors = E, list(s_best)
            descenso_list.append(E)
    
    saltos = []
    for i in range(len(descenso_list)-1):
        salto = descenso_list[i] - descenso_list[i+1]
        if salto > 0:
            saltos.append(salto)
    
    return {
        'run': run,
        'saltos': saltos,
        'min_salto': min(saltos) if saltos else None,
        'tiene_4': 4 in saltos,
        'tiene_8': 8 in saltos,
        'tiene_12': 12 in saltos,
        'tiene_16': 16 in saltos,
        'n_saltos': len(saltos),
        'E_final': descenso_list[-1] if descenso_list else None
    }

def main():
    print("\n" + "="*60)
    print("  EXPERIMENTO SALTOS V3 — 50 descensos por N")
    print("  Ns: 70,80,88,90,92,100,104,112")
    print("="*60)
    
    Ns = [70, 80, 88, 90, 92, 100, 104, 112]
    N_RUNS = 50
    resultados = {}
    
    for N in Ns:
        print(f"\n  N={N} — {N_RUNS} descensos (paralelo)...")
        
        with Pool(processes=min(cpu_count(), 8)) as pool:
            runs = pool.map(descenso, [(N, run) for run in range(N_RUNS)])
        
        todos_saltos = []
        stats = {'tiene_4':0, 'tiene_8':0, 'tiene_12':0, 'tiene_16':0, 'n_saltos_total':0}
        
        for r in runs:
            if r['saltos']:
                todos_saltos.extend(r['saltos'])
                stats['n_saltos_total'] += r['n_saltos']
                if r['tiene_4']: stats['tiene_4'] += 1
                if r['tiene_8']: stats['tiene_8'] += 1
                if r['tiene_12']: stats['tiene_12'] += 1
                if r['tiene_16']: stats['tiene_16'] += 1
        
        if todos_saltos:
            resultados[N] = {
                'N': N,
                'N_mod_8': N % 8,
                'runs': N_RUNS,
                'total_saltos': len(todos_saltos),
                'min_salto_global': min(todos_saltos),
                'max_salto_global': max(todos_saltos),
                'saltos_unicos': sorted(set(todos_saltos))[:30],
                'frecuencia_4_pct': round(stats['tiene_4'] / N_RUNS * 100, 1),
                'frecuencia_8_pct': round(stats['tiene_8'] / N_RUNS * 100, 1),
                'frecuencia_12_pct': round(stats['tiene_12'] / N_RUNS * 100, 1),
                'frecuencia_16_pct': round(stats['tiene_16'] / N_RUNS * 100, 1),
                'saltos_por_descenso_promedio': round(stats['n_saltos_total'] / N_RUNS, 1)
            }
    
    print("\n" + "="*60)
    print("  RESUMEN FINAL")
    print("="*60)
    print(f"{'N':>5}  {'N%8':>5}  {'min':>5}  {'%4':>6}  {'%8':>6}  {'%12':>7}  {'%16':>7}  {'saltos/run':>11}")
    print("-"*65)
    for N in Ns:
        if N in resultados:
            r = resultados[N]
            print(f"{N:>5}  {r['N_mod_8']:>5}  {r['min_salto_global']:>5}  "
                  f"{r['frecuencia_4_pct']:>5.0f}%  {r['frecuencia_8_pct']:>5.0f}%  "
                  f"{r['frecuencia_12_pct']:>5.0f}%  {r['frecuencia_16_pct']:>5.0f}%  "
                  f"{r['saltos_por_descenso_promedio']:>10.1f}")
        else:
            print(f"{N:>5}  {N%8:>5}  {'---':>5}  {'---':>6}  {'---':>6}  {'---':>7}  {'---':>7}  {'---':>11}")
    
    with open('experimento_saltos_v3.json', 'w') as f:
        json.dump(resultados, f, indent=2)
    print("\n  Guardado: experimento_saltos_v3.json")

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
