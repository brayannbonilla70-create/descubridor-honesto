#!/usr/bin/env python3
"""
experimento3_huella_media.py — Atlas estructural de LABS.

Lee huellas_N{N}.jsonl y calcula el perfil estadístico de las mejores
secuencias encontradas durante el descenso hacia el óptimo.

Métricas analizadas (todas verificadas matemáticamente):
  - Distribución de energía por zona de lags
  - Correlación de métricas estructurales con E (Pearson)
  - antisim_exacta: fracción de secuencias donde s[i]==-s[N-1-i]
  - Perfil promedio de C_k (primeras 10 autocorrelaciones)
  - Evolución de métricas por nivel de energía

NOTA: sim_complemento eliminado — era siempre 0.0 para secuencias de ±1
y no medía ninguna propiedad real.

Uso:
  python3 experimento3_huella_media.py [N]
"""

import sys, os, json, math, time

DIR = os.path.dirname(os.path.abspath(__file__))
N   = int(sys.argv[1]) if len(sys.argv) > 1 else 70


def cargar_huellas(N):
    path = os.path.join(DIR, f'huellas_N{N}.jsonl')
    if not os.path.exists(path):
        print(f"ERROR: no encuentro {path}")
        print(f"  Corre primero: python3 recolector_v2.py {N}")
        sys.exit(1)
    huellas = []
    with open(path) as f:
        for linea in f:
            linea = linea.strip()
            if linea:
                try:
                    huellas.append(json.loads(linea))
                except Exception:
                    pass
    print(f"  Cargadas {len(huellas)} huellas de N={N}")
    return huellas


def media(lst):
    return sum(lst) / len(lst) if lst else 0

def desv(lst):
    if len(lst) < 2: return 0
    m = media(lst)
    return math.sqrt(sum((x-m)**2 for x in lst) / len(lst))

def pearson(xs, ys):
    n = len(xs)
    if n < 3: return 0
    mx, my = media(xs), media(ys)
    num = sum((x-mx)*(y-my) for x,y in zip(xs, ys))
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return round(num/den, 4) if den > 1e-10 else 0


def huella_media(huellas):
    if not huellas:
        return {}
    r = {}

    # Métricas numéricas simples — todas verificadas
    for campo in ['densidad_global', 'racha_max', 'racha_mean',
                  'sim_reversa', 'sim_media_vuelta']:
        vals = [h[campo] for h in huellas if campo in h]
        if vals:
            r[campo] = {'media': round(media(vals), 4),
                        'desv':  round(desv(vals), 4),
                        'min':   round(min(vals), 4),
                        'max':   round(max(vals), 4)}

    # antisim_exacta: conteo real
    r['antisim_exacta_count'] = sum(
        1 for h in huellas if h.get('antisim_exacta') is True)

    # Densidad por cuartos
    for q in range(4):
        vals = [h['densidad_cuartos'][q] for h in huellas
                if 'densidad_cuartos' in h and len(h['densidad_cuartos']) > q]
        if vals:
            r[f'densidad_q{q+1}'] = {'media': round(media(vals), 4),
                                      'desv':  round(desv(vals), 4)}

    # Energía por zonas
    for zona in ['k_corta', 'k_media_corta', 'k_media_larga', 'k_larga']:
        vals = [h['energia_zonas'][zona] for h in huellas
                if 'energia_zonas' in h and zona in h['energia_zonas']]
        if vals:
            E_media_global = media([h['E'] for h in huellas])
            r[f'E_{zona}'] = {'media':  round(media(vals), 1),
                              'desv':   round(desv(vals), 1),
                              'pct_E':  round(media(vals) / E_media_global * 100, 1)}

    # Perfil C_k promedio
    C_perfil = {}
    for k in range(1, 11):
        key = f'C_{k}'
        vals = [h['C_primeras_10'][key] for h in huellas
                if 'C_primeras_10' in h and key in h['C_primeras_10']]
        if vals:
            C_perfil[key] = {'media': round(media(vals), 3),
                             'desv':  round(desv(vals), 3)}
    r['C_perfil'] = C_perfil
    r['n_total']  = len(huellas)
    return r


def analisis_correlaciones(huellas):
    if len(huellas) < 3:
        return {}
    Es = [h['E'] for h in huellas]
    corrs = {}

    # Solo métricas verificadas
    for campo in ['densidad_global', 'racha_max', 'racha_mean',
                  'sim_reversa', 'sim_media_vuelta']:
        vals = [h.get(campo) for h in huellas]
        if all(v is not None for v in vals):
            corrs[campo] = pearson(vals, Es)

    for zona in ['k_corta', 'k_media_corta', 'k_media_larga', 'k_larga']:
        vals = [h['energia_zonas'].get(zona) for h in huellas
                if 'energia_zonas' in h]
        if len(vals) == len(huellas) and all(v is not None for v in vals):
            corrs[f'E_{zona}'] = pearson(vals, Es)

    return dict(sorted(corrs.items(), key=lambda x: -abs(x[1])))


