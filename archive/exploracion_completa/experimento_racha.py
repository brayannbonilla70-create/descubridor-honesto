#!/usr/bin/env python3
"""
experimento_racha.py — ¿Por qué racha_max predice E?

OBSERVACIÓN EMPÍRICA: racha_max tiene r=-0.835 con E en N=80.
Las secuencias con rachas más largas tienden a tener E más baja.

PREGUNTA: ¿Por qué matemáticamente?

HIPÓTESIS A: Una racha larga de k bits iguales fuerza C_k ≈ 0
  Si s[i]=s[i+1]=...=s[i+r-1] (racha de largo r), entonces para
  lags k < r, los términos s[j]*s[j+k] dentro de la racha son +1,
  pero los términos en el borde son -1. El efecto neto depende de r.

HIPÓTESIS B: Rachas largas implican más estructura local
  Secuencias con racha_max alta tienen menos "ruido" — los bits
  están más organizados en bloques. Eso puede reducir correlaciones
  a lags medios.

EXPERIMENTO:
  1. Generar 1000 secuencias aleatorias de N=80
  2. Calcular racha_max y E para cada una
  3. Medir correlación empírica (confirma o refuta el patrón)
  4. Para secuencias con racha_max alta vs baja:
     - Comparar perfil de C_k por zona
     - Identificar qué lags se ven afectados por las rachas
  5. Construir un INICIALIZADOR que genere secuencias con racha_max alta
  6. Comparar convergencia del tabú desde esos inicios vs aleatorio

Uso:
  python3 experimento_racha.py [N]
"""

import sys, os, json, math, random, time

N   = int(sys.argv[1]) if len(sys.argv) > 1 else 80
DIR = os.path.dirname(os.path.abspath(__file__))


# ── funciones base ────────────────────────────────────────────────────────────

def calcular_todo(s):
    n = len(s)
    C = [0] * n
    for k in range(1, n):
        C[k] = sum(s[i]*s[i+k] for i in range(n-k))
    E = sum(C[k]*C[k] for k in range(1, n))

    rachas = []
    actual = s[0]; largo = 1
    for x in s[1:]:
        if x == actual: largo += 1
        else:
            rachas.append(largo); actual = x; largo = 1
    rachas.append(largo)

    zona = n // 4
    E_zonas = [
        sum(C[k]*C[k] for k in range(1, zona+1)),
        sum(C[k]*C[k] for k in range(zona+1, 2*zona+1)),
        sum(C[k]*C[k] for k in range(2*zona+1, 3*zona+1)),
        sum(C[k]*C[k] for k in range(3*zona+1, n)),
    ]

    return {
        'E': E, 'C': C,
        'racha_max': max(rachas),
        'racha_mean': sum(rachas)/len(rachas),
        'E_zonas': E_zonas,
    }


def pearson(xs, ys):
    n = len(xs)
    if n < 3: return 0
    mx, my = sum(xs)/n, sum(ys)/n
    num = sum((x-mx)*(y-my) for x,y in zip(xs,ys))
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return round(num/den, 4) if den > 1e-10 else 0


# ── inicializador por racha ───────────────────────────────────────────────────

def generar_con_racha_minima(N, racha_min, rng):
    """
    Genera una secuencia aleatoria que garantiza al menos una racha
    de largo racha_min. Estrategia: insertar un bloque de racha_min
    bits iguales en posición aleatoria, resto aleatorio.
    """
    s = [rng.choice([-1, 1]) for _ in range(N)]
    # Insertar racha en posición aleatoria
    val   = rng.choice([-1, 1])
    ini   = rng.randrange(N - racha_min + 1)
    for i in range(ini, ini + racha_min):
        s[i] = val
    return s


def generar_con_racha_distribuida(N, racha_objetivo, rng):
    """
    Genera secuencia construyendo bloque a bloque con largo de racha
    cercano a racha_objetivo. Más orgánico que insertar un bloque único.
    """
    s = []
    while len(s) < N:
        val   = rng.choice([-1, 1])
        largo = max(1, int(rng.gauss(racha_objetivo/2, racha_objetivo/4)))
        largo = min(largo, racha_objetivo, N - len(s))
        s.extend([val] * largo)
    return s[:N]


# ── tabú simple para medir convergencia ──────────────────────────────────────

