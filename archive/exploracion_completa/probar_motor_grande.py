#!/usr/bin/env python3
"""
Probar el motor inteligente en N donde los descubrimientos aplican.
N=183-199 (zona de transición)
"""

import os, sys, json, random, math, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool

DIR = os.path.dirname(os.path.abspath(__file__))

# Fallos confirmados
FALLOS = [183, 184, 185, 187, 188, 189, 191, 192, 193, 195, 196, 197, 199]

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

def buscar(N, semilla):
    rng = random.Random(semilla)
    lib = compilar_motor()
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    
    # SA con poda
    s = s0[:]
    C = [0]*N
    for k in range(1,N): C[k] = sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]**2 for k in range(1,N))
    T, ratio = 10.0, (0.05/10.0)**(1.0/max(1, N*50))
    for _ in range(max(2000, N*50)):
        j = rng.randrange(N)
        sj = s[j]
        dE = 0
        for k in range(1,N):
            oc, nc = C[k], C[k]
            if j+k < N: nc -= 2*sj*s[j+k]
            if j >= k: nc -= 2*sj*s[j-k]
            dE += nc*nc - oc*oc
        # PODA: si N≡2 mod4, no aceptar ΔE=4
        if N % 4 == 2 and dE == 4:
            continue
        if dE <= 0 or rng.random() < math.exp(-dE/T):
            for k in range(1,N):
                if j+k < N: C[k] -= 2*sj*s[j+k]
                if j >= k: C[k] -= 2*sj*s[j-k]
            s[j], E = -sj, E + dE
        T *= ratio
    
    # Tabú
    lib.labs_rng_seed(ctypes.c_uint64(semilla))
    s_in = (ctypes.c_int*N)(*s)
    s_best = (ctypes.c_int*N)()
    E_final = lib.labs_tabu_run(s_in, N, 0, 20_000_000, max(4,N//4), 2*N, 150, s_best)
    
    return int(E_final)

def main():
    print("\n" + "="*70)
    print("  PROBANDO MOTOR INTELIGENTE EN N=183-199")
    print("  (zona donde los descubrimientos aplican)")
    print("="*70)
    
    for N in FALLOS[:5]:  # Probar primeros 5 fallos
        print(f"\n  📊 N={N} (es fallo)")
        mejores = []
        for i in range(5):
            E = buscar(N, semilla=i*1234567)
            mejores.append(E)
            print(f"    Run {i+1}: E={E}")
        print(f"    Mejor E: {min(mejores)}")
        print(f"    Promedio: {sum(mejores)/len(mejores):.0f}")

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
