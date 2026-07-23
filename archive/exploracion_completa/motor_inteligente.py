#!/usr/bin/env python3
"""
Motor de búsqueda inteligente con descubrimientos inyectados.
"""

import os, sys, json, random, math, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool, cpu_count

DIR = os.path.dirname(os.path.abspath(__file__))

# ========== DESCUBRIMIENTOS INYECTADOS ==========

# 1. Fallos confirmados (N que no tienen salto 4)
FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

# 2. Regla del salto mínimo
def min_salto(N):
    if N % 4 == 2:
        return 8
    else:
        return 4

# 3. Estructura de árbol: N → factores(N-1)
def obtener_factores(n):
    f = []
    d = 2
    while d*d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f

# 4. Dimensión fractal (para ajustar muestreo)
def cuencas_estimadas(N):
    return int(0.02 * (N ** 1.585))

# ========== MOTOR INTELIGENTE ==========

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

def sa_calentar_inteligente(s, N, rng, iters=None):
    """SA con poda basada en la regla del salto mínimo."""
    if iters is None:
        # Usar más iteraciones si N es fallo
        if N in FALLOS:
            iters = max(5000, N*100)
        else:
            iters = max(3000, N*80)
    
    s = s[:]
    C = [0]*N
    for k in range(1,N): C[k] = sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]**2 for k in range(1,N))
    T, ratio = 10.0, (0.05/10.0)**(1.0/iters)
    
    # Obtener min_salto para podar
    ms = min_salto(N)
    
    for _ in range(iters):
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
    return E, s

def buscar_inteligente(N, semilla, OPT=0, iters=30_000_000):
    """Búsqueda con descubrimientos inyectados."""
    rng = random.Random(semilla)
    lib = compilar_motor()
    
    # Generar inicio con SA inteligente
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar_inteligente(s0, N, rng)
    
    # Ajustar iteraciones según si N es fallo
    if N in FALLOS:
        iters = int(iters * 1.5)  # 50% más de iteraciones para fallos
    
    lib.labs_rng_seed(ctypes.c_uint64(semilla))
    s_in = (ctypes.c_int*N)(*inicio)
    s_best = (ctypes.c_int*N)()
    
    E = lib.labs_tabu_run(s_in, N, OPT, iters, max(4,N//4), 2*N, 200, s_best)
    
    return int(E), list(s_best)

def main():
    print("\n" + "="*70)
    print("  MOTOR INTELIGENTE LABS")
    print("  Con descubrimientos inyectados:")
    print(f"  - {len(FALLOS)} fallos conocidos")
    print(f"  - Poda por regla del salto mínimo")
    print(f"  - Ajuste de iteraciones según dificultad")
    print("="*70)
    
    # Probar en N=90 y N=100 (fallos)
    for N in [90, 100]:
        print(f"\n  📊 N={N} (es fallo: {N in FALLOS})")
        
        mejores = []
        for i in range(10):
            E, s = buscar_inteligente(N, semilla=i*1234567, iters=10_000_000)
            mejores.append(E)
            print(f"    Run {i+1}: E={E}")
        
        print(f"    Mejor E: {min(mejores)}")
        print(f"    Promedio: {sum(mejores)/len(mejores):.0f}")
    
    print("\n" + "="*70)

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
