#!/usr/bin/env python3
"""
EXPERIMENTO EXTREMO: Mapa de cuencas para N=70,80,90,100,110,120
200 semillas por N, en paralelo con todos los recursos.
"""

import os, sys, json, random, time, math, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool, cpu_count
from collections import Counter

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
    if iters is None: iters = max(3000, N*100)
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

def buscar_cuenca(args):
    N, semilla = args
    rng = random.Random(semilla)
    lib = compilar_motor()
    
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar(s0, N, rng, iters=max(4000, N*120))
    
    lib.labs_rng_seed(ctypes.c_uint64(semilla))
    s_in = (ctypes.c_int*N)(*inicio)
    s_best = (ctypes.c_int*N)()
    
    E = lib.labs_tabu_run(
        s_in, N, 0,
        40_000_000,           # 40M iteraciones para asegurar convergencia
        max(4, N//4),
        2*N,
        200,                   # más kicks
        s_best
    )
    
    return int(E)

def main():
    print("\n" + "="*70)
    print("  EXPERIMENTO EXTREMO — MAPA DE CUENCAS")
    print("  N=70, 80, 90, 100, 110, 120 | 200 semillas cada uno")
    print("="*70)
    
    Ns = [70, 80, 90, 100, 110, 120]
    N_SEMILLAS = 200
    
    resultados_globales = {}
    
    for N in Ns:
        print(f"\n  📊 N={N} — {N_SEMILLAS} búsquedas...")
        t_inicio = time.time()
        
        semillas = [N * 1000000 + i * 1234567 for i in range(N_SEMILLAS)]
        
        with Pool(processes=min(cpu_count(), 12)) as pool:
            resultados = pool.map(buscar_cuenca, [(N, s) for s in semillas])
        
        t_elapsed = time.time() - t_inicio
        
        frecuencias = Counter(resultados)
        E_min = min(resultados)
        E_max = max(resultados)
        n_cuencas = len(frecuencias)
        prob_min = frecuencias[E_min] / N_SEMILLAS * 100
        
        # Ordenar por frecuencia descendente
        distribucion_frec = sorted(frecuencias.items(), key=lambda x: -x[1])
        # Ordenar por energía
        distribucion_energia = sorted(frecuencias.items())
        
        # Estadísticas adicionales
        media = sum(resultados) / N_SEMILLAS
        desviacion = math.sqrt(sum((e - media)**2 for e in resultados) / N_SEMILLAS)
        
        # Coeficiente de Zipf (si la distribución sigue ley de potencia)
        frec_ordenadas = [freq for _, freq in distribucion_frec[:10]]
        zipf_ratio = frec_ordenadas[0] / frec_ordenadas[1] if len(frec_ordenadas) > 1 else 0
        
        resultados_globales[N] = {
            'N': N,
            'semillas': N_SEMILLAS,
            'tiempo_seg': round(t_elapsed, 1),
            'E_min': E_min,
            'E_max': E_max,
            'E_media': round(media, 1),
            'E_std': round(desviacion, 1),
            'rango': E_max - E_min,
            'n_cuencas': n_cuencas,
            'probabilidad_cuenca_profunda_pct': round(prob_min, 2),
            'zipf_ratio_top2': round(zipf_ratio, 2),
            'cuenca_mas_frecuente': distribucion_frec[0][0] if distribucion_frec else None,
            'frecuencia_cuenca_mas_frecuente_pct': round(distribucion_frec[0][1] / N_SEMILLAS * 100, 1) if distribucion_frec else 0,
            'distribucion_completa': distribucion_energia,
            'top_10_frecuencias': distribucion_frec[:10],
            'todos_E': resultados[:50]  # solo primeras 50 para no abusar
        }
        
        print(f"\n  ✅ N={N} completado en {t_elapsed/60:.1f} min")
        print(f"     Cuencas: {n_cuencas}  |  Rango: [{E_min}, {E_max}]")
        print(f"     Mínimo: E={E_min} ({prob_min:.1f}%)  |  Moda: E={resultados_globales[N]['cuenca_mas_frecuente']} ({resultados_globales[N]['frecuencia_cuenca_mas_frecuente_pct']:.1f}%)")
        
        # Guardar parcialmente
        with open(f'cuencas_N{N}_extremo.json', 'w') as f:
            json.dump(resultados_globales[N], f, indent=2)
        print(f"     Guardado: cuencas_N{N}_extremo.json")
    
    # Resumen final
    print("\n" + "="*70)
    print("  RESUMEN GLOBAL — ESCALADO DE CUENCAS")
    print("="*70)
    print(f"{'N':>5}  {'Cuencas':>8}  {'E_min':>7}  {'E_max':>7}  {'Rango':>7}  {'Prob_min':>9}  {'Zipf':>6}")
    print("-"*70)
    for N in Ns:
        r = resultados_globales[N]
        print(f"{N:>5}  {r['n_cuencas']:>8}  {r['E_min']:>7}  {r['E_max']:>7}  {r['rango']:>7}  {r['probabilidad_cuenca_profunda_pct']:>8.2f}%  {r['zipf_ratio_top2']:>6.2f}")
    
    # Ley de escalado
    print("\n" + "="*70)
    print("  LEY DE ESCALADO")
    print("="*70)
    
    # Extraer N y cuencas
    Ns_list = [r['N'] for r in resultados_globales.values()]
    cuencas_list = [r['n_cuencas'] for r in resultados_globales.values()]
    
    # Regresión lineal simple
    n = len(Ns_list)
    sum_N = sum(Ns_list)
    sum_C = sum(cuencas_list)
    sum_N2 = sum(N**2 for N in Ns_list)
    sum_NC = sum(Ns_list[i] * cuencas_list[i] for i in range(n))
    
    pendiente = (n * sum_NC - sum_N * sum_C) / (n * sum_N2 - sum_N**2)
    intercepto = (sum_C - pendiente * sum_N) / n
    
    print(f"\n  📐 cuencas(N) = {pendiente:.3f} × N + {intercepto:.1f}")
    print(f"\n  Predicciones:")
    for N in [130, 140, 150]:
        pred = pendiente * N + intercepto
        print(f"    N={N}: ~{int(pred)} cuencas")
    
    with open('resumen_cuencas_extremo.json', 'w') as f:
        json.dump(resultados_globales, f, indent=2)
    print("\n  Resumen global guardado: resumen_cuencas_extremo.json")

if __name__ == '__main__':
    mp.set_start_method('fork')
    main()
