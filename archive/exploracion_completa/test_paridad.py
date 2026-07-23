#!/usr/bin/env python3
"""
test_paridad.py — Prueba la hipótesis de paridad de N/2.

HIPÓTESIS (propuesta por análisis externo):
  Si N/2 es PAR  → salto mínimo alcanzable = 4
  Si N/2 es IMPAR → salto mínimo alcanzable = 8

Datos previos que la apoyan:
  N=70 (N/2=35 IMPAR) → min_salto=8  ✓
  N=80 (N/2=40 PAR)   → min_salto=4  ✓
  N=90 (N/2=45 IMPAR) → min_salto=8  ✓

Pruebas falsables:
  N=72 (N/2=36 PAR)   → debería dar min_salto=4
  N=74 (N/2=37 IMPAR) → debería dar min_salto=8
  N=76 (N/2=38 PAR)   → debería dar min_salto=4
  N=78 (N/2=39 IMPAR) → debería dar min_salto=8
  N=100 (N/2=50 PAR)  → debería dar min_salto=4  ← ya tenemos datos!

Corre: python3 test_paridad.py
"""

import os, json, math, random, time, ctypes, subprocess

DIR = os.path.dirname(os.path.abspath(__file__))


def compilar_motor():
    src = os.path.join(DIR, 'labs_motor.c')
    lib = os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib):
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


def sa_calentar(s, N, rng):
    iters = max(2000, N*60)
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


def descenso_completo(N, semilla, lib):
    """Hace múltiples tandas y registra cada récord."""
    rng = random.Random(semilla)
    s0 = [rng.choice([-1,1]) for _ in range(N)]
    _, inicio = sa_calentar(s0, N, rng)

    mejorE = 999999
    mejors = inicio[:]
    descenso = []

    for tanda in range(10):
        lib.labs_rng_seed(ctypes.c_uint64(semilla*997+tanda))
        s_in   = (ctypes.c_int*N)(*mejors)
        s_best = (ctypes.c_int*N)()
        E = int(lib.labs_tabu_run(
            s_in, ctypes.c_int(N), ctypes.c_longlong(0),
            ctypes.c_int(8_000_000), ctypes.c_int(max(4,N//4)),
            ctypes.c_int(2*N), ctypes.c_int(40), s_best))
        if E < mejorE:
            mejorE = E
            mejors = list(s_best)
            descenso.append(E)

    return descenso


def analizar_saltos_N(N, lib, n_runs=25):
    """Recolecta saltos para un N y devuelve el mínimo."""
    todos_saltos = []
    for run in range(n_runs):
        descenso = descenso_completo(N, semilla=run*997+N, lib=lib)
        for i in range(len(descenso)-1):
            salto = descenso[i] - descenso[i+1]
            if salto > 0:
                todos_saltos.append(salto)

    if not todos_saltos:
        return None, [], []

    pct_mult4 = sum(1 for s in todos_saltos if s%4==0) / len(todos_saltos) * 100
    min_salto = min(todos_saltos)
    unicos = sorted(set(todos_saltos))

    return min_salto, unicos[:10], pct_mult4


def main():
    lib = compilar_motor()

    print(f"\n{'═'*62}")
    print(f"  TEST DE HIPÓTESIS — Paridad de N/2 y salto mínimo")
    print(f"  HIPÓTESIS: N/2 par → min_salto=4, N/2 impar → min_salto=8")
    print(f"{'═'*62}\n")

    # Datos previos conocidos
    previos = {
        70: {'min_salto': 8, 'N2_par': False},
        80: {'min_salto': 4, 'N2_par': True},
        90: {'min_salto': 8, 'N2_par': False},
    }

    # Ns a probar — alternando par/impar de N/2
    Ns_test = [72, 74, 76, 78, 100]

    print(f"  {'N':>5}  {'N/2':>5}  {'N/2_par':>8}  "
          f"{'prediccion':>12}  {'min_salto':>10}  {'resultado':>10}")
    print(f"  {'─'*65}")

    # Mostrar datos previos
    for N in [70, 80, 90]:
        d = previos[N]
        pred = 4 if (N//2)%2==0 else 8
        resultado = '✓ CONFIRMA' if d['min_salto']==pred else '✗ REFUTA'
        par_str = 'PAR' if (N//2)%2==0 else 'IMPAR'
        print(f"  {N:>5}  {N//2:>5}  {par_str:>8}  "
              f"{pred:>12}  {d['min_salto']:>10}  {resultado:>10}  [previo]")

    print(f"  {'─'*65}")

    resultados_nuevos = {}
    confirmaciones = 0
    refutaciones = 0

    for N in Ns_test:
        N2 = N // 2
        par = N2 % 2 == 0
        pred = 4 if par else 8
        par_str = 'PAR' if par else 'IMPAR'

        print(f"  {N:>5}  {N2:>5}  {par_str:>8}  {pred:>12}  ", end='', flush=True)

        min_s, unicos, pct = analizar_saltos_N(N, lib, n_runs=25)

        if min_s is None:
            print(f"{'?':>10}  {'sin datos':>10}")
            continue

        resultado = '✓ CONFIRMA' if min_s==pred else '✗ REFUTA'
        if min_s == pred:
            confirmaciones += 1
        else:
            refutaciones += 1

        print(f"{min_s:>10}  {resultado:>10}")
        print(f"         saltos únicos: {unicos}  ({pct:.0f}% mult 4)")

        resultados_nuevos[N] = {
            'N': N, 'N2': N2, 'N2_par': par,
            'prediccion': pred, 'min_salto': min_s,
            'saltos_unicos': unicos,
            'pct_mult4': pct,
            'confirma': min_s == pred,
        }

    # Veredicto
    print(f"\n{'═'*62}")
    total = confirmaciones + refutaciones
    print(f"  VEREDICTO: {confirmaciones}/{total} confirmaciones")

    if refutaciones == 0 and confirmaciones > 0:
        print(f"\n  ★ HIPÓTESIS CONFIRMADA ★")
        print(f"  La paridad de N/2 determina el salto mínimo alcanzable.")
        print(f"  Este es un resultado algebraico nuevo sobre LABS.")
        print(f"\n  Implicación: El paisaje de energía de LABS tiene")
        print(f"  estructura diferente según N mod 4:")
        print(f"    N ≡ 0 (mod 4) → N/2 par   → min_salto = 4")
        print(f"    N ≡ 2 (mod 4) → N/2 impar → min_salto = 8")
    elif refutaciones > 0:
        print(f"\n  ✗ HIPÓTESIS REFUTADA ({refutaciones} refutaciones)")
        print(f"  La paridad de N/2 no es la explicación correcta.")
        print(f"  Se necesita otra hipótesis.")
    else:
        print(f"\n  ~ Sin datos suficientes")

    # Guardar
    out = os.path.join(DIR, 'test_paridad.json')
    with open(out, 'w') as f:
        json.dump({
            'hipotesis': 'N/2 par → min_salto=4, N/2 impar → min_salto=8',
            'previos': previos,
            'nuevos': resultados_nuevos,
            'confirmaciones': confirmaciones,
            'refutaciones': refutaciones,
            'ts': time.strftime('%Y-%m-%d %H:%M:%S'),
        }, f, indent=2)
    print(f"\n  Resultados: test_paridad.json")
    print(f"{'═'*62}\n")


if __name__ == '__main__':
    main()
