#!/usr/bin/env python3
"""
escalera_avanzada.py — Escalera con tres objetivos simultáneos:

1. BUSCAR mejores E para N=70→120
2. MAPEAR la regla de min_salto para N=84,86,88,92,94,96,98,100,104
   (rellenar los huecos para encontrar el patrón real)
3. DOCUMENTAR huellas estructurales completas

La hipótesis N/2 par/impar fue REFUTADA por N=100.
Hipótesis nueva a verificar: ¿es N mod 8 la regla?
  N mod 8 = 0 → min_salto = 4?
  N mod 8 = 4 → ambiguo (N=76→4, N=100→8)

Uso:
  python3 escalera_avanzada.py [servidor_url]
  python3 escalera_avanzada.py http://192.168.1.206:5000
"""

import sys, os, json, time, ctypes, random, math, subprocess

DIR    = os.path.dirname(os.path.abspath(__file__))
SERVER = sys.argv[1] if len(sys.argv) > 1 else None

# ── Escalera principal (búsqueda de mejores E) ────────────────────────────────
ESCALERA = [
    {'N': 70,  'OPT': 295,  'timeout': 10},
    {'N': 80,  'OPT': 380,  'timeout': 15},
    {'N': 90,  'OPT': 500,  'timeout': 20},
    {'N': 100, 'OPT': 620,  'timeout': 25},
    {'N': 110, 'OPT': 950,  'timeout': 30},
    {'N': 120, 'OPT': 1100, 'timeout': 35},
]

# ── Ns para mapear la regla de min_salto ─────────────────────────────────────
# Solo los que faltan para completar el patrón entre N=80 y N=100
NS_REGLA = [84, 86, 88, 92, 94, 96, 98, 104, 108, 112, 116]


def compilar_motor():
    src = os.path.join(DIR, 'labs_motor.c')
    lib = os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src) > os.path.getmtime(lib):
        print("  Compilando...", flush=True)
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


