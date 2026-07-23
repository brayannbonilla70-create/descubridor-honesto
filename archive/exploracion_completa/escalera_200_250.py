#!/usr/bin/env python3
"""
🪜 ESCALERA N=200-250
Ejecuta LABS para obtener datos reales de F(N)
"""

import os
import sys
import json
import time
import random
import math
import ctypes
import subprocess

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

def buscar_N(N, OPT, timeout_min, lib, rng):
    print(f"\n  BUSCANDO N={N} (OPT={OPT})")
    
    mejorE = 999999
    mejors = None
    t_ultimo = time.time()
    t_inicio = time.time()
    tandas = 0
    
    while True:
        if mejors and rng.random() < 0.4:
            inicio = mejors[:]
            k = min(rng.randint(N//4, N//3), N-1)
            for p in rng.sample(range(N), k):
                inicio[p] *= -1
        else:
            s0 = [rng.choice([-1, 1]) for _ in range(N)]
            inicio = s0[:]
        
        lib.labs_rng_seed(ctypes.c_uint64(rng.randint(1, 2**63)))
        s_in = (ctypes.c_int*N)(*inicio)
        s_best = (ctypes.c_int*N)()
        
        E = lib.labs_tabu_run(
            s_in, N, OPT,
            30_000_000,
            max(4, N//4),
            2*N,
            200,
            s_best
        )
        
        s_res = list(s_best)
        tandas += 1
        
        if E < mejorE:
            mejorE = E
            mejors = s_res[:]
            t_ultimo = time.time()
            F = N*N/(2.0*mejorE)
            elapsed = int(time.time() - t_inicio)
            print(f"    ★ E={mejorE} F={F:.4f} [{elapsed//60:02d}:{elapsed%60:02d}]")
            
            # Guardar
            with open(f'mejor_N{N}.json', 'w') as f:
                json.dump({
                    'N': N,
                    'E': mejorE,
                    'F': F,
                    'seq': ''.join('+' if x > 0 else '-' for x in mejors),
                    'ts': time.strftime('%Y-%m-%d %H:%M:%S')
                }, f, indent=2)
        
        if (time.time() - t_ultimo) / 60 >= timeout_min:
            break
        
        if tandas % 100 == 0:
            sin = (time.time() - t_ultimo) / 60
            print(f"    [t={tandas}] E={mejorE} sin={sin:.1f}min")
    
    return mejorE

def main():
    print("\n" + "=" * 70)
    print("  🪜 ESCALERA N=200-250")
    print("  Recolectando datos para el ORÁCULO DE MÉRITO")
    print("=" * 70)
    
    lib = compilar_motor()
    rng = random.Random(42)
    
    for N in range(200, 251, 5):
        OPT = int(N * N / 12)
        E = buscar_N(N, OPT, 5, lib, rng)
        F = N * N / (2.0 * E)
        print(f"\n  N={N} COMPLETADO: E={E} F={F:.4f}")
        time.sleep(2)

if __name__ == "__main__":
    main()