def tabu_simple(s_inicio, N, max_iters=30000, tenure=None):
    if tenure is None:
        tenure = max(N//4, 4)
    s = s_inicio[:]
    C = [0] * N
    for k in range(1, N):
        C[k] = sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]*C[k] for k in range(1, N))

    bestE = E
    tabu_h = [-1] * N

    for it in range(max_iters):
        mj, mdE = -1, float('inf')
        rj, rdE = 0, float('inf')
        for j in range(N):
            sj = s[j]; dE = 0
            for k in range(1, N):
                oc = C[k]; nc = oc
                if j+k < N: nc -= 2*sj*s[j+k]
                if j >= k:  nc -= 2*sj*s[j-k]
                dE += nc*nc - oc*oc
            if dE < rdE: rdE, rj = dE, j
            if (tabu_h[j] <= it or E+dE < bestE) and dE < mdE:
                mdE, mj = dE, j
        j = mj if mj >= 0 else rj
        dE = mdE if mj >= 0 else rdE
        sj = s[j]
        for k in range(1, N):
            if j+k < N: C[k] -= 2*sj*s[j+k]
            if j >= k:  C[k] -= 2*sj*s[j-k]
        s[j] = -sj; E += dE
        tabu_h[j] = it + tenure
        if E < bestE:
            bestE = E
    return bestE


# ── experimento principal ─────────────────────────────────────────────────────

