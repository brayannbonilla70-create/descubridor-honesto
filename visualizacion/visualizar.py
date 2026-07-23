#!/usr/bin/env python3
"""
visualizar.py — LABS vivo: el algoritmo resolviendo en tiempo real.

Tres paneles:
  1. Secuencia viva: los N bits (+1/-1) con animación al flip y al kick.
  2. Paisaje de autocorrelaciones: C_k como terreno que se aplana hacia E=0.
  3. Curva de energía: E e historial de mejoras.

Uso: python visualizar.py [N] [óptimo]
  Ej: python visualizar.py 60 218
"""
import sys
import random
import math
import threading
import queue
import time
import numpy as np
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation
from matplotlib.collections import LineCollection

sys.path.insert(0, '/home/tvz/descubridor-honesto')
from buscar2 import init_C, delta_flip, aplicar


# ── Parámetros ────────────────────────────────────────────────────────────────
N_DEFAULT   = 60
OPT_DEFAULT = 218

# ── Cola de comunicación hilo→UI ──────────────────────────────────────────────
estado_q = queue.Queue(maxsize=60)


# ── Motor de búsqueda (corre en hilo separado) ────────────────────────────────

def energia_de(s):
    C = init_C(s)
    return sum(C[k] * C[k] for k in range(1, len(s))), C


