#!/usr/bin/env python3
"""
CONTINUAR ESCALERA DEFINITIVA — Reanuda desde el último N completado
"""

import os, sys, json, time, ctypes, random, math, subprocess

DIR = os.path.dirname(os.path.abspath(__file__))

# === Descubrimientos ===
FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

def min_salto(N):
    return 8 if N % 4 == 2 else 4

def es_fallo(N):
    return N in FALLOS

def es_transicion(N):
    return N >= 183

def factores(n):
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
    print(f"\n  BUSCANDO N={N} (FALLO={N in FALLOS}) OPT={OPT} timeout={timeout_min}min")
    
    mejorE = 999999
    mejors = None
    t_ultimo = time.time()
    t_inicio = time.time()
    tandas = 0
    
    while True:
        if mejors and rng.random() < 0.4:
            inicio = mejors[:]
            k = rng.randint(N//4, N//3)
            for p in rng.sample(range(N), k):
                inicio[p] *= -1
        else:
            s0 = [rng.choice([-1,1]) for _ in range(N)]
            # SA simple
            s = s0[:]
            C = [0]*N
            for k in range(1,N): C[k] = sum(s[i]*s[i+k] for i in range(N-k))
            E = sum(C[k]**2 for k in range(1,N))
            T, ratio = 10.0, (0.05/10.0)**(1.0/max(1, N*60))
            for _ in range(max(2000, N*60)):
                j = rng.randrange(N); sj = s[j]; dE = 0
                for k in range(1,N):
                    oc, nc = C[k], C[k]
                    if j+k < N: nc -= 2*sj*s[j+k]
                    if j >= k: nc -= 2*sj*s[j-k]
                    dE += nc*nc - oc*oc
                if N % 4 == 2 and dE == 4:
                    continue
                if dE <= 0 or rng.random() < math.exp(-dE/T):
                    for k in range(1,N):
                        if j+k < N: C[k] -= 2*sj*s[j+k]
                        if j >= k: C[k] -= 2*sj*s[j-k]
                    s[j], E = -sj, E + dE
                T *= ratio
            inicio = s
        
        lib.labs_rng_seed(ctypes.c_uint64(rng.randint(1, 2**63)))
        s_in = (ctypes.c_int*N)(*inicio)
        s_best = (ctypes.c_int*N)()
        E = lib.labs_tabu_run(s_in, N, OPT, 30_000_000, max(4,N//4), 2*N, 200, s_best)
        tandas += 1
        
        if E < mejorE:
            mejorE = E
            mejors = list(s_best)
            t_ultimo = time.time()
            F = N*N/(2.0*mejorE)
            elapsed = int(time.time()-t_inicio)
            print(f"    ★ E={mejorE} F={F:.4f} [{elapsed//60:02d}:{elapsed%60:02d}]")
            
            # Guardar
            with open(f'mejor_N{N}.json', 'w') as f:
                json.dump({'N':N,'E':mejorE,'F':F,'seq':''.join('+' if x>0 else '-' for x in mejors),'ts':time.strftime('%Y-%m-%d %H:%M:%S')}, f, indent=2)
            
            if mejorE <= OPT:
                print("    ¡ÓPTIMO ALCANZADO!")
                break
        
        if (time.time() - t_ultimo) / 60 >= timeout_min:
            print(f"    Timeout {timeout_min}min")
            break
    
    return mejorE

def main():
    print("\n" + "="*70)
    print("  CONTINUAR ESCALERA DEFINITIVA")
    print("  Reanuda desde el último N completado")
    print("="*70)
    
    lib = compilar_motor()
    rng = random.Random(42)
    
    # Detectar último N completado
    ultimo = 182
    for N in range(183, 200):
        if os.path.exists(f'mejor_N{N}.json'):
            ultimo = N
            with open(f'mejor_N{N}.json') as f:
                data = json.load(f)
                print(f"  N={N} ya completado: E={data['E']}")
    
    print(f"\n  Último N completado: {ultimo}")
    print(f"  Continuando desde N={ultimo+1}\n")
    
    for N in range(ultimo+1, 200):
        # Configurar timeout según descubrimientos
        if N in FALLOS:
            timeout = 20
        elif es_transicion(N):
            timeout = 15
        else:
            timeout = 10
        
        OPT = int(N**2 / 11) if N in FALLOS else int(N**2 / 12)
        
        E = buscar_N(N, OPT, timeout, lib, rng)
        print(f"  N={N} completado: E={E}\n")
        time.sleep(2)

if __name__ == '__main__':
    main()
