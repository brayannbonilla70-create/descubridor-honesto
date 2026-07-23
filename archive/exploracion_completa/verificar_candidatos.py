#!/usr/bin/env python3
"""
Verificar candidatos a fallos con 20 runs cada uno (más rápido).
"""

import os, sys, json, random, math, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool

DIR = os.path.dirname(os.path.abspath(__file__))

# CANDIDATOS PRIORIDAD ALTA
CANDIDATOS = [131, 132, 137, 139, 140, 144, 149, 151, 156, 157, 160, 163, 167, 168, 173, 179, 180, 181, 191, 192, 193, 196, 197, 199, 200]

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
    for tanda in range(8):  # 8 tandas para ser más rápido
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
    return {'saltos': saltos, 'tiene_4': 4 in saltos}

def main():
    print("\n" + "="*70)
    print("  VERIFICACIÓN DE CANDIDATOS A FALLOS")
    print(f"  {len(CANDIDATOS)} candidatos, 20 runs cada uno")
    print("="*70)
    
    N_RUNS = 20
    resultados = {}
    
    for N in CANDIDATOS:
        print(f"\n  N={N} (mod4={N%4}) — {N_RUNS} runs...")
        
        with Pool(processes=min(8, N_RUNS)) as pool:
            runs = pool.map(descenso, [(N, run) for run in range(N_RUNS)])
        
        tiene_4 = sum(1 for r in runs if r['tiene_4'])
        pct = tiene_4 / N_RUNS * 100
        
        espera = "NO" if N % 4 == 2 else "SÍ"
        cumple = (espera == "NO" and tiene_4 == 0) or (espera == "SÍ" and tiene_4 > 0)
        
        resultados[N] = {
            'N': N,
            'mod4': N % 4,
            'tiene_4': tiene_4 > 0,
            'pct': pct,
            'cumple': cumple
        }
        
        print(f"    Salto 4 apareció en {tiene_4}/{N_RUNS} runs ({pct:.0f}%)")
        print(f"    Regla espera: {espera} salto 4 → {'✅ CUMPLE' if cumple else '❌ FALLA'}")
    
    # Resumen
    print("\n" + "="*70)
    print("  RESUMEN DE CANDIDATOS")
    print("="*70)
    
    fallos = [N for N, r in resultados.items() if not r['cumple']]
    cumplen = [N for N, r in resultados.items() if r['cumple']]
    
    print(f"\n  ✅ CUMPLEN ({len(cumplen)}): {sorted(cumplen)[:10]}...")
    print(f"\n  ❌ FALLOS ({len(fallos)}): {sorted(fallos)}")
    
    if fallos:
        print(f"\n  🎯 NUEVOS FALLOS ENCONTRADOS: {sorted(fallos)}")
    
    with open('resultados_candidatos.json', 'w') as f:
        json.dump(resultados, f, indent=2)
    print("\n  Guardado: resultados_candidatos.json")

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
