#!/usr/bin/env python3
"""
visualizar_3d.py — LABS como paisaje geográfico 3D en tiempo real.

El campo de interferencia de los N espines proyectado como terreno:
  Picos (rojo/blanco)   = interferencia constructiva fuerte
  Llanuras (verde)      = zona neutra (nivel del mar = C_k ~ 0)
  Océano (azul)         = interferencia destructiva

El terreno rota lentamente como visto desde satélite.
Conforme el algoritmo mejora, el paisaje se vuelve más simétrico.

Uso: python visualizar_3d.py [N] [óptimo]
"""
import sys, random, math, threading, queue
import numpy as np
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, '/home/tvz/descubridor-honesto')
from buscar2 import init_C, delta_flip, aplicar


# ── Colormap geográfico ───────────────────────────────────────────────────────
CMAP_GEO = LinearSegmentedColormap.from_list('geo', [
    (0.00, (0.00, 0.05, 0.35)),   # océano profundo
    (0.20, (0.10, 0.30, 0.70)),   # agua somera
    (0.40, (0.20, 0.60, 0.40)),   # costa / llanura
    (0.50, (0.55, 0.75, 0.25)),   # llanura verde
    (0.62, (0.70, 0.60, 0.20)),   # colinas
    (0.75, (0.55, 0.35, 0.15)),   # montaña café
    (0.88, (0.80, 0.80, 0.80)),   # nieve / roca alta
    (1.00, (1.00, 1.00, 1.00)),   # pico nevado
])

BG = '#050510'


