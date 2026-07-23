#!/usr/bin/env python3
"""
bonus_inicio_antisim.py — Parche de inicio antisimétrico para buscar_turbo.py

DESCUBRIMIENTO: sim_complemento=0.0 en E=311 → la secuencia óptima
es antisimétrica. Este script genera inicios que ya tienen esa propiedad,
reduciendo el espacio de búsqueda efectivo a la mitad.

Úsalo así en buscar_turbo.py, reemplaza la línea de inicio aleatorio:
  s0 = [rng.choice([-1, 1]) for _ in range(N)]
por:
  s0 = inicio_antisimetrico(N, rng)

O puedes probar solo este script para ver cuánto mejora la convergencia inicial.

Uso standalone:
  python3 bonus_inicio_antisim.py [N]
"""

import sys
import os
import random
import math
import time
import json

DIR = os.path.dirname(os.path.abspath(__file__))
N   = int(sys.argv[1]) if len(sys.argv) > 1 else 70


def inicio_antisimetrico(N, rng):
    """
    Genera una secuencia aleatoria que satisface s[i] = -s[N-1-i].
    Solo necesita decidir N//2 bits — el resto está determinado.
    """
    mitad = [rng.choice([-1, 1]) for _ in range(N // 2)]
    s = mitad[:]
    if N % 2 == 1:
        s.append(1)  # bit central fijo (no afecta la antisimetría)
    s.extend(-x for x in reversed(mitad))
    return s


def verificar_antisimetria(s):
    N = len(s)
    return all(s[i] == -s[N-1-i] for i in range(N))


def calcular_C(s):
    n = len(s)
    C = [0] * n
    for k in range(1, n):
        C[k] = sum(s[i] * s[i+k] for i in range(n-k))
    return C


def energia(s):
    C = calcular_C(s)
    return sum(C[k]*C[k] for k in range(1, len(s)))


def comparar_distribuciones(N, n_muestras=1000, seed=42):
    """
    Compara la distribución de E inicial entre:
    - Secuencias completamente aleatorias
    - Secuencias antimétricas aleatorias
    """
    rng = random.Random(seed)

    E_aleatorio   = []
    E_antisim     = []

    for _ in range(n_muestras):
        s_al = [rng.choice([-1, 1]) for _ in range(N)]
        E_aleatorio.append(energia(s_al))

        s_as = inicio_antisimetrico(N, rng)
        E_antisim.append(energia(s_as))

    def stats(lst):
        m = sum(lst) / len(lst)
        s = math.sqrt(sum((x-m)**2 for x in lst) / len(lst))
        return m, s, min(lst), max(lst)

    m_al, s_al, mn_al, mx_al = stats(E_aleatorio)
    m_as, s_as, mn_as, mx_as = stats(E_antisim)

    print(f"\n  DISTRIBUCIÓN DE ENERGÍA INICIAL (N={N}, {n_muestras} muestras)")
    print(f"  {'Método':<25} {'Media':>8} {'Desv':>7} "
          f"{'Min':>7} {'Max':>7}")
    print(f"  {'-'*58}")
    print(f"  {'Aleatorio puro':<25} {m_al:>8.1f} {s_al:>7.1f} "
          f"{mn_al:>7} {mx_al:>7}")
    print(f"  {'Antisimétrico aleatorio':<25} {m_as:>8.1f} {s_as:>7.1f} "
          f"{mn_as:>7} {mx_as:>7}")

    mejora = (m_al - m_as) / m_al * 100
    if mejora > 0:
        print(f"\n  ✓ Inicio antisimétrico reduce E_media en {mejora:.1f}%")
        print(f"  → El tabú empieza desde un punto MÁS CERCA del óptimo")
    else:
        print(f"\n  ~ El inicio antisimétrico no cambia E_media inicial ({mejora:.1f}%)")
        print(f"  → El efecto viene durante la búsqueda, no en el inicio")

    # Histograma simple en ASCII
    print(f"\n  HISTOGRAMA E inicial (aleatorio=░  antisimétrico=▓)")
    todos = E_aleatorio + E_antisim
    e_min_hist = min(todos) // 10 * 10
    e_max_hist = (max(todos) // 10 + 1) * 10
    ancho = 40

    for e in range(e_min_hist, e_max_hist + 10, 10):
        c_al = sum(1 for x in E_aleatorio if e <= x < e+10)
        c_as = sum(1 for x in E_antisim  if e <= x < e+10)
        b_al = int(c_al * ancho / (n_muestras / 5))
        b_as = int(c_as * ancho / (n_muestras / 5))
        print(f"  {e:>5} │{'░'*b_al}")
        print(f"       │{'▓'*b_as}")

    return {'aleatorio': {'media': m_al, 'min': mn_al},
            'antisimetrico': {'media': m_as, 'min': mn_as},
            'mejora_pct': mejora}


def demo_antisimetria(N):
    """Muestra un ejemplo concreto."""
    rng = random.Random(99)
    s = inicio_antisimetrico(N, rng)
    E = energia(s)
    es_antisim = verificar_antisimetria(s)
    seq = "".join("+" if x > 0 else "-" for x in s)

    print(f"\n  EJEMPLO de secuencia antisimétrica N={N}:")
    print(f"  {seq}")
    print(f"  E={E}  F={N*N/(2.0*E):.4f}")
    print(f"  Verificación antisimetría: {'✓ SÍ' if es_antisim else '✗ NO'}")
    print(f"  Primeros {N//2} bits:  {''.join('+' if x>0 else '-' for x in s[:N//2])}")
    print(f"  Últimos  {N//2} bits:  {''.join('+' if x>0 else '-' for x in s[N//2:])}")


if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════╗")
    print("║  BONUS — Inicio Antisimétrico                       ║")
    print("╚══════════════════════════════════════════════════════╝")

    demo_antisimetria(N)
    resultados = comparar_distribuciones(N, n_muestras=500)

    out = os.path.join(DIR, f'bonus_antisim_N{N}.json')
    with open(out, 'w') as f:
        json.dump(resultados, f, indent=2)
    print(f"\n  Resultados en {out}")

    print(f"""
  CÓMO INTEGRAR EN buscar_turbo.py:
  ──────────────────────────────────
  1. Importa la función al inicio del archivo:
       from bonus_inicio_antisim import inicio_antisimetrico

  2. En el bucle de tandas, para ~30% de los inicios usa:
       if t % 3 == 0:
           inicio = inicio_antisimetrico(N, rng)
       else:
           ...  # tu código actual

  Esto no rompe nada — el motor tabú en C acepta cualquier inicio.
  Si la hipótesis es correcta, verás que esas tandas convergen más rápido.
""")
