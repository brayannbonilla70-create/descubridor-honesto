#!/usr/bin/env python3
"""
experimento_saltos_v2.py — Más muestras para ver el patrón real.
50 descensos por N, solo N críticos.
"""

import os, sys, json, random, time, math, ctypes, subprocess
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
        'descenso': descenso_list,
        'saltos': saltos,
        'min_salto': min(saltos) if saltos else None,
        'tiene_4': 4 in saltos,
        'tiene_8': 8 in saltos,
        'E_final': descenso_list[-1] if descenso_list else None
    }

def main():
    print("\n" + "="*60)
    print("  EXPERIMENTO SALTOS V2 — 50 descensos por N")
    print("  N críticos: 80, 88, 92, 100")
    print("="*60)
    
    Ns = [80, 88, 92, 100]
    N_RUNS = 50
    
    for N in Ns:
        print(f"\n  N={N} — {N_RUNS} descensos en paralelo...")
        
        # Usar multiprocessing para acelerar
        with Pool(processes=min(cpu_count(), 8)) as pool:
            resultados_runs = pool.map(descenso, [(N, run) for run in range(N_RUNS)])
        
        # Analizar
        todos_saltos = []
        runs_con_4 = 0
        runs_con_8 = 0
        min_saltos = []
        
        for r in resultados_runs:
            if r['saltos']:
                todos_saltos.extend(r['saltos'])
                min_saltos.append(r['min_salto'])
                if r['tiene_4']: runs_con_4 += 1
                if r['tiene_8']: runs_con_8 += 1
        
        if todos_saltos:
            global_min = min(todos_saltos)
            global_max = max(todos_saltos)
            freq_4 = runs_con_4 / N_RUNS * 100
            freq_8 = runs_con_8 / N_RUNS * 100
            saltos_unicos = sorted(set(todos_saltos))
        else:
            global_min = global_max = 0
            freq_4 = freq_8 = 0
            saltos_unicos = []
        
        print(f"\n  N={N}:")
        print(f"    global min_salto = {global_min}")
        print(f"    global max_salto = {global_max}")
        print(f"    salto 4 aparece en {freq_4:.0f}% de los descensos")
        print(f"    salto 8 aparece en {freq_8:.0f}% de los descensos")
        print(f"    saltos únicos: {saltos_unicos[:20]}")
        
        # Guardar
        with open(f'saltos_N{N}.json', 'w') as f:
            json.dump({
                'N': N,
                'runs': N_RUNS,
                'global_min': global_min,
                'global_max': global_max,
                'frecuencia_4_pct': freq_4,
                'frecuencia_8_pct': freq_8,
                'saltos_unicos': saltos_unicos,
                'resultados_runs': resultados_runs[:10]  # solo primeros 10
            }, f, indent=2)
    
    print("\n" + "="*60)
    print("  COMPLETADO")
    print("="*60)

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