def analisis_por_nivel(huellas):
    niveles = {
        'E > 450':   [h for h in huellas if h['E'] > 450],
        '400-450':   [h for h in huellas if 400 < h['E'] <= 450],
        '350-400':   [h for h in huellas if 350 < h['E'] <= 400],
        'E ≤ 350':   [h for h in huellas if h['E'] <= 350],
    }
    return {k: {'n': len(v),
                'E_media': round(media([h['E'] for h in v]), 1),
                'racha_max_media': round(media([h['racha_max'] for h in v]), 2),
                'antisim_count': sum(1 for h in v if h.get('antisim_exacta'))}
            for k, v in niveles.items() if v}


def imprimir_reporte(huellas, hm, corrs, por_nivel):
    print(f"\n{'═'*60}")
    print(f"  ATLAS ESTRUCTURAL LABS — N={N}")
    print(f"  {len(huellas)} huellas analizadas")
    print(f"{'═'*60}")

    # antisim_exacta — métrica correcta
    n_as  = hm.get('antisim_exacta_count', 0)
    n_tot = hm.get('n_total', 1)
    print(f"\n  ▶ ANTISIMETRÍA EXACTA  s[i]==-s[N-1-i]")
    print(f"    {n_as}/{n_tot} secuencias cumplen la propiedad")
    if n_as == 0:
        print(f"    → La propiedad NO aparece en las secuencias encontradas")
    elif n_as == n_tot:
        print(f"    → Presente en TODAS — posible propiedad estructural")
        print(f"      (requiere más huellas para confirmar)")
    else:
        print(f"    → Presente en algunas secuencias ({n_as*100//n_tot}%)")

    # Energía por zonas
    print(f"\n  ▶ DISTRIBUCIÓN DE ENERGÍA POR ZONA")
    for zona in ['k_corta', 'k_media_corta', 'k_media_larga', 'k_larga']:
        key = f'E_{zona}'
        if key in hm:
            d = hm[key]
            barra = '█' * int(d['pct_E'] / 3)
            print(f"    {zona:<16} {d['media']:>6.1f} ± {d['desv']:>5.1f}"
                  f"  ({d['pct_E']:>4.1f}%)  {barra}")

    # Métricas estructurales
    print(f"\n  ▶ MÉTRICAS ESTRUCTURALES (media ± desv  [min – max])")
    for campo in ['densidad_global', 'racha_max', 'racha_mean',
                  'sim_reversa', 'sim_media_vuelta']:
        if campo in hm:
            d = hm[campo]
            print(f"    {campo:<22} {d['media']:>7.4f} ± {d['desv']:.4f}"
                  f"  [{d['min']:.3f} – {d['max']:.3f}]")

    # Perfil C_k
    print(f"\n  ▶ PERFIL PROMEDIO DE AUTOCORRELACIONES (C_1 a C_10)")
    C = hm.get('C_perfil', {})
    for k in range(1, 11):
        key = f'C_{k}'
        if key in C:
            val = C[key]['media']
            bar = ('▓' if val < 0 else '░') * min(int(abs(val)), 20)
            print(f"    C_{k:<2}  {val:>+6.2f} ± {C[key]['desv']:.2f}  {bar}")

    # Correlaciones
    if corrs:
        print(f"\n  ▶ CORRELACIÓN CON ENERGÍA  (r negativo = predice E baja)")
        for campo, r in list(corrs.items())[:8]:
            signo = '↓E' if r < -0.1 else '↑E' if r > 0.1 else ' ~'
            barra = '█' * int(abs(r) * 20)
            print(f"    {campo:<25} r={r:>+6.3f}  {signo}  {barra}")

    # Por nivel
    if por_nivel:
        print(f"\n  ▶ EVOLUCIÓN POR NIVEL DE ENERGÍA")
        print(f"    {'Nivel':<12} {'N':>4}  {'E_media':>8}  "
              f"{'racha_max':>9}  {'antisim':>7}")
        for nombre, d in por_nivel.items():
            print(f"    {nombre:<12} {d['n']:>4}  {d['E_media']:>8.1f}  "
                  f"{d['racha_max_media']:>9.2f}  "
                  f"{d['antisim_count']:>4}/{d['n']}")

    print(f"\n{'═'*60}")


def guardar_atlas(hm, corrs, por_nivel):
    atlas = {'N': N, 'ts': time.strftime("%Y-%m-%d %H:%M:%S"),
             'huella_media_global': hm,
             'correlaciones_con_E': corrs,
             'por_nivel': por_nivel}
    path = os.path.join(DIR, f'atlas_N{N}.json')
    with open(path, 'w') as f:
        json.dump(atlas, f, indent=2)
    print(f"\n  Atlas guardado en {path}")


if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════╗")
    print("║  EXPERIMENTO 3 — Atlas Estructural LABS             ║")
    print("╚══════════════════════════════════════════════════════╝")

    huellas   = cargar_huellas(N)
    hm        = huella_media(huellas)
    corrs     = analisis_correlaciones(huellas)
    por_nivel = analisis_por_nivel(huellas)

    imprimir_reporte(huellas, hm, corrs, por_nivel)
    guardar_atlas(hm, corrs, por_nivel)

    print(f"\n  Con más huellas el atlas mejora.")
    print(f"  Vuelve a correr este script cuando el motor encuentre récords nuevos.\n")
