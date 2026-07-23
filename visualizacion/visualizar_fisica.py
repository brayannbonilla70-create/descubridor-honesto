#!/usr/bin/env python3
"""
visualizar_fisica.py  —  LABS como física de espines vivos  (v2)

Modelo de Bernasconi: N espines (+1/−1) en un anillo emiten ondas en 2D.
La interferencia de todas las ondas dibuja el estado del sistema:

  E alto  → sistema caliente, caótico  (spin glass desordenado)
  E bajo  → sistema frío, simétrico    (estado casi ordenado)

Protagonistas:
  · Domain walls   — interfaces entre dominios, portadores de energía
  · Temperatura    — sube en cada kick, baja cuando el sistema mejora
  · Figura polar   — el espectro DFT convergiendo al círculo perfecto

Truco: field(t) = A·cos(ωt) + B·sin(ωt)
A y B solo se actualizan cuando la secuencia cambia → ondas gratis.

Uso:  python visualizar_fisica.py [N] [óptimo]
"""
import sys, random, math, threading, queue
import numpy as np
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, '/home/tvz/descubridor-honesto')
from buscar2 import init_C, delta_flip, aplicar


# ── Colores ───────────────────────────────────────────────────────────────────
BG       = '#000008'
C_POS    = '#00ccff'
C_NEG    = '#ff3399'
C_WALL   = '#ffee44'
C_IDEAL  = '#00ff88'
C_KICK   = '#ffffff'

CMAP_FIELD = LinearSegmentedColormap.from_list('neon', [
    (0.00, (0.70, 0.00, 1.00)),
    (0.28, (0.04, 0.00, 0.18)),
    (0.50, (0.00, 0.00, 0.00)),
    (0.72, (0.00, 0.08, 0.12)),
    (1.00, (0.00, 0.90, 0.90)),
])


# ── Motor tabú v3 ─────────────────────────────────────────────────────────────

def energia_de(s):
    C = init_C(s)
    return sum(C[k]*C[k] for k in range(1, len(s))), C