def calcular_huella(s, N):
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
        'N':N,'E':E,'F':round(N*N/(2.0*E),4),
        'seq':''.join('+' if x>0 else '-' for x in s),
        'ts':time.strftime('%Y-%m-%d %H:%M:%S'),
        'racha_max':max(rachas),'racha_mean':round(sum(rachas)/len(rachas),3),
        'densidad':round(sum(1 for x in s if x>0)/N,4),
        'antisim':all(s[i]==-s[N-1-i] for i in range(N//2)),
        'lags_dom':sorted(range(1,N),key=lambda k:-C[k]**2)[:5],
        'E_zonas':{
            'k_corta':      sum(C[k]**2 for k in range(1,zona+1)),
            'k_media_corta':sum(C[k]**2 for k in range(zona+1,2*zona+1)),
            'k_media_larga':sum(C[k]**2 for k in range(2*zona+1,3*zona+1)),
            'k_larga':      sum(C[k]**2 for k in range(3*zona+1,N)),
        },
        'C_primeras':{f'C_{k}':C[k] for k in range(1,11)},
    }


def guardar_huella(h, N):
    path = os.path.join(DIR, f'huellas_N{N}.jsonl')
    with open(path,'a') as f: f.write(json.dumps(h)+'\n')


def guardar_mejor(N, E, s):
    data = {'N':N,'E':E,'F':round(N*N/(2.0*E),6),
            'seq':''.join('+' if x>0 else '-' for x in s),
            'ts':time.strftime('%Y-%m-%d %H:%M:%S')}
    path = os.path.join(DIR, f'mejor_N{N}.json')
    with open(path+'.tmp','w') as f: json.dump(data,f,indent=2)
    os.replace(path+'.tmp', path)
    if SERVER:
        try:
            import requests
            requests.post(f"{SERVER}/reportar", json={
                'E':E,'seq':data['seq'],'worker_id':'PC-escalera-avanzada',
                'tandas':0,'cpu_pct':95,'dispositivo':'PC-local',
                'estrategia':'escalera-avanzada'
            }, timeout=3)
        except: pass


# ── PARTE 1: Escalera de búsqueda ────────────────────────────────────────────

def buscar_N(N, OPT, timeout_min, lib, rng):
    print(f"\n{'═'*55}")
    print(f"  BUSCANDO N={N}  OPT={OPT}  timeout={timeout_min}min")
    print(f"{'═'*55}")

    # Limpiar para descenso desde cero
    for path in [f'mejor_N{N}.json', f'huellas_N{N}.jsonl']:
        full = os.path.join(DIR, path)
        if os.path.exists(full): os.remove(full)

    mejorE = 999999; mejors = None
    n_huellas = 0; t_ultimo = time.time()
    t_inicio  = time.time(); tandas = 0
    s_previo  = None
    tenures   = [max(4,N//8),max(4,N//6),max(4,N//4),max(4,N//3)]

    print(f"  Buscando...\n")
    while True:
        if mejors and rng.random() < 0.4:
            inicio = mejors[:]
            k = min(rng.randint(N//4,N//3), N-1)
            for p in rng.sample(range(N),k): inicio[p]*=-1
        else:
            s0=[rng.choice([-1,1]) for _ in range(N)]
            _,inicio=sa_calentar(s0,N,rng)

        lib.labs_rng_seed(ctypes.c_uint64(rng.randint(1,2**63)))
        s_in=(ctypes.c_int*N)(*inicio); s_best=(ctypes.c_int*N)()
        E=lib.labs_tabu_run(
            s_in,ctypes.c_int(N),ctypes.c_longlong(OPT),
            ctypes.c_int(30_000_000),ctypes.c_int(tenures[tandas%len(tenures)]),
            ctypes.c_int(2*N),ctypes.c_int(200),s_best)
        s_res=list(s_best); tandas+=1

        if E < mejorE:
            mejorE=E; mejors=s_res[:]
            t_ultimo=time.time()
            h=calcular_huella(s_res,N)
            if s_previo: h['delta_bits']=sum(1 for a,b in zip(s_res,s_previo) if a!=b)
            guardar_huella(h,N); guardar_mejor(N,E,s_res)
            n_huellas+=1; s_previo=s_res[:]
            el=int(time.time()-t_inicio)
            print(f"  ★ #{n_huellas:>3}  E={E:<6} F={N*N/(2.0*E):.4f}"
                  f"  racha={h['racha_max']}"
                  f"  antisim={'✓' if h['antisim'] else '✗'}"
                  f"  [{el//60:02d}:{el%60:02d}]", flush=True)
            if E<=OPT: print("  ¡ÓPTIMO!"); break

        sin=(time.time()-t_ultimo)/60
        if sin>=timeout_min:
            print(f"\n  Timeout {timeout_min}min → siguiente N"); break
        if tandas%100==0:
            print(f"  [t={tandas}] E={mejorE}  sin_mejora={sin:.1f}min"
                  f"  huellas={n_huellas}", flush=True)

    print(f"\n  N={N} COMPLETADO: E={mejorE}  {n_huellas} huellas")
    return mejorE, n_huellas


# ── PARTE 2: Mapear regla de min_salto ───────────────────────────────────────

def medir_min_salto(N, lib, n_runs=20):
    """Mide el salto mínimo para un N dado."""
    todos_saltos = set()
    rng = random.Random(N*997)

    for run in range(n_runs):
        s0=[rng.choice([-1,1]) for _ in range(N)]
        _,inicio=sa_calentar(s0,N,rng)
        prev_E = 999999

        for tanda in range(6):
            lib.labs_rng_seed(ctypes.c_uint64(run*997+tanda+N))
            s_in=(ctypes.c_int*N)(*inicio); s_best=(ctypes.c_int*N)()
            E=int(lib.labs_tabu_run(
                s_in,ctypes.c_int(N),ctypes.c_longlong(0),
                ctypes.c_int(5_000_000),ctypes.c_int(max(4,N//4)),
                ctypes.c_int(2*N),ctypes.c_int(30),s_best))
            if E < prev_E:
                salto = prev_E - E
                if salto > 0: todos_saltos.add(salto)
                prev_E = E
                inicio = list(s_best)

    if not todos_saltos: return None, set()
    return min(todos_saltos), todos_saltos


def mapear_regla(lib):
    print(f"\n{'═'*55}")
    print(f"  MAPEANDO REGLA DE MIN_SALTO")
    print(f"  Objetivo: encontrar el patrón real (N/2 falló en N=100)")
    print(f"{'═'*55}\n")

    # Datos ya conocidos
    conocidos = {
        70: 8, 72: 4, 74: 8, 76: 4, 78: 8,
        80: 4, 90: 8, 100: 8
    }

    resultados = dict(conocidos)

    print(f"  {'N':>5}  {'N mod 4':>8}  {'N mod 8':>8}  "
          f"{'N/2 par':>8}  {'min_salto':>10}  {'fuente':>10}")
    print(f"  {'─'*60}")

    # Mostrar conocidos
    for N in sorted(conocidos.keys()):
        ms = conocidos[N]
        print(f"  {N:>5}  {N%4:>8}  {N%8:>8}  "
              f"{'PAR' if (N//2)%2==0 else 'IMPAR':>8}  "
              f"{ms:>10}  {'previo':>10}")

    print(f"  {'─'*60}")

    # Medir nuevos
    for N in NS_REGLA:
        print(f"  Midiendo N={N}...", end='', flush=True)
        ms, saltos = medir_min_salto(N, lib)
        if ms is None:
            print(f" sin datos")
            continue
        resultados[N] = ms
        print(f"  {N:>5}  {N%4:>8}  {N%8:>8}  "
              f"{'PAR' if (N//2)%2==0 else 'IMPAR':>8}  "
              f"{ms:>10}  {'NUEVO':>10}")
        print(f"         saltos únicos: {sorted(list(saltos))[:8]}")

    # Buscar patrón
    print(f"\n  ANÁLISIS DEL PATRÓN:")
    print(f"  {'N mod 4':>8}  {'min_salto=4':>12}  {'min_salto=8':>12}")
    for mod4 in [0,1,2,3]:
        grupo = {N:ms for N,ms in resultados.items() if N%4==mod4}
        n4 = sum(1 for ms in grupo.values() if ms==4)
        n8 = sum(1 for ms in grupo.values() if ms==8)
        Ns = sorted(grupo.keys())
        print(f"  {mod4:>8}  {n4:>12}  {n8:>12}  N={Ns}")

    # Guardar
    out = os.path.join(DIR,'mapa_min_salto.json')
    with open(out,'w') as f:
        json.dump({
            'ts':time.strftime('%Y-%m-%d %H:%M:%S'),
            'datos':resultados,
            'hipotesis_N2_par_impar':'REFUTADA por N=100',
        },f,indent=2)
    print(f"\n  Guardado: mapa_min_salto.json")
    return resultados


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    print(f"\n{'═'*55}")
    print(f"  ESCALERA AVANZADA LABS")
    print(f"  Parte 1: Búsqueda N=70→120")
    print(f"  Parte 2: Mapeo regla min_salto")
    print(f"  Todo documentado automáticamente")
    if SERVER: print(f"  Servidor: {SERVER}")
    print(f"{'═'*55}\n")

    lib = compilar_motor()
    rng = random.Random(42)
    resumen = []

    # Parte 1 — Escalera
    print("  PARTE 1 — ESCALERA DE BÚSQUEDA")
    for cfg in ESCALERA:
        E, n = buscar_N(cfg['N'], cfg['OPT'], cfg['timeout'], lib, rng)
        resumen.append({'N':cfg['N'],'E':E,'huellas':n})
        time.sleep(2)

    # Parte 2 — Mapeo de regla
    print(f"\n\n  PARTE 2 — MAPEO DE REGLA MIN_SALTO")
    mapa = mapear_regla(lib)

    # Resumen final
    print(f"\n{'═'*55}")
    print(f"  RESUMEN FINAL")
    print(f"{'═'*55}")
    print(f"  {'N':>5}  {'Mejor E':>8}  {'F':>8}  {'Huellas':>8}")
    print(f"  {'─'*35}")
    for r in resumen:
        N=r['N']; E=r['E']
        F=round(N*N/(2.0*E),4) if E<999999 else 0
        print(f"  {N:>5}  {E:>8}  {F:>8.4f}  {r['huellas']:>8}")

    print(f"\n  MAPA MIN_SALTO:")
    for N in sorted(mapa.keys()):
        print(f"    N={N:<4} mod4={N%4}  mod8={N%8}  min_salto={mapa[N]}")

    print(f"\n  Archivos generados:")
    print(f"    huellas_N*.jsonl  atlas_N*.json  mapa_min_salto.json")
    print()


if __name__ == '__main__':
    main()
