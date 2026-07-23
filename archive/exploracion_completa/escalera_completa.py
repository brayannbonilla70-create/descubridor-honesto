#!/usr/bin/env python3
"""
escalera_completa.py — Recolección automática del atlas completo.

Corre N=70, 80, 90, 100 en secuencia.
Para cada N:
  1. Borra el mejor anterior para forzar descenso desde cero
  2. Lanza el motor distribuido (reporta al servidor si está corriendo)
  3. El recolector captura cada récord automáticamente
  4. Cuando se atasca X minutos sin mejorar, guarda el atlas y sube a N+1

Al final tienes:
  huellas_N70.jsonl, huellas_N80.jsonl, huellas_N90.jsonl, huellas_N100.jsonl
  atlas_N70.json, atlas_N80.json, atlas_N90.json, atlas_N100.json

Uso:
  python3 escalera_completa.py [servidor_url]
  python3 escalera_completa.py http://192.168.1.206:5000
"""

import sys, os, json, time, subprocess, signal, threading
import ctypes, random, math

DIR      = os.path.dirname(os.path.abspath(__file__))
SERVIDOR = sys.argv[1] if len(sys.argv) > 1 else None

# Configuración de la escalera
ESCALERA = [
    {'N': 70,  'OPT': 295, 'timeout_sin_mejora': 10},  # minutos
    {'N': 80,  'OPT': 380, 'timeout_sin_mejora': 15},
    {'N': 90,  'OPT': 500, 'timeout_sin_mejora': 20},
    {'N': 100, 'OPT': 620, 'timeout_sin_mejora': 25},
]


# ── motor tabú (para recolección local) ──────────────────────────────────────

