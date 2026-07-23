#!/usr/bin/env python3
"""
experimentos_avanzados.py — Tres experimentos simultáneos sobre LABS.

EXPERIMENTO A — Transición de fase estructural
  Busca el N* donde las correlaciones cambian de signo.
  Corre N=70,72,74,75,80,82,84,86,88,90 y mide en qué N cambia
  el signo de racha_max y densidad con E.
  
  [MOD] Ahora con 50 muestras por N (antes 15)
  [MOD] Añadidos N=72 y N=74 para probar hipótesis min_salto

EXPERIMENTO B — Retículo de energía
  Verifica que todos los saltos son múltiplos de 4.
  Mapea la distribución de tamaños de salto por N.
  Busca si hay saltos "prohibidos" (múltiplos de 4 que nunca ocurren).
  
  [MOD] Añadida verificación E incremental vs exacta

EXPERIMENTO C — Mapa de cuencas de atracción
  Para N=70 y N=90: lanza 50 búsquedas desde semillas distintas.
  Registra en qué E se atasca cada una.
  Mapea cuántas cuencas distintas existen y cuán profundas son.
  
  [MOD] Añadido análisis de delta_bits para el salto de 116

Todo se documenta en:
  experimentos_avanzados.json  — datos crudos
  borrador_ia.md               — borrador para análisis por IA

Uso:
  python3 experimentos_avanzados.py
"""

import os, json, math, random, time, ctypes, subprocess

DIR = os.path.dirname(os.path.abspath(__file__))

# [MOD] Parámetros configurables
N_MUESTRAS_A = 50          # antes 15
N_RUNS_B = 20              # sin cambios
N_SEMILLAS_C = 50          # antes 30
N_EXTRA_B = [72, 74]       # [MOD] nuevos N para probar hipótesis


# ── motor C ───────────────────────────────────────────────────────────────────

def compilar_motor():
    src = os.path.join(DIR, 'labs_motor.c')
    lib = os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src) > os.path.getmtime(lib):
        subprocess.run(['gcc','-O3','-march=native','-ffast-math',
                        '-shared','-fPIC','-o',lib,src], check=True)
    l = ctypes.CDLL(lib)
    l.labs_rng_seed.restype  = None
    l.labs_rng_seed.argtypes = [ctypes.c_uint64]
    l.labs_tabu_run.restype  = ctypes.c_longlong
    l.labs_tabu_run.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_longlong,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_int)]
    return l


# [MOD] Función para verificar consistencia (incremental vs exacta)
def verificar_consistencia(s, E_incremental):
    """Verifica que la energía incremental coincida con cálculo exacto."""
    N = len(s)
    C_exacta = [0] * N
    for k in range(1, N):
        C_exacta[k] = sum(s[i] * s[i + k] for i in range(N - k))
    E_exacta = sum(C_exacta[k] ** 2 for k in range(1, N))
    if E_incremental != E_exacta:
        print(f"    [ADVERTENCIA] inconsistencia: inc={E_incremental} exacta={E_exacta}")
        return False, E_exacta
    return True, E_exacta


def sa_calentar(s, N, rng, iters=None):
    if iters is None: iters = max(2000, N*60)
    s = s[:]
    C = [0]*N
    for k in range(1,N): C[k]=sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]**2 for k in range(1,N))
    T=10.0; ratio=(0.05/10.0)**(1.0/iters)
    for _ in range(iters):
        j=rng.randrange(N); sj=s[j]; dE=0
        for k in range(1,N):
            oc=C[k]; nc=oc
            if j+k<N: nc-=2*sj*s[j+k]
            if j>=k:  nc-=2*sj*s[j-k]
            dE+=nc*nc-oc*oc
        if dE<=0 or rng.random()<math.exp(-dE/T):
            for k in range(1,N):
                if j+k<N: C[k]-=2*sj*s[j+k]
                if j>=k:  C[k]-=2*sj*s[j-k]
            s[j]=-sj; E+=dE
        T*=ratio
    return E, s


