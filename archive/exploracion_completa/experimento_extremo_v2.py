#!/usr/bin/env python3
"""
EXPERIMENTO EXTREMO V2 — N=130, 140, 150, 160, 170
Estrategia: Múltiples inicios + búsqueda larga
"""

import os, sys, json, random, time, math, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool, cpu_count

DIR = os.path.dirname(os.path.abspath(__file__))

# Ns a atacar
Ns = [130, 140, 150, 160, 170]
SEMILLAS_POR_N = 100  # 100 semillas por N
ITERACIONES = 60_000_000  # 60M iteraciones por tanda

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
    if iters is None: iters = max(5000, N*150)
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

def buscar(args):
    N, semilla = args
    rng = random.Random(semilla)
    lib = compilar_motor()
    
    # Generar inicio con SA largo
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar(s0, N, rng, iters=max(8000, N*180))
    
    # Ejecutar tabú
    lib.labs_rng_seed(ctypes.c_uint64(semilla))
    s_in = (ctypes.c_int*N)(*inicio)
    s_best = (ctypes.c_int*N)()
    
    E = lib.labs_tabu_run(s_in, N, 0, ITERACIONES, max(4,N//4), 2*N, 250, s_best)
    
    return int(E), list(s_best)

def main():
    print("\n" + "="*70)
    print("  EXPERIMENTO EXTREMO V2")
    print(f"  N={Ns}, {SEMILLAS_POR_N} semillas cada uno")
    print(f"  {ITERACIONES//1_000_000}M iteraciones por tanda")
    print("="*70)
    
    resultados = {}
    n_cores = cpu_count()
    
    for N in Ns:
        print(f"\n  📊 N={N} — {SEMILLAS_POR_N} búsquedas...")
        t_inicio = time.time()
        
        semillas = [N * 1000000 + i * 1234567 for i in range(SEMILLAS_POR_N)]
        
        with Pool(processes=min(n_cores, 12)) as pool:
            resultados_parciales = pool.map(buscar, [(N, s) for s in semillas])
        
        t_elapsed = time.time() - t_inicio
        
        # Extraer mejores
        Es = [r[0] for r in resultados_parciales]
        E_min = min(Es)
        
        # Encontrar la secuencia del mínimo
        for E, s in resultados_parciales:
            if E == E_min:
                seq = ''.join('+' if x>0 else '-' for x in s)
                break
        
        F = N*N/(2.0*E_min)
        
        print(f"\n  ✅ N={N} completado en {t_elapsed/60:.1f} min")
        print(f"     Mejor E: {E_min}")
        print(f"     Factor F: {F:.4f}")
        print(f"     Secuencia: {seq[:60]}..." if len(seq)>60 else f"     Secuencia: {seq}")
        
        # Guardar
        data = {
            'N': N,
            'E': E_min,
            'F': F,
            'seq': seq,
            'semillas': SEMILLAS_POR_N,
            'iteraciones': ITERACIONES,
            'tiempo_min': round(t_elapsed/60, 1)
        }
        with open(f'mejor_extremo_N{N}.json', 'w') as f:
            json.dump(data, f, indent=2)
        
        resultados[N] = data
    
    # Resumen
    print("\n" + "="*70)
    print("  RESUMEN FINAL")
    print("="*70)
    print(f"{'N':>5} {'Mejor E':>10} {'F':>10} {'Tiempo':>10}")
    print("-"*40)
    for N in Ns:
        r = resultados[N]
        print(f"{N:>5} {r['E']:>10} {r['F']:>10.4f} {r['tiempo_min']:>10.1f}min")
    
    print("\n" + "="*70)

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
