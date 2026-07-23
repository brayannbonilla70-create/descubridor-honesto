#!/usr/bin/env python3
"""
visualizar_polar.py — LABS en vivo: el espectro DFT buscando el círculo perfecto.

La matemática: minimizar E = Σ C_k²  ≡  minimizar Σ |S_k|⁴
Por Cauchy-Schwarz, el mínimo se alcanza cuando todos |S_k| = √N  →  círculo perfecto.
El algoritmo transforma una figura irregular en un círculo.

Uso: python visualizar_polar.py [N] [óptimo]
"""
import sys, random, math, threading, queue
import numpy as np
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

sys.path.insert(0, '/home/tvz/descubridor-honesto')
from buscar2 import init_C, delta_flip, aplicar


# ── Parámetros de estilo ──────────────────────────────────────────────────────
BG          = '#030310'
COL_IDEAL   = '#00ff88'
COL_CURR    = '#44aaff'
COL_BEST    = '#ff9900'
COL_KICK    = '#ff2222'
COL_FILL    = '#1a3a88'
COL_FILL_K  = '#882200'


# ── Motor de búsqueda ─────────────────────────────────────────────────────────

def energia_de(s):
    C = init_C(s)
    return sum(C[k]*C[k] for k in range(1, len(s))), C


def perturbar(s, N, rng, estilo):
    base = s[:]
    if estilo in ('bloque', 'hibrido', 'doble_bloque'):
        largo = rng.randint(N//5, N//3)
        ini   = rng.randrange(N - largo + 1)
        for i in range(ini, ini + largo):
            base[i] *= -1
        if estilo == 'hibrido':
            for _ in range(rng.randint(2, 4)):
                base[rng.randrange(N)] *= -1
        return base, ini, ini + largo
    else:
        for _ in range(rng.randint(3, max(4, N//8))):
            base[rng.randrange(N)] *= -1
        return base, -1, -1


estado_q = queue.Queue(maxsize=120)


def motor(N, OPT, rng, max_iters=400000, tandas=300):
    EMIT = 250
    s     = [rng.choice([-1, 1]) for _ in range(N)]
    E, C  = energia_de(s)
    bestE, bests = E, s[:]
    tenure = N // 4
    tabu_h = [-1] * N
    sin, hist = 0, []
    umbral = 4 * N
    tenures = [max(2, N//6), max(2, N//4), max(2, N//3), max(2, N//2)]
    estilos = ['bloque', 'hibrido', 'disperso', 'doble_bloque', 'bloque', 'hibrido']

    for tanda in range(1, tandas + 1):
        tenure = tenures[tanda % len(tenures)]
        tabu_h = [-1] * N
        sin    = 0
        kick   = (-1, -1)

        if tanda % 4 == 0:
            s = [rng.choice([-1, 1]) for _ in range(N)]
        else:
            s, a, b = perturbar(bests, N, rng, estilos[tanda % len(estilos)])
            kick = (a, b)
        E, C = energia_de(s)

        for it in range(max_iters):
            elegido = respaldo = None
            for j in range(N):
                dE, dC = delta_flip(s, C, j)
                if respaldo is None or dE < respaldo[1]:
                    respaldo = (j, dE, dC)
                if (tabu_h[j] <= it or E + dE < bestE) and (elegido is None or dE < elegido[1]):
                    elegido = (j, dE, dC)
            j, dE, dC = elegido or respaldo
            aplicar(s, C, j, dC)
            E += dE
            tabu_h[j] = it + tenure

            if E < bestE:
                bestE, bests = E, s[:]
                hist.append(bestE)
                sin, tenure, kick = 0, tenures[tanda % len(tenures)], (-1, -1)
                if OPT and bestE <= OPT:
                    estado_q.put({'seq': s[:], 'C': C[:], 'E': E, 'bestE': bestE,
                                  'hist': hist[:], 'tanda': tanda, 'kick': (-1,-1), 'fin': True})
                    return
            else:
                sin += 1
                if sin >= umbral:
                    s, a, b = perturbar(bests, N, rng, estilos[tanda % len(estilos)])
                    kick = (a, b)
                    E, C = energia_de(s)
                    tabu_h = [-1] * N
                    sin    = 0
                    tenure = min(N // 2, tenure + 2)

            if it % EMIT == 0:
                try:
                    estado_q.put_nowait({'seq': s[:], 'C': C[:], 'E': E, 'bestE': bestE,
                                         'hist': hist[:], 'tanda': tanda,
                                         'kick': kick, 'fin': False})
                except queue.Full:
                    pass

    estado_q.put({'seq': bests, 'C': init_C(bests), 'E': bestE, 'bestE': bestE,
                  'hist': hist[:], 'tanda': tandas, 'kick': (-1,-1), 'fin': True})


# ── DFT normalizada ───────────────────────────────────────────────────────────

def dft_norm(seq):
    """Devuelve (ángulos, magnitudes normalizadas). Ideal = 1.0 para todos."""
    S    = np.fft.fft(np.array(seq, dtype=float))
    mags = np.abs(S) / math.sqrt(len(seq))          # normalizado: ideal → 1.0
    angs = np.linspace(0, 2 * math.pi, len(seq), endpoint=False)
    return angs, mags


def cerrar(angs, mags):
    """Cierra la curva polar repitiendo el primer punto."""
    return np.append(angs, angs[0]), np.append(mags, mags[0])


# ── UI ────────────────────────────────────────────────────────────────────────

def construir_ui(N, OPT):
    fig = plt.figure(figsize=(14, 8), facecolor=BG)
    fig.suptitle(
        f'LABS  N={N}   buscando el círculo perfecto  —  objetivo E≤{OPT}  F≥{N*N/(2*OPT):.3f}',
        color='#b0b8ff', fontsize=12, fontweight='bold', y=0.97)

    gs = fig.add_gridspec(3, 2,
                          width_ratios=[1.7, 1],
                          left=0.04, right=0.97,
                          top=0.93, bottom=0.06,
                          hspace=0.55, wspace=0.28)

    ax_p  = fig.add_subplot(gs[:, 0], projection='polar')   # polar (grande)
    ax_s  = fig.add_subplot(gs[0, 1])                        # secuencia
    ax_c  = fig.add_subplot(gs[1, 1])                        # autocorrelación
    ax_h  = fig.add_subplot(gs[2, 1])                        # historial E

    # ── Polar ─────────────────────────────────────────────────────────────────
    ax_p.set_facecolor('#04041a')
    ax_p.grid(color='#0e1840', linewidth=0.5)
    ax_p.tick_params(colors='#223366', labelsize=6)
    for sp in ax_p.spines.values(): sp.set_color('#0e1840')
    ax_p.set_ylim(0, 2.6)
    ax_p.set_title('  |S_k| / √N   (ideal = círculo de radio 1)',
                   color='#7788bb', fontsize=8, pad=14)

    # Círculo ideal permanente
    t_circ = np.linspace(0, 2*math.pi, 360)
    ax_p.plot(t_circ, np.ones(360), color=COL_IDEAL, lw=1.3,
              ls='--', alpha=0.7, label='ideal  r=1', zorder=5)
    ax_p.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1),
                fontsize=7, facecolor='#050520', labelcolor='#88cc88', framealpha=0.6)

    angs0, mags0 = dft_norm([1] * N)
    ac0, mc0 = cerrar(angs0, mags0)

    fill_ref  = [ax_p.fill(ac0, mc0, color=COL_FILL,  alpha=0.30, zorder=2)[0]]
    line_curr, = ax_p.plot(ac0, mc0, color=COL_CURR, lw=1.6, zorder=4)
    line_best, = ax_p.plot(ac0, mc0, color=COL_BEST, lw=0.9, ls=':', alpha=0.6, zorder=3)

    txt_info = ax_p.text(0.5, -0.10, '', transform=ax_p.transAxes,
                          color='#ddeeff', fontsize=9, ha='center',
                          fontfamily='monospace',
                          bbox=dict(facecolor='#040418', alpha=0.85, pad=5))

    # ── Secuencia ─────────────────────────────────────────────────────────────
    ax_s.set_facecolor('#0d0d2b')
    ax_s.set_xlim(-0.5, N-0.5); ax_s.set_ylim(-0.1, 1.1)
    ax_s.set_yticks([])
    ax_s.tick_params(colors='#556', labelsize=6)
    ax_s.set_title('+1 azul  /  −1 naranja  /  kick rojo', color='#7788bb', fontsize=7, pad=3)
    for sp in ax_s.spines.values(): sp.set_color('#1a1a44')
    rects = ax_s.bar(range(N), [1]*N, color='#223366', width=0.9, align='center')

    # ── Autocorrelación ───────────────────────────────────────────────────────
    ax_c.set_facecolor('#04041a')
    ax_c.axhline(0, color=COL_IDEAL, lw=0.6, ls='--', alpha=0.4)
    ax_c.set_title('C_k  (terreno aplazándose → E mínima)', color='#7788bb', fontsize=7, pad=3)
    ax_c.tick_params(colors='#556', labelsize=6)
    for sp in ax_c.spines.values(): sp.set_color('#1a1a44')
    ks = np.arange(1, N)
    corr_curr, = ax_c.plot(ks, np.zeros(N-1), color='#6688ff', lw=1.0)
    corr_best, = ax_c.plot(ks, np.zeros(N-1), color=COL_BEST,  lw=0.7, ls=':', alpha=0.5)

    # ── Historial ─────────────────────────────────────────────────────────────
    ax_h.set_facecolor('#0d0d1e')
    ax_h.set_title('E a lo largo del tiempo', color='#7788bb', fontsize=7, pad=3)
    ax_h.tick_params(colors='#556', labelsize=6)
    for sp in ax_h.spines.values(): sp.set_color('#1a1a44')
    if OPT:
        ax_h.axhline(OPT, color=COL_IDEAL, lw=0.8, ls='--', alpha=0.6,
                     label=f'óptimo {OPT}')
        ax_h.legend(fontsize=6, facecolor='#050520', labelcolor='#88cc88', framealpha=0.6)
    hist_line, = ax_h.plot([], [], color='#ffbb33', lw=1.5, marker='o', ms=2)
    ax_h.set_xlim(0, 10); ax_h.set_ylim(0, N*N//4)

    # ── Estado de animación ───────────────────────────────────────────────────
    st = {
        'cur':       np.ones(N),          # magnitudes actuales (interpoladas)
        'tgt':       np.ones(N),          # magnitudes objetivo
        'best':      np.ones(N),          # magnitudes de la mejor solución
        'best_C':    np.zeros(N-1),
        'kick_t':    0,                   # contador frames para efecto kick
        'terminado': False,
    }

    def update(_):
        if st['terminado']:
            return

        # Leer último dato disponible
        dato = None
        while True:
            try:    dato = estado_q.get_nowait()
            except queue.Empty: break

        if dato is not None:
            seq    = dato['seq']
            C      = dato['C']
            E      = dato['E']
            bestE  = dato['bestE']
            hist   = dato['hist']
            tanda  = dato['tanda']
            ka, kb = dato['kick']

            _, new_mags = dft_norm(seq)
            st['tgt'] = new_mags

            if hist and E == hist[-1]:
                st['best']   = new_mags.copy()
                st['best_C'] = np.array([C[k] for k in range(1, N)], dtype=float)

            if ka >= 0:
                st['kick_t'] = 10

            # Secuencia
            for i, rect in enumerate(rects):
                en_kick = (ka >= 0 and ka <= i < kb)
                rect.set_color(COL_KICK if en_kick
                               else ('#4488ff' if seq[i] > 0 else '#ff8800'))

            # Autocorrelación
            Cv = np.array([C[k] for k in range(1, N)], dtype=float)
            corr_curr.set_ydata(Cv)
            corr_best.set_ydata(st['best_C'])
            mc = max(abs(Cv).max(), 1)
            ax_c.set_ylim(-mc*1.3, mc*1.3)

            # Historial
            if hist:
                hist_line.set_data(range(len(hist)), hist)
                ax_h.set_xlim(0, max(10, len(hist)+1))
                mn = min(hist)*0.9
                mx = max(hist[0]*1.05, OPT*1.2 if OPT else hist[0]*1.1)
                ax_h.set_ylim(mn, mx)

            # Texto
            F  = N*N/(2.0*E)     if E    > 0 else 0
            Fb = N*N/(2.0*bestE) if bestE > 0 else 0
            txt_info.set_text(
                f'E = {E:>4d}   F = {F:.3f}     tanda {tanda}\n'
                f'mejor E = {bestE:>4d}   F = {Fb:.3f}'
                + (f'   objetivo {OPT}' if OPT else ''))

            if dato.get('fin'):
                st['terminado'] = True
                fig.suptitle(
                    f'LABS  N={N}   ¡CÍRCULO ALCANZADO!   E={bestE}   F={N*N/(2.0*bestE):.4f}',
                    color=COL_IDEAL, fontsize=13, fontweight='bold', y=0.97)

        # Interpolación suave (lerp)
        alpha = 0.15
        st['cur'] = (1 - alpha) * st['cur'] + alpha * st['tgt']

        ac, mc = cerrar(np.linspace(0, 2*math.pi, N, endpoint=False), st['cur'])
        ab, mb = cerrar(np.linspace(0, 2*math.pi, N, endpoint=False), st['best'])

        # Actualizar líneas
        line_curr.set_data(ac, mc)
        line_best.set_data(ab, mb)

        # Actualizar relleno (remove + re-add)
        fill_ref[0].remove()
        col = COL_FILL_K if st['kick_t'] > 0 else COL_FILL
        alp = 0.45 if st['kick_t'] > 0 else 0.28
        fill_ref[0] = ax_p.fill(ac, mc, color=col, alpha=alp, zorder=2)[0]
        if st['kick_t'] > 0:
            st['kick_t'] -= 1

    ani = FuncAnimation(fig, update, interval=50, cache_frame_data=False)
    return fig, ani


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    N   = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    OPT = int(sys.argv[2]) if len(sys.argv) > 2 else 218

    rng = random.Random(42)
    threading.Thread(target=motor, args=(N, OPT, rng), daemon=True).start()

    fig, ani = construir_ui(N, OPT)
    plt.show()


if __name__ == '__main__':
    main()