def perturbar(s, N, rng, estilo):
    base = s[:]
    if estilo in ('bloque', 'hibrido'):
        largo = rng.randint(N//5, N//3)
        ini   = rng.randrange(N - largo + 1)
        for i in range(ini, ini+largo): base[i] *= -1
        if estilo == 'hibrido':
            for _ in range(rng.randint(2, 4)): base[rng.randrange(N)] *= -1
        return base, ini, ini+largo
    else:
        for _ in range(rng.randint(3, max(4, N//8))): base[rng.randrange(N)] *= -1
        return base, -1, -1

estado_q = queue.Queue(maxsize=120)

def motor(N, OPT, rng, max_iters=400000, tandas=300):
    EMIT    = 200
    s       = [rng.choice([-1,1]) for _ in range(N)]
    E, C    = energia_de(s)
    bestE, bests = E, s[:]
    tenure  = N//4
    tabu_h  = [-1]*N
    sin, hist = 0, []
    umbral  = 4*N
    tenures = [max(2,N//6), max(2,N//4), max(2,N//3), max(2,N//2)]
    estilos = ['bloque','hibrido','disperso','doble_bloque','bloque','hibrido']

    for tanda in range(1, tandas+1):
        tenure = tenures[tanda % len(tenures)]
        tabu_h = [-1]*N; sin = 0; kick = (-1,-1)
        if tanda % 4 == 0:
            s = [rng.choice([-1,1]) for _ in range(N)]
        else:
            s, a, b = perturbar(bests, N, rng, estilos[tanda % len(estilos)])
            kick = (a, b)
        E, C = energia_de(s)

        for it in range(max_iters):
            elegido = respaldo = None
            for j in range(N):
                dE, dC = delta_flip(s, C, j)
                if respaldo is None or dE < respaldo[1]: respaldo=(j,dE,dC)
                if (tabu_h[j]<=it or E+dE<bestE) and (elegido is None or dE<elegido[1]):
                    elegido=(j,dE,dC)
            j,dE,dC = elegido or respaldo
            aplicar(s, C, j, dC); E += dE; tabu_h[j] = it+tenure

            if E < bestE:
                bestE, bests = E, s[:]
                hist.append(bestE); sin=0
                tenure=tenures[tanda%len(tenures)]; kick=(-1,-1)
                if OPT and bestE <= OPT:
                    estado_q.put({'seq':s[:],'C':C[:],'E':E,'bestE':bestE,
                                  'hist':hist[:],'tanda':tanda,'kick':(-1,-1),'fin':True})
                    return
            else:
                sin += 1
                if sin >= umbral:
                    s,a,b = perturbar(bests, N, rng, estilos[tanda%len(estilos)])
                    kick=(a,b); E,C=energia_de(s)
                    tabu_h=[-1]*N; sin=0; tenure=min(N//2, tenure+2)

            if it % EMIT == 0:
                try:
                    estado_q.put_nowait({'seq':s[:],'C':C[:],'E':E,'bestE':bestE,
                                         'hist':hist[:],'tanda':tanda,'kick':kick,'fin':False})
                except queue.Full: pass

    estado_q.put({'seq':bests,'C':init_C(bests),'E':bestE,'bestE':bestE,
                  'hist':hist[:],'tanda':tandas,'kick':(-1,-1),'fin':True})


# ── Física del campo ──────────────────────────────────────────────────────────
GRID  = 280
ALPHA = 2.6
K_W   = math.pi * 2.9
OMEGA = 1.5

def precomputar(N):
    r_spin = 0.78
    angles = np.linspace(0, 2*math.pi, N, endpoint=False)
    sx = (r_spin * np.cos(angles)).astype(np.float32)
    sy = (r_spin * np.sin(angles)).astype(np.float32)

    lim = 1.25
    x = np.linspace(-lim, lim, GRID, dtype=np.float32)
    y = np.linspace(-lim, lim, GRID, dtype=np.float32)
    X, Y = np.meshgrid(x, y)

    dist = np.sqrt((X[None]-sx[:,None,None])**2 +
                   (Y[None]-sy[:,None,None])**2).astype(np.float32)
    amp  = np.exp(-dist * ALPHA).astype(np.float32)
    cosM = (amp * np.cos(dist * K_W)).astype(np.float32)
    sinM = (amp * np.sin(dist * K_W)).astype(np.float32)
    mask = (X**2 + Y**2 > 1.21**2)
    return sx, sy, cosM, sinM, mask

def AB_de_seq(seq, cosM, sinM):
    s = np.array(seq, dtype=np.float32)
    A = np.einsum('i,ihw->hw', s, cosM)
    B = np.einsum('i,ihw->hw', s, sinM)
    return A, B

def campo(A, B, t):
    return A * math.cos(OMEGA*t) + B * math.sin(OMEGA*t)

def dft_norm(seq):
    S = np.fft.fft(np.array(seq, dtype=float))
    return (np.linspace(0, 2*math.pi, len(seq), endpoint=False),
            np.abs(S) / math.sqrt(len(seq)))


# ── Posiciones de domain walls ────────────────────────────────────────────────
def calcular_dw(seq, N, r=0.82):
    xs, ys = [], []
    for i in range(N):
        if seq[i] != seq[(i+1) % N]:
            mid = math.pi * (2*i + 1) / N
            xs.append(r * math.cos(mid))
            ys.append(r * math.sin(mid))
    return xs, ys


# ── UI ────────────────────────────────────────────────────────────────────────

def construir_ui(N, OPT):
    print(f"  Precalculando matrices (N={N}, grid={GRID}×{GRID})...", flush=True)
    sx, sy, cosM, sinM, mask = precomputar(N)
    seq0 = [1]*N
    A0, B0 = AB_de_seq(seq0, cosM, sinM)
    E0_est = N * N // 3        # energía estimada al inicio (desordenado)
    print("  Listo.", flush=True)

    fig = plt.figure(figsize=(15, 8.5), facecolor=BG)
    fig.suptitle(
        f'LABS  N={N}  —  Spin Glass · Interferencia de ondas'
        f'  →  objetivo E≤{OPT}  F≥{N*N/(2*OPT):.3f}',
        color='#7788aa', fontsize=11, fontweight='bold', y=0.98)

    gs = fig.add_gridspec(3, 2,
                          width_ratios=[1.85, 1],
                          height_ratios=[2.2, 1.1, 0.9],
                          left=0.02, right=0.97,
                          top=0.94, bottom=0.05,
                          hspace=0.48, wspace=0.22)

    ax_f = fig.add_subplot(gs[:, 0])                        # campo (izquierda)
    ax_p = fig.add_subplot(gs[0, 1], projection='polar')    # polar DFT (grande)
    ax_t = fig.add_subplot(gs[1, 1])                        # termómetro
    ax_h = fig.add_subplot(gs[2, 1])                        # historial

    # ── Campo 2D ──────────────────────────────────────────────────────────────
    ax_f.set_facecolor(BG)
    ax_f.set_aspect('equal')
    ax_f.axis('off')
    ax_f.set_title('Campo de interferencia  —  caliente=caótico  /  frío=simétrico',
                   color='#556688', fontsize=8, pad=4)

    f0 = campo(A0, B0, 0.0); f0[mask] = 0
    im = ax_f.imshow(f0, cmap=CMAP_FIELD, vmin=-1, vmax=1,
                     interpolation='bilinear', origin='lower',
                     extent=[-1.25, 1.25, -1.25, 1.25])

    # Borde del círculo
    th = np.linspace(0, 2*math.pi, 300)
    ax_f.plot(1.21*np.cos(th), 1.21*np.sin(th), color='#1a2244', lw=1.5, zorder=5)

    # Espines (dos capas: halo + núcleo)
    sc_halo = ax_f.scatter(sx, sy, c=[C_POS]*N, s=90, alpha=0.18,
                            zorder=8, linewidths=0)
    sc_core = ax_f.scatter(sx, sy, c=[C_POS]*N, s=22, alpha=1.0,
                            zorder=9, edgecolors='none')

    # Domain walls — halo amarillo + núcleo blanco
    dw_x0, dw_y0 = [], []
    sc_dw_halo = ax_f.scatter(dw_x0, dw_y0, c=C_WALL, s=180, alpha=0.2,
                               zorder=11, linewidths=0)
    sc_dw_core = ax_f.scatter(dw_x0, dw_y0, c=C_WALL, s=45,  alpha=0.9,
                               zorder=12, edgecolors='#ffffff', linewidths=0.5)

    # Shockwave al kick
    kick_ring, = ax_f.plot([], [], color=C_KICK, lw=2.0, alpha=0.0, zorder=13)

    # Texto E/F superpuesto
    txt_campo = ax_f.text(0.02, 0.03, '', transform=ax_f.transAxes,
                           color='#ccd8ff', fontsize=10, va='bottom',
                           fontfamily='monospace',
                           bbox=dict(facecolor='#000010', alpha=0.75, pad=5))

    # ── Polar DFT ─────────────────────────────────────────────────────────────
    ax_p.set_facecolor('#01010c')
    ax_p.grid(color='#07082a', lw=0.5)
    ax_p.tick_params(colors='#0f1045', labelsize=5)
    for sp in ax_p.spines.values(): sp.set_color('#07082a')
    ax_p.set_ylim(0, 2.6)
    ax_p.set_title('Espectro DFT polar  |S_k|/√N\n'
                   'forma irregular → círculo perfecto',
                   color='#5566aa', fontsize=7.5, pad=12)

    # Círculo ideal pulsante (se animará levemente)
    t_id = np.linspace(0, 2*math.pi, 360)
    ideal_line, = ax_p.plot(t_id, np.ones(360),
                             color=C_IDEAL, lw=1.2, ls='--', alpha=0.65, zorder=5)
    ax_p.text(math.pi/4, 1.12, 'ideal', color=C_IDEAL,
              fontsize=6, ha='center', va='bottom')

    angs0, mags0 = dft_norm(seq0)
    ac0 = np.append(angs0, angs0[0]); mc0 = np.append(mags0, mags0[0])
    polar_fill = [ax_p.fill(ac0, mc0, color='#0a1560', alpha=0.4, zorder=2)[0]]
    polar_curr, = ax_p.plot(ac0, mc0, color=C_POS, lw=1.3, zorder=4)
    polar_best, = ax_p.plot(ac0, mc0, color='#ff8c00', lw=0.8,
                             ls=':', alpha=0.55, zorder=3)
    polar_lbl = ax_p.text(0.5, -0.10, '', transform=ax_p.transAxes,
                           color='#aabbdd', fontsize=8, ha='center',
                           fontfamily='monospace',
                           bbox=dict(facecolor='#000010', alpha=0.7, pad=3))

    # ── Termómetro ────────────────────────────────────────────────────────────
    ax_t.set_facecolor('#01010a')
    ax_t.set_title('Temperatura del sistema', color='#5566aa', fontsize=7, pad=3)
    ax_t.set_xlim(0, 1); ax_t.set_ylim(0, 1)
    ax_t.axis('off')

    # Barra de gradiente: frío (izq) → caliente (der)
    grad = np.linspace(0, 1, 256).reshape(1, -1)
    ax_t.imshow(grad, aspect='auto', cmap='plasma',
                extent=[0.05, 0.95, 0.3, 0.7], zorder=1)
    ax_t.text(0.05, 0.15, 'frío  E=óptimo', color='#00ff88',
              fontsize=6.5, ha='left', transform=ax_t.transAxes)
    ax_t.text(0.95, 0.15, 'caliente', color='#ff6600',
              fontsize=6.5, ha='right', transform=ax_t.transAxes)
    # Marcador de temperatura actual
    temp_marker, = ax_t.plot([0.5, 0.5], [0.22, 0.78],
                              color='white', lw=2.5, solid_capstyle='round', zorder=4)
    temp_txt = ax_t.text(0.5, 0.88, '', color='white', fontsize=8,
                          ha='center', va='bottom', fontfamily='monospace',
                          transform=ax_t.transAxes,
                          bbox=dict(facecolor='#000010', alpha=0.6, pad=2))

    # ── Historial ─────────────────────────────────────────────────────────────
    ax_h.set_facecolor('#01010a')
    ax_h.set_title('Energía E', color='#5566aa', fontsize=7, pad=3)
    ax_h.tick_params(colors='#334', labelsize=6)
    for sp in ax_h.spines.values(): sp.set_color('#111133')
    if OPT:
        ax_h.axhline(OPT, color=C_IDEAL, lw=0.8, ls='--', alpha=0.55)
    hist_line, = ax_h.plot([], [], color='#ffbb33', lw=1.4, marker='o', ms=2)
    ax_h.set_xlim(0, 10); ax_h.set_ylim(0, N*N//4)

    # ── Estado interno ────────────────────────────────────────────────────────
    st = dict(
        A=A0.copy(), B=B0.copy(),
        A_t=A0.copy(), B_t=B0.copy(),
        best_mags=mags0.copy(),
        t=0.0,
        temp=1.0,          # temperatura normalizada [0=frío, 1=caliente]
        temp_tgt=1.0,
        kick_alpha=0.0,
        kick_r=0.0, kick_cx=0.0, kick_cy=0.0,
        flash=0.0,
        E_hot=float(E0_est),
        terminado=False,
    )
    DT = 0.055

    def update(_):
        if st['terminado']: return

        dato = None
        while True:
            try:    dato = estado_q.get_nowait()
            except queue.Empty: break

        if dato is not None:
            seq   = dato['seq']
            C     = dato['C']
            E     = dato['E']
            bestE = dato['bestE']
            hist  = dato['hist']
            tanda = dato['tanda']
            ka, kb = dato['kick']

            # Actualizar A, B objetivo
            st['A_t'], st['B_t'] = AB_de_seq(seq, cosM, sinM)

            # Temperatura: (E - OPT) / (E_hot - OPT), clamped [0,1]
            e_hot = max(st['E_hot'], E + 1)
            e_ref = OPT if OPT else e_hot * 0.5
            raw_temp = (E - e_ref) / max(e_hot - e_ref, 1)
            st['temp_tgt'] = max(0.0, min(1.0, raw_temp))

            # Kick → temperatura sube a 1 de golpe
            if ka >= 0:
                st['temp_tgt'] = 1.0
                mid = math.pi * (ka + kb - 1) / N
                st['kick_cx'] = 0.89 * math.cos(mid)
                st['kick_cy'] = 0.89 * math.sin(mid)
                st['kick_alpha'] = 1.0
                st['kick_r']     = 0.05

            # Nuevo mejor → flash
            if hist and E == hist[-1]:
                st['flash'] = 1.0
                _, bm = dft_norm(seq)
                st['best_mags'] = bm

            # Espines
            cols_halo, cols_core = [], []
            for i in range(N):
                ik = (ka >= 0 and ka <= i < kb)
                c = C_KICK if ik else (C_POS if seq[i] > 0 else C_NEG)
                cols_halo.append(c); cols_core.append(c)
            sc_halo.set_color(cols_halo)
            sc_core.set_color(cols_core)

            # Domain walls
            dw_x, dw_y = calcular_dw(seq, N)
            if dw_x:
                sc_dw_halo.set_offsets(np.c_[dw_x, dw_y])
                sc_dw_core.set_offsets(np.c_[dw_x, dw_y])
            else:
                sc_dw_halo.set_offsets(np.empty((0,2)))
                sc_dw_core.set_offsets(np.empty((0,2)))

            # Polar DFT
            _, cur_mags = dft_norm(seq)
            bm = st['best_mags']
            ac = np.append(angs0, angs0[0])
            mc = np.append(cur_mags, cur_mags[0])
            mb = np.append(bm, bm[0])
            polar_curr.set_data(ac, mc)
            polar_best.set_data(ac, mb)
            polar_fill[0].remove()
            polar_fill[0] = ax_p.fill(ac, mc, color='#0a1560', alpha=0.38, zorder=2)[0]
            F  = N*N/(2*E)     if E    > 0 else 0
            Fb = N*N/(2*bestE) if bestE > 0 else 0
            polar_lbl.set_text(f'E={E}  F={F:.3f}\nmejor={bestE}  F={Fb:.3f}')

            # Historial
            if hist:
                hist_line.set_data(range(len(hist)), hist)
                ax_h.set_xlim(0, max(10, len(hist)+1))
                ax_h.set_ylim(min(hist)*0.88,
                               max(hist[0]*1.05, OPT*1.25 if OPT else hist[0]*1.1))

            # Texto campo
            txt_campo.set_text(
                f'E = {E}   F = {F:.3f}   tanda {tanda}\n'
                f'mejor = {bestE}   F = {Fb:.3f}'
                + (f'   →  {OPT}' if OPT else ''))

            if dato.get('fin'):
                st['terminado'] = True
                fig.suptitle(
                    f'LABS  N={N}   ¡SISTEMA ORDENADO!   E={bestE}   F={N*N/(2*bestE):.4f}',
                    color=C_IDEAL, fontsize=12, fontweight='bold', y=0.98)

        # ── Lerp A, B ─────────────────────────────────────────────────────────
        a = 0.12
        st['A'] = (1-a)*st['A'] + a*st['A_t']
        st['B'] = (1-a)*st['B'] + a*st['B_t']

        # ── Lerp temperatura ──────────────────────────────────────────────────
        # frío enfría despacio, caliente calienta rápido
        if st['temp_tgt'] > st['temp']:
            st['temp'] = min(1.0, st['temp'] + 0.15)
        else:
            st['temp'] = max(0.0, st['temp'] - 0.008)   # enfriamiento lento

        # ── Campo ─────────────────────────────────────────────────────────────
        st['t'] += DT
        f = campo(st['A'], st['B'], st['t'])
        f[mask] = 0

        # Intensidad del campo ligada a temperatura
        intensity = 0.5 + 0.5 * st['temp']
        if st['flash'] > 0:
            intensity += st['flash'] * 1.8
            st['flash'] = max(0.0, st['flash'] - 0.07)

        vmax = max(abs(f).max() * intensity, 0.01)
        im.set_data(f * intensity)
        im.set_clim(-vmax, vmax)

        # ── Termómetro ────────────────────────────────────────────────────────
        tx = 0.05 + 0.90 * st['temp']
        temp_marker.set_data([tx, tx], [0.22, 0.78])
        label_temp = 'CALIENTE  🔥' if st['temp'] > 0.7 else \
                     ('TIBIO' if st['temp'] > 0.3 else 'FRÍO  ❄')
        temp_txt.set_text(f'{label_temp}   temp = {st["temp"]:.2f}')

        # ── Shockwave ─────────────────────────────────────────────────────────
        if st['kick_alpha'] > 0.02:
            r  = st['kick_r']
            th = np.linspace(0, 2*math.pi, 100)
            kick_ring.set_data(st['kick_cx'] + r*np.cos(th),
                                st['kick_cy'] + r*np.sin(th))
            kick_ring.set_alpha(st['kick_alpha'])
            st['kick_r']     += 0.045
            st['kick_alpha'] *= 0.80
        else:
            kick_ring.set_alpha(0)

    ani = FuncAnimation(fig, update, interval=45, cache_frame_data=False)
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
