#!/usr/bin/env python3
"""
experimento_saltos.py — Experimento específico para la ley del salto mínimo.
Ejecuta N=70,80,88,90,92,100 con 10 descensos cada uno.
"""
import os, json, random, time, ctypes, subprocess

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
    for k in range(1,N): 
        C[k] = sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]**2 for k in range(1,N))
    T = 10.0
    ratio = (0.05/10.0)**(1.0/iters)
    for _ in range(iters):
        j = rng.randrange(N)
        sj = s[j]
        dE = 0
        for k in range(1,N):
            oc = C[k]
            nc = oc
            if j+k < N: nc -= 2*sj*s[j+k]
            if j >= k:  nc -= 2*sj*s[j-k]
            dE += nc*nc - oc*oc
        if dE <= 0 or rng.random() < math.exp(-dE/T):
            for k in range(1,N):
                if j+k < N: C[k] -= 2*sj*s[j+k]
                if j >= k:  C[k] -= 2*sj*s[j-k]
            s[j] = -sj
            E += dE
        T *= ratio
    return E, s

def descenso_completo(N, run, lib, rng):
    """Ejecuta un descenso completo y devuelve los saltos observados."""
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar(s0, N, rng)
    
    mejorE = 999999
    mejors = inicio[:]
    descenso = []
    
    for tanda in range(10):
        lib.labs_rng_seed(ctypes.c_uint64(run*997 + N + tanda*1000003))
        s_in = (ctypes.c_int*N)(*mejors)
        s_best = (ctypes.c_int*N)()
        E = lib.labs_tabu_run(
            s_in, ctypes.c_int(N), ctypes.c_longlong(0),
            ctypes.c_int(5_000_000), ctypes.c_int(max(4,N//4)),
            ctypes.c_int(2*N), ctypes.c_int(30), s_best)
        E = int(E)
        if E < mejorE:
            mejorE = E
            mejors = list(s_best)
            descenso.append(E)
    
    # Calcular saltos
    saltos = []
    for i in range(len(descenso)-1):
        salto = descenso[i] - descenso[i+1]
        if salto > 0:
            saltos.append(salto)
    return saltos

def main():
    print("\n" + "="*60)
    print("  EXPERIMENTO: LEY DEL SALTO MÍNIMO")
    print("  ¿N múltiplo de 8 → salto mínimo = 4?")
    print("="*60)
    
    # Ns a probar: 70 (control), 80 (positivo), 88 (crítico), 90 (control), 92 (crítico), 100 (control)
    Ns = [70, 80, 88, 90, 92, 100]
    N_RUNS = 10  # 10 descensos por N
    
    lib = compilar_motor()
    resultados = {}
    
    for N in Ns:
        print(f"\n  N={N} — {N_RUNS} descensos...")
        todos_saltos = []
        rng = random.Random(N * 1234567)
        
        for run in range(N_RUNS):
            saltos = descenso_completo(N, run, lib, rng)
            todos_saltos.extend(saltos)
            print(f"    run {run+1:2d}: saltos={saltos if saltos else 'ninguno'}")
        
        if todos_saltos:
            salto_min = min(todos_saltos)
            salto_max = max(todos_saltos)
            tiene_4 = 4 in todos_saltos
            saltos_unicos = sorted(set(todos_saltos))
        else:
            salto_min = salto_max = 0
            tiene_4 = False
            saltos_unicos = []
        
        resultados[N] = {
            'N': N,
            'runs': N_RUNS,
            'total_saltos': len(todos_saltos),
            'salto_min': salto_min,
            'salto_max': salto_max,
            'tiene_salto_4': tiene_4,
            'saltos_unicos': saltos_unicos,
            'es_multiplo_8': N % 8 == 0
        }
        
        print(f"\n  → N={N}: min_salto={salto_min}, tiene_4={tiene_4}, N%8={N%8}")
    
    # Resumen final
    print("\n" + "="*60)
    print("  RESUMEN FINAL")
    print("="*60)
    print(f"{'N':>5}  {'N%8':>5}  {'min_salto':>10}  {'tiene_4?':>10}  {'¿múltiplo 8?':>12}")
    print("-"*55)
    for N in Ns:
        r = resultados[N]
        print(f"{N:>5}  {N%8:>5}  {r['salto_min']:>10}  {'SÍ' if r['tiene_salto_4'] else 'NO':>10}  {r['es_multiplo_8']!s:>12}")
    
    # Guardar resultados
    with open(os.path.join(DIR, 'experimento_saltos.json'), 'w') as f:
        json.dump(resultados, f, indent=2)
    print(f"\n  Resultados guardados en experimento_saltos.json")

if __name__ == '__main__':
    import math
    main()