def perturbar_bloque(s, N, rng):
    base = s[:]
    largo = rng.randint(N // 5, N // 3)
    inicio = rng.randrange(N - largo + 1)
    for i in range(inicio, inicio + largo):
        base[i] *= -1
    return base, inicio, inicio + largo


def perturbar_disperso(s, N, rng):
    base = s[:]
    n = rng.randint(3, max(4, N // 8))
    for _ in range(n):
        base[rng.randrange(N)] *= -1
    return base, -1, -1


def motor(N, OPT, rng, max_iters_tanda=400000, tandas=300):
    """Búsqueda tabú v3 que emite estado a la cola cada ~500 iters."""
    EMIT_CADA = 500

    s = [rng.choice([-1, 1]) for _ in range(N)]
    E, C = energia_de(s)
    bestE, bests, bestC = E, s[:], C[:]

    tenure_base = N // 4
    tenure = tenure_base
    tabu_h = [-1] * N
    sin = 0
    umbral = 4 * N

    estilos = ['bloque', 'hibrido', 'disperso', 'doble_bloque', 'bloque', 'hibrido']
    tenures = [max(2, N // 6), max(2, N // 4), max(2, N // 3), max(2, N // 2)]

    historial_E = []
    tanda = 0
    kick_rango = (-1, -1)

    for tanda in range(1, tandas + 1):
        tenure_base = tenures[tanda % len(tenures)]
        tenure = tenure_base
        tabu_h = [-1] * N
        sin = 0
        kick_rango = (-1, -1)

        # elegir inicio para esta tanda
        if tanda % 4 == 0:
            s = [rng.choice([-1, 1]) for _ in range(N)]
        else:
            kick_estilo = estilos[tanda % len(estilos)]
            if kick_estilo in ('bloque', 'hibrido', 'doble_bloque'):
                s, a, b = perturbar_bloque(bests, N, rng)
                kick_rango = (a, b)
            else:
                s, _, _ = perturbar_disperso(bests, N, rng)
        E, C = energia_de(s)

        for it in range(max_iters_tanda):
            elegido = None
            respaldo = None
            for j in range(N):
                dE, dC = delta_flip(s, C, j)
                if respaldo is None or dE < respaldo[1]:
                    respaldo = (j, dE, dC)
                if ((tabu_h[j] <= it) or (E + dE < bestE)) and (elegido is None or dE < elegido[1]):
                    elegido = (j, dE, dC)
            j, dE, dC = elegido if elegido else respaldo
            aplicar(s, C, j, dC)
            E += dE
            tabu_h[j] = it + tenure

            if E < bestE:
                bestE, bests, bestC = E, s[:], C[:]
                sin = 0
                tenure = tenure_base
                historial_E.append(bestE)
                kick_rango = (-1, -1)
                if OPT is not None and bestE <= OPT:
                    estado_q.put({
                        'seq': s[:], 'C': C[:], 'E': E, 'bestE': bestE,
                        'tanda': tanda, 'it': it, 'historial': historial_E[:],
                        'tabu': tabu_h[:], 'iter_total': it,
                        'kick_rango': (-1, -1), 'fin': True
                    })
                    return
            else:
                sin += 1
                if sin >= umbral:
                    kick_estilo = estilos[tanda % len(estilos)]
                    if kick_estilo in ('bloque', 'hibrido'):
                        s, a, b = perturbar_bloque(bests, N, rng)
                        kick_rango = (a, b)
                    else:
                        s, _, _ = perturbar_disperso(bests, N, rng)
                    E, C = energia_de(s)
                    tabu_h = [-1] * N
                    sin = 0
                    tenure = min(N // 2, tenure + 2)

            if it % EMIT_CADA == 0:
                try:
                    estado_q.put_nowait({
                        'seq': s[:], 'C': C[:], 'E': E, 'bestE': bestE,
                        'tanda': tanda, 'it': it, 'historial': historial_E[:],
                        'tabu': tabu_h[:], 'iter_total': it,
                        'kick_rango': kick_rango, 'fin': False
                    })
                except queue.Full:
                    pass

    estado_q.put({'fin': True, 'bestE': bestE, 'seq': bests,
                  'C': bestC, 'E': bestE, 'tanda': tanda,
                  'historial': historial_E[:], 'it': 0,
                  'tabu': [-1]*N, 'iter_total': 0,
                  'kick_rango': (-1, -1)})


# ── UI ────────────────────────────────────────────────────────────────────────

def construir_ui(N, OPT):
    fig = plt.figure(figsize=(14, 8), facecolor='#0a0a1a')
    fig.suptitle(f'LABS  N={N}  —  Buscando E≤{OPT}  (F≥{N*N/(2.0*OPT):.3f})',
                 color='#e0e0ff', fontsize=13, fontweight='bold', y=0.97)

    gs = fig.add_gridspec(3, 1, hspace=0.45,
                          top=0.92, bottom=0.07, left=0.07, right=0.97,
                          height_ratios=[1.2, 2.5, 1.5])

    # ── Panel 1: secuencia ────────────────────────────────────────────────────
    ax_seq = fig.add_subplot(gs[0])
    ax_seq.set_facecolor('#0d0d2b')
    ax_seq.set_xlim(-0.5, N - 0.5)
    ax_seq.set_ylim(-0.1, 1.1)
    ax_seq.set_yticks([])
    ax_seq.tick_params(colors='#888', labelsize=7)
    ax_seq.set_title('Secuencia  (+1 = azul  /  −1 = naranja  /  kick = rojo)',
                     color='#aaaacc', fontsize=8, pad=3)
    for sp in ax_seq.spines.values():
        sp.set_color('#333366')

    rects_seq = ax_seq.bar(range(N), [1] * N, color='#334477',
                           width=0.9, align='center')

    # ── Panel 2: paisaje de autocorrelaciones ─────────────────────────────────
    ax_land = fig.add_subplot(gs[1])
    ax_land.set_facecolor('#050518')
    ax_land.set_xlim(1, N - 1)
    ax_land.set_ylim(-N, N)
    ax_land.axhline(0, color='#00ff88', linewidth=0.8, linestyle='--', alpha=0.5)
    ax_land.set_title('Paisaje de autocorrelaciones  C_k  (aplánandose → E mínima)',
                      color='#aaaacc', fontsize=8, pad=3)
    ax_land.set_xlabel('lag  k', color='#888', fontsize=7)
    ax_land.set_ylabel('C_k', color='#888', fontsize=7)
    ax_land.tick_params(colors='#666', labelsize=7)
    for sp in ax_land.spines.values():
        sp.set_color('#1a1a44')

    ks = np.arange(1, N)
    Czero = np.zeros(N - 1)
    land_fill = ax_land.fill_between(ks, Czero, Czero,
                                     where=Czero >= 0,
                                     color='#2266cc', alpha=0.6, interpolate=True)
    land_fill_neg = ax_land.fill_between(ks, Czero, Czero,
                                         where=Czero < 0,
                                         color='#cc4422', alpha=0.6, interpolate=True)
    land_line, = ax_land.plot(ks, Czero, color='#88aaff', linewidth=1.0)
    land_best_line, = ax_land.plot(ks, Czero, color='#00ffaa',
                                   linewidth=0.8, linestyle=':', alpha=0.6,
                                   label='mejor global')
    ax_land.legend(loc='upper right', fontsize=7,
                   facecolor='#0a0a2a', labelcolor='#aaaacc', framealpha=0.7)

    txt_E = ax_land.text(0.02, 0.95, '', transform=ax_land.transAxes,
                         color='#ffffff', fontsize=9, va='top',
                         fontfamily='monospace',
                         bbox=dict(facecolor='#0a0a2a', alpha=0.7, pad=3))

    # ── Panel 3: curva de energía ──────────────────────────────────────────────
    ax_hist = fig.add_subplot(gs[2])
    ax_hist.set_facecolor('#0d0d1e')
    ax_hist.set_title('Historial de mejoras  E',
                      color='#aaaacc', fontsize=8, pad=3)
    ax_hist.set_xlabel('mejora #', color='#888', fontsize=7)
    ax_hist.set_ylabel('E', color='#888', fontsize=7)
    ax_hist.tick_params(colors='#666', labelsize=7)
    for sp in ax_hist.spines.values():
        sp.set_color('#1a1a44')
    if OPT is not None:
        ax_hist.axhline(OPT, color='#00ff88', linewidth=1.0,
                        linestyle='--', alpha=0.6, label=f'óptimo {OPT}')
        ax_hist.legend(loc='upper right', fontsize=7,
                       facecolor='#0a0a2a', labelcolor='#aaaacc', framealpha=0.7)
    hist_line, = ax_hist.plot([], [], color='#ffaa00', linewidth=1.5, marker='o',
                              markersize=2)
    ax_hist.set_ylim(0, N * N // 4)
    ax_hist.set_xlim(0, 10)

    estado = {
        'ultimo': None,
        'bestC': [0] * N,
        'terminado': False,
    }

    def update(_frame):
        if estado['terminado']:
            return

        # Vaciar la cola, quedarnos con el más reciente
        dato = None
        while True:
            try:
                dato = estado_q.get_nowait()
            except queue.Empty:
                break

        if dato is None:
            return
        estado['ultimo'] = dato

        if dato.get('fin'):
            estado['terminado'] = True
            fig.suptitle(
                f'LABS  N={N}  —  ¡LISTO!  E={dato["bestE"]}  '
                f'F={(N*N)/(2.0*dato["bestE"]):.4f}',
                color='#00ff88', fontsize=13, fontweight='bold', y=0.97)

        seq  = dato['seq']
        C    = dato['C']
        E    = dato['E']
        bestE = dato['bestE']
        hist = dato['historial']
        tabu_h = dato['tabu']
        it    = dato['it']
        kick_a, kick_b = dato['kick_rango']
        tanda = dato['tanda']

        # Actualizar bestC si mejoramos
        if not estado['bestC'] or (hist and E == hist[-1]):
            estado['bestC'] = C[:]

        # ── Panel 1: secuencia ────────────────────────────────────────────────
        for i, rect in enumerate(rects_seq):
            in_kick = (kick_a >= 0) and (kick_a <= i < kick_b)
            in_tabu = (tabu_h[i] > it)
            if in_kick:
                col = '#ff3333'
            elif seq[i] > 0:
                col = '#4488ff' if not in_tabu else '#2244aa'
            else:
                col = '#ff8800' if not in_tabu else '#884400'
            rect.set_color(col)

        # ── Panel 2: paisaje ──────────────────────────────────────────────────
        Cvals = np.array([C[k] for k in range(1, N)], dtype=float)
        Cbest = np.array([estado['bestC'][k] for k in range(1, N)], dtype=float)

        land_line.set_ydata(Cvals)
        land_best_line.set_ydata(Cbest)

        # Refrescar fill_between (hay que recrearlos)
        for coll in list(ax_land.collections):
            coll.remove()
        ax_land.fill_between(ks, 0, Cvals, where=Cvals >= 0,
                             color='#2266cc', alpha=0.55, interpolate=True)
        ax_land.fill_between(ks, 0, Cvals, where=Cvals < 0,
                             color='#cc4422', alpha=0.55, interpolate=True)

        F = (N * N) / (2.0 * E) if E > 0 else float('inf')
        Fbest = (N * N) / (2.0 * bestE) if bestE > 0 else float('inf')
        opt_str = f'  óptimo={OPT}' if OPT else ''
        txt_E.set_text(
            f'E actual = {E}   F = {F:.3f}\n'
            f'E mejor  = {bestE}   F = {Fbest:.3f}{opt_str}\n'
            f'tanda {tanda}  iter {it:,}'
        )

        # escala dinámica del eje y del paisaje
        maxC = max(abs(Cvals).max(), abs(Cbest).max(), 1)
        ax_land.set_ylim(-maxC * 1.3, maxC * 1.3)

        # ── Panel 3: historial ────────────────────────────────────────────────
        if hist:
            xs = list(range(len(hist)))
            hist_line.set_data(xs, hist)
            ax_hist.set_xlim(0, max(10, len(hist) + 1))
            minH = min(hist) * 0.9
            maxH = max(hist[0] * 1.05, (OPT * 1.3 if OPT else hist[0] * 1.1))
            ax_hist.set_ylim(minH, maxH)

    ani = FuncAnimation(fig, update, interval=80, cache_frame_data=False)
    return fig, ani


def main():
    N   = int(sys.argv[1]) if len(sys.argv) > 1 else N_DEFAULT
    OPT = int(sys.argv[2]) if len(sys.argv) > 2 else OPT_DEFAULT

    rng = random.Random(42)

    hilo = threading.Thread(target=motor, args=(N, OPT, rng), daemon=True)
    hilo.start()

    fig, ani = construir_ui(N, OPT)
    plt.show()


if __name__ == '__main__':
    main()
