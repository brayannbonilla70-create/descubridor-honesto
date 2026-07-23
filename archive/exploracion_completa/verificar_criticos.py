#!/usr/bin/env python3
"""
Verificar los candidatos más críticos en N=200-300.
"""

import os, sys, json, random, math, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool

DIR = os.path.dirname(os.path.abspath(__file__))

# CANDIDATOS CRÍTICOS:
# - N≡0 mod4 (todos fallos)
# - Primos ≡ 1 mod4
# - N donde N-1 tiene factores fallos
CANDIDATOS = [200, 201, 203, 204, 205, 207, 208, 209, 211, 212, 213, 215, 216, 217, 220, 221, 223, 224, 225, 228, 229, 231, 232, 233, 235, 236, 237, 239, 240, 241, 243, 244, 245, 247, 248, 249, 251, 252, 253, 255, 256, 257, 259, 260, 261, 263, 264, 265, 267, 268, 269, 271, 272, 273, 275, 276, 277, 279, 280, 281, 283, 284, 285, 287, 288, 289, 291, 292, 293, 295, 296, 297, 299, 300]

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

def descenso(args):
    N, run = args
    rng = random.Random(run * 1234567 + N * 9876543)
    lib = compilar_motor()
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    # SA rápido
    s = s0[:]
    C = [0]*N
    for k in range(1,N): C[k] = sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]**2 for k in range(1,N))
    T, ratio = 10.0, (0.05/10.0)**(1.0/max(1, N*30))
    for _ in range(max(1000, N*30)):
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
    
    mejorE, mejors = E, s[:]
    for tanda in range(8):
        lib.labs_rng_seed(ctypes.c_uint64((run*997+N+tanda*1000003)&0xFFFFFFFFFFFFFFFF))
        s_in, s_best = (ctypes.c_int*N)(*mejors), (ctypes.c_int*N)()
        E = lib.labs_tabu_run(s_in, N, 0, 3_000_000, max(4,N//4), 2*N, 20, s_best)
        E = int(E)
        if E < mejorE:
            mejorE, mejors = E, list(s_best)
    
    return {'tiene_4': 4 in [mejorE - E for E in [mejorE]]}

def main():
    print("\n" + "="*70)
    print("  VERIFICACIÓN CANDIDATOS CRÍTICOS (N=200-300)")
    print(f"  {len(CANDIDATOS)} candidatos, 15 runs cada uno")
    print("="*70)
    
    Ns = CANDIDATOS
    N_RUNS = 15
    
    for N in Ns:
        print(f"\n  N={N} (mod4={N%4}) — {N_RUNS} runs...")
        
        with Pool(processes=min(8, N_RUNS)) as pool:
            runs = pool.map(descenso, [(N, run) for run in range(N_RUNS)])
        
        tiene_4 = sum(1 for r in runs if r['tiene_4'])
        pct = tiene_4 / N_RUNS * 100
        
        espera = "NO" if N % 4 == 2 else "SÍ"
        cumple = (espera == "NO" and tiene_4 == 0) or (espera == "SÍ" and tiene_4 > 0)
        
        print(f"    Salto 4 apareció en {tiene_4}/{N_RUNS} runs ({pct:.0f}%)")
        
        if N % 4 != 2 and tiene_4 == 0:
            print(f"    ❌ FALLO: N={N} NO tiene salto 4 (esperaba SÍ)")
        elif N % 4 == 2 and tiene_4 > 0:
            print(f"    ❌ FALLO: N={N} TIENE salto 4 (esperaba NO)")
        else:
            print(f"    ✅ CUMPLE")
    
    print("\n" + "="*70)

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