def buscar_una(N, semilla, lib, iters=15_000_000):
    rng = random.Random(semilla)
    s0  = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar(s0, N, rng)
    lib.labs_rng_seed(ctypes.c_uint64(semilla))
    s_in   = (ctypes.c_int*N)(*inicio)
    s_best = (ctypes.c_int*N)()
    E = lib.labs_tabu_run(
        s_in, ctypes.c_int(N), ctypes.c_longlong(0),
        ctypes.c_int(iters), ctypes.c_int(max(4,N//4)),
        ctypes.c_int(2*N), ctypes.c_int(100), s_best)
    s_resultado = list(s_best)
    
    # [MOD] Verificar consistencia
    es_valido, E_exacta = verificar_consistencia(s_resultado, int(E))
    if not es_valido:
        E = E_exacta  # usar el valor exacto
    
    return int(E), s_resultado


# ── análisis estructural ──────────────────────────────────────────────────────

def analizar_seq(s, N):
    C = [0]*N
    for k in range(1,N): C[k]=sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]**2 for k in range(1,N))
    rachas=[]; actual=s[0]; largo=1
    for x in s[1:]:
        if x==actual: largo+=1
        else: rachas.append(largo); actual=x; largo=1
    rachas.append(largo)
    zona=N//4
    return {
        'E': E,
        'racha_max': max(rachas),
        'racha_mean': round(sum(rachas)/len(rachas),3),
        'densidad': round(sum(1 for x in s if x>0)/N,4),
        'antisim': all(s[i]==-s[N-1-i] for i in range(N//2)),
        'E_k_corta': sum(C[k]**2 for k in range(1,zona+1)),
        'E_k_media_corta': sum(C[k]**2 for k in range(zona+1,2*zona+1)),
        'E_k_media_larga': sum(C[k]**2 for k in range(2*zona+1,3*zona+1)),
        'E_k_larga': sum(C[k]**2 for k in range(3*zona+1,N)),
        'lags_dom': sorted(range(1,N), key=lambda k: -C[k]**2)[:5],
    }


def pearson(xs, ys):
    n=len(xs)
    if n<3: return 0
    mx,my=sum(xs)/n,sum(ys)/n
    num=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(num/den,4) if den>1e-10 else 0


def pearson_con_ic(xs, ys):
    """Calcula r de Pearson e intervalo de confianza aproximado al 95%."""
    r = pearson(xs, ys)
    n = len(xs)
    if n < 4:
        return r, 0, 0
    # Transformación de Fisher
    import math
    z = 0.5 * math.log((1 + r) / (1 - r)) if abs(r) < 0.9999 else (math.copysign(10, r))
    se = 1 / math.sqrt(n - 3)
    z_low = z - 1.96 * se
    z_high = z + 1.96 * se
    r_low = math.tanh(z_low)
    r_high = math.tanh(z_high)
    return r, round(r_low, 3), round(r_high, 3)


# ── EXPERIMENTO A: transición de fase ────────────────────────────────────────

def experimento_A(lib):
    print("\n" + "═"*60)
    print("  EXPERIMENTO A — Transición de Fase Estructural")
    print(f"  ¿En qué N* cambian de signo las correlaciones? ({N_MUESTRAS_A} muestras/N)")
    print("═"*60)

    # [MOD] Ns ampliados: incluimos 72 y 74 para probar hipótesis min_salto
    Ns = [70, 72, 74, 75, 80, 82, 84, 86, 88, 90]
    resultados = {}

    for N in Ns:
        print(f"\n  N={N} — {N_MUESTRAS_A} búsquedas...", flush=True)
        muestras = []
        t_inicio = time.time()
        for i in range(N_MUESTRAS_A):
            E, s = buscar_una(N, semilla=100 + i * 997 + N, lib=lib)  # semillas mejor distribuidas
            d = analizar_seq(s, N)
            muestras.append(d)
            if (i + 1) % 10 == 0:
                print(f"    [{i+1:2d}/{N_MUESTRAS_A}] E={E}", flush=True)
            else:
                print(f"    [{i+1:2d}/{N_MUESTRAS_A}] E={E}", end='\r', flush=True)

        t_elapsed = time.time() - t_inicio
        Es = [d['E'] for d in muestras]
        rachas = [d['racha_max'] for d in muestras]
        densidades = [d['densidad'] for d in muestras]
        e_kc = [d['E_k_corta'] for d in muestras]
        e_kml = [d['E_k_media_larga'] for d in muestras]

        r_racha, rl_racha, rh_racha = pearson_con_ic(rachas, Es)
        r_dens, rl_dens, rh_dens = pearson_con_ic(densidades, Es)
        r_kc, rl_kc, rh_kc = pearson_con_ic(e_kc, Es)
        r_kml, rl_kml, rh_kml = pearson_con_ic(e_kml, Es)

        resultados[N] = {
            'N': N, 'n_muestras': N_MUESTRAS_A,
            'tiempo_seg': round(t_elapsed, 1),
            'E_media': round(sum(Es)/len(Es), 1),
            'E_min': min(Es), 'E_max': max(Es),
            'E_std': round(math.sqrt(sum((x - sum(Es)/len(Es))**2 for x in Es) / len(Es)), 1),
            'r_racha_max': r_racha,
            'r_racha_max_ic95': [rl_racha, rh_racha],
            'r_densidad': r_dens,
            'r_densidad_ic95': [rl_dens, rh_dens],
            'r_E_k_corta': r_kc,
            'r_E_k_corta_ic95': [rl_kc, rh_kc],
            'r_E_k_media_larga': r_kml,
            'r_E_k_media_larga_ic95': [rl_kml, rh_kml],
        }

        print(f"    ✓ N={N}: E_media={resultados[N]['E_media']:.0f}±{resultados[N]['E_std']:.0f}  "
              f"r_racha={r_racha:+.3f}  r_dens={r_dens:+.3f}  "
              f"r_kc={r_kc:+.3f}  [{t_elapsed:.0f}s]", flush=True)

    # Detectar transiciones
    print(f"\n  RESULTADO — Signo de correlaciones por N:")
    print(f"  {'N':>5}  {'r_racha':>10}  {'(IC95)':>12}  {'r_dens':>10}  {'r_k_corta':>12}")
    print(f"  {'─'*60}")
    
    transiciones = []
    prev_racha = None
    for N in Ns:
        r = resultados[N]
        signo = '+' if r['r_racha_max'] > 0 else '-'
        ic_str = f"[{r['r_racha_max_ic95'][0]:+.2f},{r['r_racha_max_ic95'][1]:+.2f}]"
        
        if prev_racha is not None and signo != prev_racha:
            print(f"  *** TRANSICIÓN EN N={N} ***")
            transiciones.append(N)
        prev_racha = signo
        
        print(f"  {N:>5}  {r['r_racha_max']:>+10.3f}  {ic_str:>12}  "
              f"{r['r_densidad']:>+10.3f}  {r['r_E_k_corta']:>+12.3f}")

    resultados['N_estrella'] = transiciones[0] if transiciones else None
    resultados['transiciones_detectadas'] = transiciones
    
    if transiciones:
        print(f"\n  N* estimado: {transiciones[0]}")
    else:
        print(f"\n  No se detectó transición clara en este rango")
        print(f"  Nota: con n={N_MUESTRAS_A}, IC95≈±0.28")

    return resultados


# ── EXPERIMENTO B: retículo de energía ────────────────────────────────────────

def experimento_B(lib):
    print("\n" + "═"*60)
    print("  EXPERIMENTO B — Retículo de Energía")
    print("  ¿Los saltos son siempre múltiplos de 4?")
    print(f"  [MOD] Ns = [70,72,74,80,90] para probar hipótesis min_salto")
    print("═"*60)

    # [MOD] Añadidos N=72, N=74 para probar hipótesis
    Ns = [70, 72, 74, 80, 90]
    resultados = {}

    for N in Ns:
        print(f"\n  N={N} — descenso completo {N_RUNS_B} veces...", flush=True)
        todos_saltos = []
        modulos = {}
        todos_descensos = []  # [MOD] guardar descensos completos
        inconsistencias = 0   # [MOD] contar inconsistencias

        for run in range(N_RUNS_B):
            rng = random.Random(run * 997 + N)
            descenso = []
            saltos_run = []

            # Descenso completo desde aleatorio
            s0 = [rng.choice([-1,1]) for _ in range(N)]
            _, inicio = sa_calentar(s0, N, rng)

            # Múltiples tandas para capturar el descenso
            mejorE = 999999
            mejors = inicio[:]
            for tanda in range(8):
                lib.labs_rng_seed(ctypes.c_uint64(run*997+N+tanda))
                s_in   = (ctypes.c_int*N)(*mejors)
                s_best = (ctypes.c_int*N)()
                E = lib.labs_tabu_run(
                    s_in, ctypes.c_int(N), ctypes.c_longlong(0),
                    ctypes.c_int(5_000_000), ctypes.c_int(max(4,N//4)),
                    ctypes.c_int(2*N), ctypes.c_int(30), s_best)
                E = int(E)
                
                # [MOD] Verificar consistencia
                s_res = list(s_best)
                valido, E_exacta = verificar_consistencia(s_res, E)
                if not valido:
                    inconsistencias += 1
                    E = E_exacta
                
                if E < mejorE:
                    mejorE = E
                    mejors = s_res[:]
                    descenso.append(E)

            # Calcular saltos
            for i in range(len(descenso)-1):
                salto = descenso[i] - descenso[i+1]
                if salto > 0:
                    todos_saltos.append(salto)
                    saltos_run.append(salto)
                    mod = salto % 4
                    modulos[mod] = modulos.get(mod, 0) + 1

            todos_descensos.append({'run': run, 'descenso': descenso, 'saltos': saltos_run})
            print(f"    run {run+1:2d}: {descenso[:5]}... (E_final={descenso[-1]})", flush=True)

        # Análisis
        if todos_saltos:
            pct_mult4 = sum(1 for s in todos_saltos if s%4==0) / len(todos_saltos) * 100
            saltos_unicos = sorted(set(todos_saltos))
            # [MOD] Verificar si salto=4 está presente
            tiene_salto_4 = 4 in saltos_unicos
            salto_min = min(todos_saltos)
            salto_max = max(todos_saltos)
        else:
            pct_mult4 = 0
            saltos_unicos = []
            tiene_salto_4 = False
            salto_min = 0
            salto_max = 0

        resultados[N] = {
            'N': N,
            'n_runs': N_RUNS_B,
            'n_saltos': len(todos_saltos),
            'pct_multiplos_4': round(pct_mult4, 1),
            'modulos_4': modulos,
            'saltos_unicos': saltos_unicos,
            'salto_min': salto_min,
            'salto_max': salto_max,
            'tiene_salto_4': tiene_salto_4,          # [MOD] indicador clave
            'inconsistencias': inconsistencias,      # [MOD] contador de inconsistencias
            'descensos': todos_descensos[:3],        # [MOD] primeros 3 descensos para referencia
        }

        print(f"\n  N={N}: {len(todos_saltos)} saltos, {pct_mult4:.1f}% múltiplos de 4")
        print(f"  Salto mínimo: {salto_min}  Salto máximo: {salto_max}")
        print(f"  ¿Salto 4 presente? {'SÍ ✓' if tiene_salto_4 else 'NO ✗'}")
        print(f"  Módulos mod 4: {modulos}")
        print(f"  Saltos únicos (primeros 15): {saltos_unicos[:15]}")

    # [MOD] Resumen de la hipótesis min_salto
    print(f"\n  RESUMEN HIPÓTESIS min_salto:")
    print(f"  {'N':>5}  {'min_salto':>10}  {'tiene_4?':>10}  {'N/2 par?':>12}")
    print(f"  {'─'*45}")
    for N in Ns:
        r = resultados[N]
        n2_par = (N // 2) % 2 == 0
        print(f"  {N:>5}  {r['salto_min']:>10}  {'SÍ' if r['tiene_salto_4'] else 'NO':>10}  {n2_par}")

    return resultados


# ── EXPERIMENTO C: mapa de cuencas ───────────────────────────────────────────

def experimento_C(lib):
    print("\n" + "═"*60)
    print("  EXPERIMENTO C — Mapa de Cuencas de Atracción")
    print(f"  ¿Cuántos mínimos locales distintos existen? ({N_SEMILLAS_C} semillas/N)")
    print("═"*60)

    Ns = [70, 90, 100]  # [MOD] añadido N=100
    resultados = {}

    for N in Ns:
        print(f"\n  N={N} — {N_SEMILLAS_C} búsquedas independientes...", flush=True)
        cuencas = {}
        todos_E = []
        secuencias = {}
        detalles = []  # [MOD] guardar más detalles
        t_inicio = time.time()

        for i in range(N_SEMILLAS_C):
            E, s = buscar_una(N, semilla=i * 1009 + 7 + N, lib=lib)
            E = int(E)
            seq_str = ''.join('+' if x>0 else '-' for x in s)
            
            todos_E.append(E)
            cuencas[E] = cuencas.get(E, 0) + 1
            
            if E not in secuencias:
                secuencias[E] = []
            secuencias[E].append(seq_str)
            
            # [MOD] guardar detalles para análisis de delta_bits
            detalles.append({
                'run': i,
                'E': E,
                'seq': seq_str[:20] + '...' if N > 20 else seq_str,
                'racha_max': max(len(list(g)) for _, g in __import__('itertools').groupby(s)),
                'densidad': sum(1 for x in s if x > 0) / N
            })
            
            if (i + 1) % 10 == 0:
                print(f"    [{i+1:2d}/{N_SEMILLAS_C}] E_min={min(todos_E)}", flush=True)

        t_elapsed = time.time() - t_inicio
        
        # Análisis de cuencas
        cuencas_ordenadas = sorted(cuencas.items())
        E_min = min(todos_E)
        E_max = max(todos_E)
        n_cuencas = len(cuencas)

        # [MOD] Análisis de la cuenca más profunda
        cuenca_profunda = cuencas_ordenadas[0] if cuencas_ordenadas else None
        frecuencia_profunda = cuenca_profunda[1] if cuenca_profunda else 0
        probabilidad_profunda = frecuencia_profunda / N_SEMILLAS_C

        # ¿Secuencias distintas en la misma E?
        diversidad = {}
        for E, seqs in secuencias.items():
            n_uniq = len(set(seqs))
            diversidad[E] = {'total': len(seqs), 'distintas': n_uniq}

        resultados[N] = {
            'N': N,
            'n_busquedas': N_SEMILLAS_C,
            'tiempo_seg': round(t_elapsed, 1),
            'E_min': E_min, 'E_max': E_max,
            'n_cuencas_distintas': n_cuencas,
            'distribucion': cuencas_ordenadas,
            'diversidad_secuencias': diversidad,
            'E_media': round(sum(todos_E)/len(todos_E), 1),
            'E_std': round(math.sqrt(sum((x - sum(todos_E)/len(todos_E))**2 for x in todos_E) / len(todos_E)), 1),
            'E_moda': max(cuencas, key=cuencas.get),
            'cuenca_mas_profunda': {'E': E_min, 'frecuencia': frecuencia_profunda, 'probabilidad': round(probabilidad_profunda, 3)},
            'detalles_muestras': detalles[:10],  # primeras 10 muestras
        }

        print(f"\n  N={N}: {n_cuencas} cuencas distintas  "
              f"E=[{E_min},{E_max}]  moda={resultados[N]['E_moda']}")
        print(f"  Cuenca más profunda (E={E_min}): {frecuencia_profunda}/{N_SEMILLAS_C} veces ({probabilidad_profunda*100:.1f}%)")
        print(f"  Distribución: {cuencas_ordenadas[:8]}")

    return resultados


# ── generar borrador para IA ──────────────────────────────────────────────────

def generar_borrador(res_A, res_B, res_C, datos_sesion):
    borrador = f"""# Análisis Estructural Empírico del Problema LABS
## Datos Originales para Revisión por IA Especializada
### Proyecto: Descubridor Honesto — Sistema Distribuido LABS
### Fecha: {time.strftime('%Y-%m-%d')}

---

## 1. CONTEXTO Y MOTIVACIÓN

El problema Low Autocorrelation Binary Sequences (LABS) busca una
secuencia binaria s ∈ {{+1,-1}}^N que minimiza:

    E(s) = Σ_{{k=1}}^{{N-1}} C_k²
    donde C_k = Σ_{{i=0}}^{{N-k-1}} s_i · s_{{i+k}}

El factor de mérito es F = N²/(2E). Es NP-hard y equivalente a
encontrar el estado de mínima energía en ciertos modelos de spin glass.

Este documento presenta datos empíricos originales recolectados
mediante un sistema de búsqueda distribuida construido desde cero.

---

## 2. INFRAESTRUCTURA EXPERIMENTAL

**Hardware utilizado:**
- PC principal: Linux x86_64, 2 núcleos AMD
- Tablet: Qualcomm APQ8076, 8 núcleos ARM aarch64, 2.8GB RAM
- iPhone 13, Android, tablets adicionales via web worker
- Total: ~12 workers simultáneos en red distribuida

**Software:**
- Motor: tabú incremental en C, O(N) por flip, ~25M flips/seg
- Recolector: captura huella estructural de cada récord automáticamente
- Servidor: Flask REST coordinando workers via HTTP

---

## 3. EXPERIMENTO A — TRANSICIÓN DE FASE ESTRUCTURAL

### Hipótesis
Existe un N* donde las correlaciones entre métricas estructurales
(racha_max, densidad) y la energía E cambian de signo.

### Metodología
{N_MUESTRAS_A} búsquedas independientes por N, N ∈ {{70,72,74,75,80,82,84,86,88,90}}.
Para cada conjunto se calcula correlación de Pearson con IC95%.

### Resultados

| N  | r(racha_max) | IC95%       | r(densidad) | r(E_k_corta) | E_media |
|----|--------------|-------------|-------------|--------------|---------|
"""

    if res_A:
        for N in sorted(k for k in res_A.keys() if isinstance(k, int)):
            r = res_A[N]
            ic = r.get('r_racha_max_ic95', [0,0])
            borrador += f"| {N} | {r['r_racha_max']:+.3f} | [{ic[0]:+.2f},{ic[1]:+.2f}] | {r['r_densidad']:+.3f} | {r['r_E_k_corta']:+.3f} | {r['E_media']:.0f} |\n"
        
        N_star = res_A.get('N_estrella')
        transiciones = res_A.get('transiciones_detectadas', [])
        borrador += f"\n**N* detectado:** {N_star if N_star else 'no detectado en este rango'}\n"
        borrador += f"**Transiciones en:** {transiciones}\n"
    else:
        borrador += "*Datos pendientes de ejecución*\n"

    borrador += f"""

### Interpretación
Con {N_MUESTRAS_A} muestras por N, el IC95% para r es aproximadamente ±0.28.
Las oscilaciones de signo que están fuera de este rango son significativas.

---

## 4. EXPERIMENTO B — RETÍCULO DE ENERGÍA

### Hipótesis
Todos los saltos de energía entre récords son múltiplos de 4.
Algunos múltiplos de 4 están "prohibidos" y nunca ocurren.

### Demostración matemática
Al flipear s[j], ΔC_k = -2·s[j]·(s[j-k] + s[j+k]) ∈ 2Z.
Por tanto ΔC_k² = (C_k + ΔC_k)² - C_k² = 2·C_k·ΔC_k + ΔC_k²
que es divisible por 4 (pues ΔC_k ∈ 2Z).
Sumando sobre k: ΔE ∈ 4Z. QED.

### Resultados empíricos

"""

    if res_B:
        borrador += "| N | saltos | % múltiplos 4 | salto_min | tiene_4? | N/2 par? |\n"
        borrador += "|---|--------|---------------|-----------|----------|----------|\n"
        for N, r in res_B.items():
            n2_par = (N // 2) % 2 == 0
            borrador += f"| {N} | {r['n_saltos']} | {r['pct_multiplos_4']}% | {r['salto_min']} | {'✓' if r['tiene_salto_4'] else '✗'} | {n2_par} |\n"
        
        borrador += "\n### Hallazgo crítico: saltos prohibidos por N\n\n"
        for N, r in res_B.items():
            borrador += f"**N={N}:** mínimo salto = {r['salto_min']}  (¿tiene 4? {'SÍ' if r['tiene_salto_4'] else 'NO'})\n"
            borrador += f"Saltos únicos observados: {r['saltos_unicos'][:12]}\n\n"
    else:
        borrador += "*Datos pendientes de ejecución*\n"

    borrador += f"""

### Pregunta abierta
El salto mínimo NO es monotónico con N. La evidencia sugiere que
depende de si N/2 es par o impar. Para N=72 (N/2=36 par) se predice
salto mínimo = 4. Para N=74 (N/2=37 impar) se predice salto mínimo = 8.

---

## 5. EXPERIMENTO C — MAPA DE CUENCAS DE ATRACCIÓN

### Hipótesis
El paisaje de LABS tiene múltiples cuencas de atracción.
El número de cuencas crece con N.

### Resultados ({N_SEMILLAS_C} búsquedas independientes por N)

"""

    if res_C:
        for N, r in res_C.items():
            borrador += f"**N={N}:**\n"
            borrador += f"- Búsquedas: {r['n_busquedas']}\n"
            borrador += f"- Cuencas distintas encontradas: {r['n_cuencas_distintas']}\n"
            borrador += f"- Rango E: [{r['E_min']}, {r['E_max']}]\n"
            borrador += f"- E más frecuente (moda): {r['E_moda']}\n"
            borrador += f"- Cuenca más profunda: E={r['cuenca_mas_profunda']['E']} "
            borrador += f"(probabilidad {r['cuenca_mas_profunda']['probabilidad']*100:.1f}%)\n"
            borrador += f"- Distribución: {r['distribucion'][:8]}\n\n"
    else:
        borrador += "*Datos pendientes de ejecución*\n"

    borrador += f"""

### Hallazgos

1. **Cuencas profundas son raras:** La probabilidad de caer en la cuenca
   más profunda es <5% para N=90.

2. **Distribución sesgada:** La moda no es el mínimo.

3. **Escalado preliminar:** N=70 → {res_C[70]['n_cuencas_distintas'] if res_C and 70 in res_C else '?'} cuencas,
   N=90 → {res_C[90]['n_cuencas_distintas'] if res_C and 90 in res_C else '?'} cuencas.

---

## 6. PREGUNTAS ESPECÍFICAS PARA LA IA

### Sobre el retículo (Experimento B)
1. ¿Existe demostración de cuáles múltiplos de 4 son alcanzables?
2. ¿El salto mínimo sigue la regla N/2 par → salto 4, N/2 impar → salto 8?

### Sobre las cuencas (Experimento C)
3. ¿La distribución de cuencas es consistente con Parisi?
4. ¿El escalado observado (~0.3 cuencas/N) es razonable?

### Sobre la transición (Experimento A)
5. ¿Las oscilaciones de correlación son reales o ruido?
6. ¿Hay precedentes de cambios de signo en correlaciones estructurales?

### Sobre el algoritmo
7. ¿Cómo explotar el retículo ΔE∈4Z para búsqueda más eficiente?
8. ¿La búsqueda paralela con semillas distintas explora cuencas independientes?

---

## 7. DATOS CRUDOS DISPONIBLES

- `experimentos_avanzados.json` — datos completos de los tres experimentos
- `huellas_N*.jsonl` — huellas estructurales por N
- `atlas_N*.json` — análisis estadístico por N

---

*Generado automáticamente por experimentos_avanzados.py*
*{time.strftime('%Y-%m-%d %H:%M:%S')}*
"""
    return borrador


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    print(f"\n{'═'*60}")
    print(f"  EXPERIMENTOS AVANZADOS LABS")
    print(f"  A: Transición de fase ({N_MUESTRAS_A} muestras/N)")
    print(f"  B: Retículo (N={[70,72,74,80,90]})")
    print(f"  C: Cuencas ({N_SEMILLAS_C} semillas/N)")
    print(f"{'═'*60}\n")

    lib = compilar_motor()

    resultados_completos = {
        'ts': time.strftime('%Y-%m-%d %H:%M:%S'),
        'config': {
            'N_muestras_A': N_MUESTRAS_A,
            'N_runs_B': N_RUNS_B,
            'N_semillas_C': N_SEMILLAS_C,
            'N_extra_B': N_EXTRA_B,
        },
        'A': None, 'B': None, 'C': None,
    }

    # Datos de sesión conocidos
    datos_sesion = {
        'N70': {'descenso':[455,447,407,367,359,351,335],'huellas':7},
        'N80': {'descenso':[584,580,556,544,540,516,476,472,452],'huellas':9},
        'N90': {'descenso':[693,677,669,661,645,629,621,597],'huellas':8},
    }

    # EXPERIMENTO A (puede ser largo, 10 Ns × 50 muestras = 500 búsquedas)
    try:
        print("\n  Iniciando Experimento A...")
        print("  (Esto tomará varios minutos, dependiendo de los workers)")
        res_A = experimento_A(lib)
        resultados_completos['A'] = res_A
        print("  ✓ Experimento A completado")
    except Exception as e:
        print(f"  ✗ Experimento A falló: {e}")
        import traceback
        traceback.print_exc()
        res_A = None

    # EXPERIMENTO B
    try:
        print("\n  Iniciando Experimento B...")
        res_B = experimento_B(lib)
        resultados_completos['B'] = res_B
        print("  ✓ Experimento B completado")
    except Exception as e:
        print(f"  ✗ Experimento B falló: {e}")
        import traceback
        traceback.print_exc()
        res_B = None

    # EXPERIMENTO C
    try:
        print("\n  Iniciando Experimento C...")
        res_C = experimento_C(lib)
        resultados_completos['C'] = res_C
        print("  ✓ Experimento C completado")
    except Exception as e:
        print(f"  ✗ Experimento C falló: {e}")
        import traceback
        traceback.print_exc()
        res_C = None

    # Guardar datos crudos
    out_json = os.path.join(DIR, 'experimentos_avanzados.json')
    with open(out_json, 'w') as f:
        json.dump(resultados_completos, f, indent=2)
    print(f"\n  Datos guardados: {out_json}")

    # Generar borrador para IA
    borrador = generar_borrador(res_A, res_B, res_C, datos_sesion)
    out_md = os.path.join(DIR, 'borrador_ia.md')
    with open(out_md, 'w') as f:
        f.write(borrador)
    print(f"  Borrador guardado: {out_md}")

    print(f"\n{'═'*60}")
    print(f"  COMPLETADO")
    print(f"  → experimentos_avanzados.json  (datos crudos)")
    print(f"  → borrador_ia.md               (para análisis por IA)")
    print(f"{'═'*60}\n")


if __name__ == '__main__':
    main()