def compilar_motor():
    src = os.path.join(DIR, 'labs_motor.c')
    lib = os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src) > os.path.getmtime(lib):
        print("  Compilando motor C...", flush=True)
        r = subprocess.run(['gcc','-O3','-march=native','-ffast-math',
                            '-shared','-fPIC','-o',lib,src],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("ERROR:", r.stderr); sys.exit(1)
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


# ── recolector integrado ──────────────────────────────────────────────────────

def calcular_huella(s, E, N):
    C = [0]*N
    for k in range(1,N): C[k]=sum(s[i]*s[i+k] for i in range(N-k))

    rachas=[]; actual=s[0]; largo=1
    for x in s[1:]:
        if x==actual: largo+=1
        else: rachas.append(largo); actual=x; largo=1
    rachas.append(largo)

    zona=N//4
    E_zonas={
        'k_corta':       sum(C[k]**2 for k in range(1,zona+1)),
        'k_media_corta': sum(C[k]**2 for k in range(zona+1,2*zona+1)),
        'k_media_larga': sum(C[k]**2 for k in range(2*zona+1,3*zona+1)),
        'k_larga':       sum(C[k]**2 for k in range(3*zona+1,N)),
    }
    lags_dom = sorted(range(1,N), key=lambda k: -C[k]**2)[:5]
    antisim  = all(s[i]==-s[N-1-i] for i in range(N//2))

    return {
        'N': N, 'E': E, 'F': round(N*N/(2.0*E),4),
        'seq': ''.join('+' if x>0 else '-' for x in s),
        'ts': time.strftime('%Y-%m-%d %H:%M:%S'),
        'racha_max':  max(rachas),
        'racha_mean': round(sum(rachas)/len(rachas),3),
        'densidad':   round(sum(1 for x in s if x>0)/N,4),
        'antisim':    antisim,
        'lags_dom':   lags_dom,
        'E_zonas':    E_zonas,
        'C_primeras': {f'C_{k}': C[k] for k in range(1,11)},
        'sim_reversa': round(sum(1 for a,b in zip(s,s[::-1]) if a==b)/N,4),
    }


def guardar_huella(h, N):
    path = os.path.join(DIR, f'huellas_N{N}.jsonl')
    with open(path, 'a') as f:
        f.write(json.dumps(h) + '\n')


def guardar_mejor(N, E, s):
    data = {'N':N,'E':E,'F':round(N*N/(2.0*E),6),
            'seq':''.join('+' if x>0 else '-' for x in s),
            'ts':time.strftime('%Y-%m-%d %H:%M:%S')}
    path = os.path.join(DIR, f'mejor_N{N}.json')
    with open(path+'.tmp','w') as f: json.dump(data,f,indent=2)
    os.replace(path+'.tmp', path)

    # Reportar al servidor si está disponible
    if SERVIDOR:
        try:
            import requests
            requests.post(f"{SERVIDOR}/reportar", json={
                'E':E, 'seq':data['seq'],
                'worker_id':'PC-escalera',
                'tandas':0, 'cpu_pct':95,
                'dispositivo':'PC-local',
                'estrategia':'escalera-automatica'
            }, timeout=3)
        except: pass


# ── análisis de atlas ─────────────────────────────────────────────────────────

def analizar_atlas(N):
    path = os.path.join(DIR, f'huellas_N{N}.jsonl')
    if not os.path.exists(path): return

    huellas = []
    with open(path) as f:
        for l in f:
            if l.strip():
                try: huellas.append(json.loads(l))
                except: pass

    if not huellas: return

    def media(lst): return sum(lst)/len(lst) if lst else 0
    def pearson(xs,ys):
        n=len(xs)
        if n<3: return 0
        mx,my=media(xs),media(ys)
        num=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
        import math
        den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
        return round(num/den,4) if den>1e-10 else 0

    Es = [h['E'] for h in huellas]
    print(f"\n  {'─'*50}")
    print(f"  ATLAS N={N} — {len(huellas)} huellas")
    print(f"  E: {min(Es)} → {max(Es)}  (rango {max(Es)-min(Es)})")
    print(f"  Antisim: {sum(1 for h in huellas if h.get('antisim'))}/{len(huellas)}")

    # Correlaciones
    corrs = []
    for campo in ['racha_max','racha_mean','densidad']:
        vals = [h.get(campo) for h in huellas]
        if all(v is not None for v in vals):
            r = pearson(vals, Es)
            corrs.append((campo, r))
    for zona in ['k_corta','k_media_corta','k_media_larga','k_larga']:
        vals = [h['E_zonas'].get(zona) for h in huellas if 'E_zonas' in h]
        if len(vals)==len(huellas):
            r = pearson(vals, Es)
            corrs.append((f'E_{zona}', r))

    corrs.sort(key=lambda x: -abs(x[1]))
    print(f"\n  Correlaciones con E:")
    for campo,r in corrs[:5]:
        signo = '↓E' if r<-0.1 else '↑E' if r>0.1 else ' ~'
        bar = '█'*int(abs(r)*20)
        print(f"    {campo:<20} r={r:>+.3f} {signo} {bar}")

    # Guardar atlas
    atlas = {'N':N,'ts':time.strftime('%Y-%m-%d %H:%M:%S'),
             'n_huellas':len(huellas),
             'E_min':min(Es),'E_max':max(Es),
             'correlaciones':dict(corrs)}
    with open(os.path.join(DIR,f'atlas_N{N}.json'),'w') as f:
        json.dump(atlas,f,indent=2)
    print(f"  Atlas guardado: atlas_N{N}.json")


# ── búsqueda con recolección automática ──────────────────────────────────────

def buscar_N(N, OPT, timeout_min, lib, rng):
    print(f"\n{'═'*55}")
    print(f"  INICIANDO N={N}  OPT={OPT}  timeout={timeout_min}min")
    print(f"{'═'*55}")

    # Borrar mejor anterior para forzar descenso desde cero
    mejor_path = os.path.join(DIR, f'mejor_N{N}.json')
    if os.path.exists(mejor_path):
        os.remove(mejor_path)
        print(f"  Borrado mejor_N{N}.json — descenso desde cero")

    # Borrar huellas anteriores
    huellas_path = os.path.join(DIR, f'huellas_N{N}.jsonl')
    if os.path.exists(huellas_path):
        os.remove(huellas_path)
        print(f"  Borradas huellas anteriores")

    mejorE    = 999999
    mejors    = None
    n_huellas = 0
    t_ultimo  = time.time()
    t_inicio  = time.time()
    tandas    = 0
    s_previo  = None

    tenures  = [max(4,N//8), max(4,N//6), max(4,N//4), max(4,N//3)]
    kick_umb = 2*N

    print(f"  Buscando... (se detiene tras {timeout_min} min sin mejora)\n")

    while True:
        # Elegir inicio
        if mejors and rng.random() < 0.4:
            inicio = mejors[:]
            k = rng.randint(N//4, N//3)
            for p in rng.sample(range(N), k): inicio[p] *= -1
        else:
            s0 = [rng.choice([-1,1]) for _ in range(N)]
            _, inicio = sa_calentar(s0, N, rng)

        lib.labs_rng_seed(ctypes.c_uint64(rng.randint(1, 2**63)))
        s_in   = (ctypes.c_int*N)(*inicio)
        s_best = (ctypes.c_int*N)()
        tenure = tenures[tandas % len(tenures)]

        E = lib.labs_tabu_run(
            s_in, ctypes.c_int(N), ctypes.c_longlong(OPT),
            ctypes.c_int(30_000_000), ctypes.c_int(tenure),
            ctypes.c_int(kick_umb), ctypes.c_int(200), s_best)

        s_res = list(s_best)
        tandas += 1

        if E < mejorE:
            mejorE = E
            mejors = s_res[:]
            t_ultimo = time.time()

            # Calcular huella
            h = calcular_huella(s_res, E, N)

            # Agregar delta bits
            if s_previo is not None:
                cambios = sum(1 for a,b in zip(s_res,s_previo) if a!=b)
                h['delta_bits'] = cambios
            else:
                h['delta_bits'] = None

            guardar_huella(h, N)
            guardar_mejor(N, E, s_res)
            n_huellas += 1
            s_previo = s_res[:]

            elapsed = int(time.time()-t_inicio)
            print(f"  ★ récord #{n_huellas:>3}  E={E:<6} F={N*N/(2.0*E):.4f}"
                  f"  racha={h['racha_max']}"
                  f"  antisim={'✓' if h['antisim'] else '✗'}"
                  f"  [{elapsed//60:02d}:{elapsed%60:02d}]",
                  flush=True)

            if E <= OPT:
                print(f"  ¡ÓPTIMO ALCANZADO!")
                break

        # Verificar timeout
        sin_mejora = (time.time() - t_ultimo) / 60
        if sin_mejora >= timeout_min:
            print(f"\n  Sin mejora por {timeout_min} min — pasando al siguiente N")
            break

        # Status cada 5 min
        if tandas % 100 == 0:
            sin = (time.time()-t_ultimo)/60
            print(f"  [t={tandas}] E={mejorE}  sin_mejora={sin:.1f}min"
                  f"  huellas={n_huellas}", flush=True)

    print(f"\n  N={N} COMPLETADO: E={mejorE}  {n_huellas} huellas recolectadas")
    analizar_atlas(N)
    return mejorE, n_huellas


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    print(f"\n{'═'*55}")
    print(f"  ESCALERA AUTOMÁTICA LABS")
    print(f"  N=70 → 80 → 90 → 100")
    if SERVIDOR:
        print(f"  Servidor: {SERVIDOR}")
    print(f"  Todo se documenta automáticamente")
    print(f"{'═'*55}\n")

    lib = compilar_motor()
    rng = random.Random(42)

    resumen = []

    for config in ESCALERA:
        N       = config['N']
        OPT     = config['OPT']
        timeout = config['timeout_sin_mejora']

        E, n_huellas = buscar_N(N, OPT, timeout, lib, rng)
        resumen.append({'N':N,'E':E,'huellas':n_huellas})

        time.sleep(3)

    # Resumen final
    print(f"\n{'═'*55}")
    print(f"  RESUMEN ESCALERA COMPLETA")
    print(f"{'═'*55}")
    print(f"  {'N':>5}  {'Mejor E':>8}  {'F':>8}  {'Huellas':>8}")
    print(f"  {'─'*40}")
    for r in resumen:
        N=r['N']; E=r['E']
        F=round(N*N/(2.0*E),4) if E<999999 else 0
        print(f"  {N:>5}  {E:>8}  {F:>8.4f}  {r['huellas']:>8}")
    print(f"\n  Archivos generados:")
    for r in resumen:
        N=r['N']
        print(f"    huellas_N{N}.jsonl  atlas_N{N}.json")
    print()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDetenido por el usuario.")