# ── Motor ─────────────────────────────────────────────────────────────────────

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
            for _ in range(rng.randint(2,4)): base[rng.randrange(N)] *= -1
        return base, ini, ini+largo
    else:
        for _ in range(rng.randint(3, max(4,N//8))): base[rng.randrange(N)] *= -1
        return base, -1, -1

estado_q = queue.Queue(maxsize=60)

def motor(N, OPT, rng, max_iters=400000, tandas=300):
    EMIT    = 400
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
        tenure = tenures[tanda%len(tenures)]
        tabu_h = [-1]*N; sin=0; kick=(-1,-1)
        if tanda%4==0:
            s=[rng.choice([-1,1]) for _ in range(N)]
        else:
            s,a,b=perturbar(bests,N,rng,estilos[tanda%len(estilos)]); kick=(a,b)
        E,C=energia_de(s)

        for it in range(max_iters):
            elegido=respaldo=None
            for j in range(N):
                dE,dC=delta_flip(s,C,j)
                if respaldo is None or dE<respaldo[1]: respaldo=(j,dE,dC)
                if (tabu_h[j]<=it or E+dE<bestE) and (elegido is None or dE<elegido[1]):
                    elegido=(j,dE,dC)
            j,dE,dC=elegido or respaldo
            aplicar(s,C,j,dC); E+=dE; tabu_h[j]=it+tenure
            if E<bestE:
                bestE,bests=E,s[:]; hist.append(bestE)
                sin=0; tenure=tenures[tanda%len(tenures)]; kick=(-1,-1)
                if OPT and bestE<=OPT:
                    estado_q.put({'seq':s[:],'E':E,'bestE':bestE,'hist':hist[:],
                                  'tanda':tanda,'kick':(-1,-1),'fin':True}); return
            else:
                sin+=1
                if sin>=umbral:
                    s,a,b=perturbar(bests,N,rng,estilos[tanda%len(estilos)])
                    kick=(a,b); E,C=energia_de(s)
                    tabu_h=[-1]*N; sin=0; tenure=min(N//2,tenure+2)
            if it%EMIT==0:
                try:
                    estado_q.put_nowait({'seq':s[:],'E':E,'bestE':bestE,
                                         'hist':hist[:],'tanda':tanda,
                                         'kick':kick,'fin':False})
                except queue.Full: pass

    estado_q.put({'seq':bests,'E':bestE,'bestE':bestE,'hist':hist[:],
                  'tanda':tandas,'kick':(-1,-1),'fin':True})


# ── Campo de ondas ────────────────────────────────────────────────────────────
GRID  = 100   # resolución 3D (más bajo = más fluido)
ALPHA = 2.5
K_W   = math.pi * 2.8
OMEGA = 1.2

def precomputar(N):
    r = 0.75
    angles = np.linspace(0, 2*math.pi, N, endpoint=False)
    sx = (r*np.cos(angles)).astype(np.float32)
    sy = (r*np.sin(angles)).astype(np.float32)
    lim = 1.2
    x = np.linspace(-lim, lim, GRID, dtype=np.float32)
    y = np.linspace(-lim, lim, GRID, dtype=np.float32)
    X, Y = np.meshgrid(x, y)
    dist = np.sqrt((X[None]-sx[:,None,None])**2 +
                   (Y[None]-sy[:,None,None])**2).astype(np.float32)
    amp  = np.exp(-dist*ALPHA).astype(np.float32)
    cosM = (amp*np.cos(dist*K_W)).astype(np.float32)
    sinM = (amp*np.sin(dist*K_W)).astype(np.float32)
    mask = (X**2+Y**2 > 1.15**2)
    return X, Y, sx, sy, cosM, sinM, mask

def AB_de_seq(seq, cosM, sinM):
    s = np.array(seq, dtype=np.float32)
    return (np.einsum('i,ihw->hw',s,cosM),
            np.einsum('i,ihw->hw',s,sinM))

def campo(A, B, t):
    return A*math.cos(OMEGA*t) + B*math.sin(OMEGA*t)


# ── UI 3D ─────────────────────────────────────────────────────────────────────

def construir_ui(N, OPT):
    print(f"  Precalculando terreno para N={N}...", flush=True)
    X, Y, sx, sy, cosM, sinM, mask = precomputar(N)
    A0, B0 = AB_de_seq([1]*N, cosM, sinM)
    print("  Abriendo ventana 3D...", flush=True)

    fig = plt.figure(figsize=(14, 8), facecolor=BG)
    fig.suptitle(
        f'LABS N={N}  —  Paisaje geográfico del campo de espines  '
        f'→  objetivo E≤{OPT}',
        color='#8899bb', fontsize=11, fontweight='bold', y=0.98)

    # Panel 3D principal (izquierda)
    ax3d = fig.add_axes([0.01, 0.05, 0.62, 0.88], projection='3d')
    ax3d.set_facecolor(BG)
    ax3d.xaxis.pane.fill = False
    ax3d.yaxis.pane.fill = False
    ax3d.zaxis.pane.fill = False
    ax3d.xaxis.pane.set_edgecolor('#111133')
    ax3d.yaxis.pane.set_edgecolor('#111133')
    ax3d.zaxis.pane.set_edgecolor('#111133')
    ax3d.tick_params(colors='#334466', labelsize=6)
    ax3d.set_xlabel('X', color='#334466', fontsize=7)
    ax3d.set_ylabel('Y', color='#334466', fontsize=7)
    ax3d.set_zlabel('amplitud', color='#334466', fontsize=7)
    ax3d.set_title('Terreno de interferencia (rota en vivo)',
                   color='#6677aa', fontsize=8, pad=8)

    # Panel derecho superior — secuencia
    ax_s = fig.add_axes([0.66, 0.55, 0.32, 0.35])
    ax_s.set_facecolor('#0a0a20')
    ax_s.set_xlim(-0.5, N-0.5); ax_s.set_ylim(-0.1, 1.1)
    ax_s.set_yticks([]); ax_s.tick_params(colors='#445', labelsize=5)
    ax_s.set_title('+1 azul  /  −1 naranja', color='#6677aa', fontsize=7, pad=3)
    for sp in ax_s.spines.values(): sp.set_color('#111133')
    rects = ax_s.bar(range(N), [1]*N, color='#223366', width=0.9)

    # Panel derecho inferior — historial
    ax_h = fig.add_axes([0.66, 0.08, 0.32, 0.38])
    ax_h.set_facecolor('#0a0a20')
    ax_h.set_title('Energía E', color='#6677aa', fontsize=7, pad=3)
    ax_h.tick_params(colors='#445', labelsize=6)
    for sp in ax_h.spines.values(): sp.set_color('#111133')
    if OPT:
        ax_h.axhline(OPT, color='#00ff88', lw=0.8, ls='--', alpha=0.6,
                     label=f'óptimo {OPT}')
        ax_h.legend(fontsize=6, facecolor='#050520',
                    labelcolor='#88cc88', framealpha=0.6)
    hist_line, = ax_h.plot([], [], color='#ffbb33', lw=1.4, marker='o', ms=2)
    ax_h.set_xlim(0, 10); ax_h.set_ylim(0, N*N//4)

    # Info texto
    txt = fig.text(0.66, 0.03, '', color='#ccd8ff', fontsize=9,
                   fontfamily='monospace',
                   bbox=dict(facecolor='#000010', alpha=0.7, pad=4))

    # Estado
    st = dict(
        A=A0.copy(), B=B0.copy(),
        A_t=A0.copy(), B_t=B0.copy(),
        t=0.0, azim=30.0,
        surf=None,
        terminado=False,
    )

    def update(_):
        if st['terminado']: return

        dato = None
        while True:
            try:    dato = estado_q.get_nowait()
            except queue.Empty: break

        if dato is not None:
            seq   = dato['seq']
            E     = dato['E']
            bestE = dato['bestE']
            hist  = dato['hist']
            tanda = dato['tanda']
            ka, kb = dato['kick']

            st['A_t'], st['B_t'] = AB_de_seq(seq, cosM, sinM)

            # Secuencia
            for i, rect in enumerate(rects):
                ik = (ka>=0 and ka<=i<kb)
                rect.set_color('#ff3333' if ik
                               else ('#4488ff' if seq[i]>0 else '#ff8800'))

            # Historial
            if hist:
                hist_line.set_data(range(len(hist)), hist)
                ax_h.set_xlim(0, max(10, len(hist)+1))
                ax_h.set_ylim(min(hist)*0.88,
                               max(hist[0]*1.05, OPT*1.25 if OPT else hist[0]*1.1))

            # Info
            F  = N*N/(2*E)    if E    >0 else 0
            Fb = N*N/(2*bestE) if bestE>0 else 0
            txt.set_text(
                f'E={E}  F={F:.3f}  tanda {tanda}\n'
                f'mejor E={bestE}  F={Fb:.3f}'
                + (f'  → {OPT}' if OPT else ''))

            if dato.get('fin'):
                st['terminado'] = True
                fig.suptitle(f'LABS N={N}  ¡RESUELTO!  E={bestE}  '
                             f'F={N*N/(2*bestE):.4f}',
                             color='#00ff88', fontsize=12, fontweight='bold', y=0.98)

        # Lerp
        a = 0.10
        st['A'] = (1-a)*st['A'] + a*st['A_t']
        st['B'] = (1-a)*st['B'] + a*st['B_t']

        # Campo
        st['t'] += 0.06
        f = campo(st['A'], st['B'], st['t'])
        f[mask] = 0

        # Normalizar para colormap geográfico
        vmax = max(abs(f).max(), 0.01)
        f_norm = (f + vmax) / (2 * vmax)   # [0, 1] donde 0.5 = nivel del mar

        # ── Superficie 3D ──────────────────────────────────────────────────────
        if st['surf'] is not None:
            st['surf'].remove()

        colors_geo = CMAP_GEO(f_norm)
        st['surf'] = ax3d.plot_surface(
            X, Y, f,
            facecolors=colors_geo,
            alpha=0.92,
            linewidth=0,
            antialiased=False,
            shade=True,
        )

        # Espines como barras verticales en el anillo
        ax3d.set_zlim(-vmax*1.4, vmax*1.4)

        # Rotación lenta
        st['azim'] = (st['azim'] + 0.4) % 360
        ax3d.view_init(elev=32, azim=st['azim'])

    ani = FuncAnimation(fig, update, interval=120, cache_frame_data=False)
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
