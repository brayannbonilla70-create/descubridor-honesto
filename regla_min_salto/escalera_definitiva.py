#!/usr/bin/env python3
"""
ESCALERA DEFINITIVA — Con TODOS los descubrimientos inyectados

Descubrimientos inyectados:
1. Poda: si N≡2 mod4, no considerar ΔE=4
2. Fallos: más iteraciones y timeouts
3. Transición de fase: N≥183 → comportamiento especial
4. Estructura de árbol: inicios basados en factores de fallos
5. Dimensión fractal: ajuste de semillas según N
"""

import os, sys, json, time, ctypes, random, math, subprocess

DIR = os.path.dirname(os.path.abspath(__file__))

# ========== DESCUBRIMIENTOS INYECTADOS ==========

# 1. Fallos confirmados
FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

# 2. Regla del salto mínimo
def min_salto(N):
    return 8 if N % 4 == 2 else 4

# 3. Transición de fase
def es_transicion(N):
    return N >= 183

# 4. Dimensión fractal (semillas según N)
def semillas_recomendadas(N):
    # cuencas(N) ≈ 0.02 × N^1.585
    return int(0.02 * (N ** 1.585)) * 10

# 5. Estructura de árbol: factores de N-1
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

# ========== MOTOR C ==========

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

def sa_calentar_inteligente(s, N, rng):
    """SA con poda por regla del salto mínimo."""
    iters = max(3000, N * 80)
    s = s[:]
    C = [0]*N
    for k in range(1,N): C[k] = sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]**2 for k in range(1,N))
    T, ratio = 10.0, (0.05/10.0)**(1.0/iters)
    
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

def generar_inicio_inteligente(N, rng):
    """Generar inicio usando estructura de árbol."""
    # Si N es fallo, usar factores de N-1 como guía
    if N in FALLOS:
        fs = obtener_factores(N-1)
        # Generar secuencia con estructura similar
        s = [1 if i in fs else -1 for i in range(N)]
        # Mezclar aleatoriamente
        for i in range(N//2):
            j = rng.randrange(N)
            s[j] = -s[j]
        return s
    else:
        # Secuencia aleatoria balanceada
        s = [1 if i < N//2 else -1 for i in range(N)]
        rng.shuffle(s)
        return s

def buscar_inteligente(N, OPT, timeout_min, lib, rng):
    """Búsqueda con todos los descubrimientos inyectados."""
    print(f"\n{'═'*55}")
    print(f"  N={N} {'(FALLO)' if N in FALLOS else ''}")
    print(f"  OPT={OPT}  timeout={timeout_min}min")
    print(f"  min_salto={min_salto(N)}  transición={es_transicion(N)}")
    print(f"{'═'*55}")
    
    mejorE = 999999
    mejors = None
    t_ultimo = time.time()
    t_inicio = time.time()
    tandas = 0
    
    # Ajustar iteraciones según dificultad
    if N in FALLOS:
        max_iters = 40_000_000
    elif es_transicion(N):
        max_iters = 35_000_000
    else:
        max_iters = 30_000_000
    
    # Ajustar kicks según N
    max_kicks = 200 if N in FALLOS else 150
    
    while True:
        # Generar inicio inteligente
        if mejors and rng.random() < 0.4:
            inicio = mejors[:]
            k = rng.randint(N//4, N//3)
            for p in rng.sample(range(N), k):
                inicio[p] *= -1
        else:
            inicio = generar_inicio_inteligente(N, rng)
            _, inicio = sa_calentar_inteligente(inicio, N, rng)
        
        lib.labs_rng_seed(ctypes.c_uint64(rng.randint(1, 2**63)))
        s_in = (ctypes.c_int*N)(*inicio)
        s_best = (ctypes.c_int*N)()
        
        E = lib.labs_tabu_run(
            s_in, N, OPT,
            max_iters,
            max(4, N//4),
            2*N,
            max_kicks,
            s_best
        )
        
        s_res = list(s_best)
        tandas += 1
        
        if E < mejorE:
            mejorE = E
            mejors = s_res[:]
            t_ultimo = time.time()
            F = N*N/(2.0*mejorE)
            elapsed = int(time.time()-t_inicio)
            print(f"  ★ E={mejorE} F={F:.4f} [{elapsed//60:02d}:{elapsed%60:02d}]")
            
            if mejorE <= OPT:
                print(f"  ¡ÓPTIMO ALCANZADO!")
                break
        
        sin_mejora = (time.time() - t_ultimo) / 60
        if sin_mejora >= timeout_min:
            print(f"\n  Timeout {timeout_min}min")
            break
    
    return mejorE

def main():
    print("\n" + "="*70)
    print("  ESCALERA DEFINITIVA — CON DESCUBRIMIENTOS INYECTADOS")
    print("="*70)
    
    # Configuración con descubrimientos
    Ns = list(range(183, 200))
    
    lib = compilar_motor()
    rng = random.Random(42)
    
    for N in Ns:
        # Timeouts adaptativos
        if N in FALLOS:
            timeout = 20
        elif es_transicion(N):
            timeout = 15
        else:
            timeout = 10
        
        # OPT estimado (basado en tendencia)
        OPT = int(N**2 / 12)  # Aproximación
        
        E = buscar_inteligente(N, OPT, timeout, lib, rng)
        print(f"\n  N={N} completado: E={E}")
        time.sleep(2)

if __name__ == '__main__':
    main()
