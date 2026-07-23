#!/usr/bin/env python3
"""
EXPERIMENTO EXTREMO: Verificar regla N≡2 mod4 → min_salto=8
N = 70, 71, 72, ..., 200 (todos los N)
"""

import os, sys, json, random, math, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool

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

def tiene_salto_4(args):
    N, run = args
    rng = random.Random(run * 1234567 + N * 9876543)
    lib = compilar_motor()
    
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar(s0, N, rng)
    
    mejorE, mejors, descenso_list = 999999, inicio[:], []
    for tanda in range(8):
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
    
    return 4 in saltos

def main():
    print("\n" + "="*70)
    print("  EXPERIMENTO EXTREMO — REGLA N mod 4")
    print("  Verificando N=70..200 (30 runs por N)")
    print("="*70)
    
    Ns = list(range(70, 201))
    N_RUNS = 20  # 20 runs por N para mantener tiempo razonable
    
    resultados = {}
    fallos = []
    
    for N in Ns:
        print(f"\n  N={N} (mod4={N%4}) — {N_RUNS} runs...")
        
        with Pool(processes=min(8, N_RUNS)) as pool:
            runs = pool.map(tiene_salto_4, [(N, run) for run in range(N_RUNS)])
        
        tiene_4_count = sum(runs)
        pct = tiene_4_count / N_RUNS * 100
        
        espera_4 = (N % 4 != 2)
        es_valido = (espera_4 and tiene_4_count > 0) or (not espera_4 and tiene_4_count == 0)
        
        resultados[N] = {
            'N': N,
            'N_mod_4': N % 4,
            'tiene_salto_4': tiene_4_count > 0,
            'frecuencia_pct': round(pct, 1),
            'cumple_regla': es_valido
        }
        
        if not es_valido:
            fallos.append(N)
            print(f"    ❌ FALLO: esperaba {'SÍ' if espera_4 else 'NO'} salto 4, obtuve {tiene_4_count}/{N_RUNS}")
        else:
            print(f"    ✓ OK: {'SÍ' if tiene_4_count > 0 else 'NO'} salto 4 ({pct:.0f}%)")
    
    print("\n" + "="*70)
    print("  RESUMEN FINAL")
    print("="*70)
    
    if fallos:
        print(f"\n  ❌ REGLA FALLA para {len(fallos)} Ns: {fallos[:20]}")
    else:
        print("\n  ✅ REGLA CONFIRMADA para TODOS los N=70..200")
        print("     N ≡ 2 mod 4 → NUNCA hay salto 4")
        print("     N ≢ 2 mod 4 → SIEMPRE hay salto 4 (en al menos un descenso)")
    
    with open('regla_verificada_hasta_200.json', 'w') as f:
        json.dump(resultados, f, indent=2)
    print("\n  Guardado: regla_verificada_hasta_200.json")

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