def main():
    rng = random.Random(42)
    print(f"\n{'═'*62}")
    print(f"  EXPERIMENTO RACHA — N={N}")
    print(f"{'═'*62}")

    # ── FASE 1: correlación empírica en 500 secuencias aleatorias ────────────
    print(f"\n  FASE 1: Correlación racha_max vs E  (500 muestras aleatorias)")
    muestras = []
    for _ in range(500):
        s = [rng.choice([-1,1]) for _ in range(N)]
        d = calcular_todo(s)
        muestras.append(d)

    Es      = [d['E'] for d in muestras]
    rachas  = [d['racha_max'] for d in muestras]
    r_emp   = pearson(rachas, Es)

    print(f"    r(racha_max, E) = {r_emp:+.4f}  "
          f"({'↓E — rachas largas predicen E baja' if r_emp < -0.1 else '~ sin correlación clara'})")

    # ── FASE 2: ¿qué lags se ven afectados por rachas largas? ───────────────
    print(f"\n  FASE 2: Perfil C_k por grupo de racha_max")
    umbral = sorted(rachas)[len(rachas)*3//4]  # percentil 75
    grupo_alto = [d for d in muestras if d['racha_max'] >= umbral]
    grupo_bajo = [d for d in muestras if d['racha_max'] < sorted(rachas)[len(rachas)//4]]

    print(f"    racha_max alta  (≥{umbral}): {len(grupo_alto)} seqs  "
          f"E_media={sum(d['E'] for d in grupo_alto)/len(grupo_alto):.1f}")
    print(f"    racha_max baja  (<{sorted(rachas)[len(rachas)//4]}):  {len(grupo_bajo)} seqs  "
          f"E_media={sum(d['E'] for d in grupo_bajo)/len(grupo_bajo):.1f}")

    print(f"\n    Diferencia en C_k² promedio (alto - bajo):")
    print(f"    {'k':>4}  {'C_k²_alto':>10}  {'C_k²_bajo':>10}  {'diff':>8}  impacto")
    diffs = []
    for k in range(1, min(21, N)):
        c2_alto = sum(d['C'][k]**2 for d in grupo_alto) / len(grupo_alto)
        c2_bajo = sum(d['C'][k]**2 for d in grupo_bajo) / len(grupo_bajo)
        diff = c2_alto - c2_bajo
        diffs.append((abs(diff), k, c2_alto, c2_bajo, diff))

    diffs.sort(reverse=True)
    for _, k, c2_alto, c2_bajo, diff in diffs[:10]:
        signo = '↓ racha reduce C_k²' if diff < 0 else '↑ racha aumenta C_k²'
        bar = '█' * int(abs(diff)/5)
        print(f"    k={k:>2}  {c2_alto:>10.2f}  {c2_bajo:>10.2f}  "
              f"{diff:>+8.2f}  {signo[:20]}  {bar}")

    # ── FASE 3: ¿el inicializador por racha ayuda al tabú? ──────────────────
    print(f"\n  FASE 3: Convergencia tabú — aleatorio vs inicialización por racha")
    print(f"    (20 rondas × 2 métodos × 30k iters)")

    n_rondas = 20
    E_aleatorio  = []
    E_racha_ins  = []   # racha insertada
    E_racha_dist = []   # racha distribuida

    for ronda in range(n_rondas):
        # Aleatorio puro
        s0 = [rng.choice([-1,1]) for _ in range(N)]
        E_aleatorio.append(tabu_simple(s0, N))

        # Racha insertada (racha_max garantizada = N//8)
        s1 = generar_con_racha_minima(N, N//8, rng)
        E_racha_ins.append(tabu_simple(s1, N))

        # Racha distribuida
        s2 = generar_con_racha_distribuida(N, N//6, rng)
        E_racha_dist.append(tabu_simple(s2, N))

        if (ronda+1) % 5 == 0:
            print(f"    ronda {ronda+1:>2}/20  "
                  f"aleat={min(E_aleatorio):.0f}  "
                  f"racha_ins={min(E_racha_ins):.0f}  "
                  f"racha_dist={min(E_racha_dist):.0f}",
                  flush=True)

    def stats(lst):
        m = sum(lst)/len(lst)
        return m, min(lst), max(lst)

    m_al,  mn_al,  mx_al  = stats(E_aleatorio)
    m_ri,  mn_ri,  mx_ri  = stats(E_racha_ins)
    m_rd,  mn_rd,  mx_rd  = stats(E_racha_dist)

    print(f"\n    {'Método':<22} {'E_media':>8} {'E_min':>7} {'E_max':>7}")
    print(f"    {'-'*50}")
    print(f"    {'Aleatorio puro':<22} {m_al:>8.1f} {mn_al:>7.0f} {mx_al:>7.0f}")
    print(f"    {'Racha insertada':<22} {m_ri:>8.1f} {mn_ri:>7.0f} {mx_ri:>7.0f}")
    print(f"    {'Racha distribuida':<22} {m_rd:>8.1f} {mn_rd:>7.0f} {mx_rd:>7.0f}")

    mejora_ins  = (m_al - m_ri)  / m_al * 100
    mejora_dist = (m_al - m_rd) / m_al * 100
    print(f"\n    Mejora racha_insertada:   {mejora_ins:+.1f}%")
    print(f"    Mejora racha_distribuida: {mejora_dist:+.1f}%")

    if mejora_ins > 2 or mejora_dist > 2:
        print(f"\n    ✓ El inicializador por racha AYUDA al tabú")
        print(f"      → Integrar en buscar_turbo.py: 30% inicios con racha alta")
    else:
        print(f"\n    ~ El inicializador por racha no mejora significativamente")
        print(f"      → La correlación racha_max/E es real pero el tabú la")
        print(f"        alcanza solo sin necesitar un inicio especial")

    # ── FASE 4: explicación matemática ───────────────────────────────────────
    print(f"\n  FASE 4: Explicación matemática")
    print(f"    Para una racha de largo r empezando en posición p:")
    print(f"    s[p]=s[p+1]=...=s[p+r-1] = v")
    print(f"    Para lag k < r:")
    print(f"      Contribución de la racha a C_k =")
    print(f"      Σ s[i]*s[i+k] para i en [p, p+r-k-1] = (r-k)*v²= (r-k)")
    print(f"    → Una racha de largo r contribuye POSITIVAMENTE a C_1..C_{{r-1}}")
    print(f"    → Pero los bordes de la racha contribuyen NEGATIVAMENTE")
    print(f"    → El efecto neto en E depende del balance borde/interior")
    print()

    # Verificar con un ejemplo concreto
    for r_test in [3, 5, 8, 12]:
        if r_test > N//2: continue
        s_test = [-1] * N
        ini = N//4
        for i in range(ini, ini+r_test): s_test[i] = 1
        d = calcular_todo(s_test)
        print(f"    Secuencia con 1 racha de largo {r_test:>2}: "
              f"E={d['E']:>6}  racha_max={d['racha_max']}")

    # ── guardar resultados ────────────────────────────────────────────────────
    resultados = {
        'N': N,
        'ts': time.strftime("%Y-%m-%d %H:%M:%S"),
        'correlacion_empirica_500_muestras': r_emp,
        'E_media_racha_alta': sum(d['E'] for d in grupo_alto)/len(grupo_alto),
        'E_media_racha_baja': sum(d['E'] for d in grupo_bajo)/len(grupo_bajo),
        'convergencia': {
            'aleatorio':        {'media': m_al,  'min': mn_al},
            'racha_insertada':  {'media': m_ri,  'min': mn_ri},
            'racha_distribuida':{'media': m_rd,  'min': mn_rd},
            'mejora_ins_pct':   mejora_ins,
            'mejora_dist_pct':  mejora_dist,
        }
    }
    out = os.path.join(DIR, f'exp_racha_N{N}.json')
    with open(out, 'w') as f:
        json.dump(resultados, f, indent=2)
    print(f"\n  Resultados guardados en {out}")
    print(f"{'═'*62}\n")


if __name__ == "__main__":
    t0 = time.time()
    main()
    print(f"  Tiempo total: {time.time()-t0:.1f}s")
