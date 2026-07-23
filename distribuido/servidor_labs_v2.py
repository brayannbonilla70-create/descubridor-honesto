#!/usr/bin/env python3
"""
servidor_labs_v2.py — Coordinador distribuido LABS con:
  1. Pool global — cruce entre dispositivos
  2. Dashboard científico — huellas en tiempo real
  3. Competencia de estrategias — qué algoritmo gana
  4. Endpoint /pool_global — mejores 8 secuencias de todos
  5. Análisis estructural automático de cada récord

Uso:
  python3 servidor_labs_v2.py [N] [OPT]
  python3 servidor_labs_v2.py 90 500
"""

import sys, os, json, time, math, threading
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

N   = int(sys.argv[1]) if len(sys.argv) > 1 else 90
OPT = int(sys.argv[2]) if len(sys.argv) > 2 else 500
DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
CORS(app)

# ── estado global ─────────────────────────────────────────────────────────────

estado = {
    'mejor_E':      999999,
    'mejor_F':      0,
    'mejor_seq':    '',
    'mejor_ts':     '',
    'mejor_worker': '',
    'records':      [],
    'workers':      {},
    'pool_global':  [],   # top-8 secuencias de todos los dispositivos
    'huellas':      [],   # análisis estructural de cada récord
    'estrategias':  {},   # estrategia → {records, mejor_E}
    'lock':         threading.Lock(),
}

# ── análisis estructural ──────────────────────────────────────────────────────

def calcular_huella(seq, E, worker, dispositivo, estrategia):
    s = [1 if c=='+' else -1 for c in seq]
    n = len(s)
    C = [0]*n
    for k in range(1,n):
        C[k] = sum(s[i]*s[i+k] for i in range(n-k))

    rachas = []
    actual = s[0]; largo = 1
    for x in s[1:]:
        if x == actual: largo += 1
        else: rachas.append(largo); actual=x; largo=1
    rachas.append(largo)

    zona = n//4
    E_zonas = {
        'k_corta':       sum(C[k]**2 for k in range(1, zona+1)),
        'k_media_corta': sum(C[k]**2 for k in range(zona+1, 2*zona+1)),
        'k_media_larga': sum(C[k]**2 for k in range(2*zona+1, 3*zona+1)),
        'k_larga':       sum(C[k]**2 for k in range(3*zona+1, n)),
    }

    lags_dom = sorted(range(1,n), key=lambda k: -C[k]**2)[:5]
    antisim  = all(s[i]==-s[n-1-i] for i in range(n//2))

    return {
        'ts':          datetime.now().strftime('%H:%M:%S'),
        'E':           E,
        'F':           round(n*n/(2.0*E), 4),
        'worker':      worker,
        'dispositivo': dispositivo,
        'estrategia':  estrategia,
        'racha_max':   max(rachas),
        'racha_mean':  round(sum(rachas)/len(rachas), 2),
        'densidad':    round(sum(1 for x in s if x>0)/n, 3),
        'antisim':     antisim,
        'lags_dom':    lags_dom,
        'E_zonas':     E_zonas,
        'E_k_corta_pct': round(E_zonas['k_corta']/E*100, 1),
        'C_1':         C[1], 'C_2': C[2], 'C_3': C[3],
    }

def hamming(s1, s2):
    return sum(a!=b for a,b in zip(s1,s2))

# ── pool global con diversidad ────────────────────────────────────────────────

def actualizar_pool(E, seq, worker):
    """Mantiene top-8 secuencias diversas (Hamming > N//6 entre ellas)."""
    POOL_MAX  = 8
    DIST_MIN  = N // 6
    pool = estado['pool_global']

    # Verificar diversidad
    for item in pool:
        d = hamming(seq, item['seq'])
        if d < DIST_MIN:
            if E < item['E']:
                item['E'] = E
                item['seq'] = seq
                item['worker'] = worker
                item['ts'] = datetime.now().strftime('%H:%M:%S')
                pool.sort(key=lambda x: x['E'])
            return

    if len(pool) < POOL_MAX:
        pool.append({'E':E,'seq':seq,'worker':worker,
                     'ts':datetime.now().strftime('%H:%M:%S')})
        pool.sort(key=lambda x: x['E'])
    elif E < pool[-1]['E']:
        pool[-1] = {'E':E,'seq':seq,'worker':worker,
                    'ts':datetime.now().strftime('%H:%M:%S')}
        pool.sort(key=lambda x: x['E'])

# ── persistencia ──────────────────────────────────────────────────────────────

def cargar_disco():
    path = os.path.join(DIR, f'mejor_N{N}.json')
    if os.path.exists(path):
        try:
            with open(path) as f: data = json.load(f)
            with estado['lock']:
                estado['mejor_E']   = data['E']
                estado['mejor_F']   = data.get('F', 0)
                estado['mejor_seq'] = data.get('seq', '')
                estado['mejor_ts']  = data.get('ts', '')
                estado['mejor_worker'] = 'disco'
                if data.get('seq'):
                    actualizar_pool(data['E'], data['seq'], 'disco')
            print(f"  Cargado: E={data['E']}")
        except: pass


def guardar_disco(E, seq):
    data = {'N':N,'E':E,'F':round(N*N/(2.0*E),6),
            'seq':seq,'ts':time.strftime('%Y-%m-%d %H:%M:%S')}
    path = os.path.join(DIR, f'mejor_N{N}.json')
    with open(path+'.tmp','w') as f: json.dump(data,f,indent=2)
    os.replace(path+'.tmp', path)

    # También guardar en huellas
    huellas_path = os.path.join(DIR, f'huellas_N{N}.jsonl')
    with open(huellas_path, 'a') as f:
        h = calcular_huella(seq, E, estado['mejor_worker'],
                            estado['workers'].get(estado['mejor_worker'],{})
                            .get('dispositivo','?'),
                            estado['workers'].get(estado['mejor_worker'],{})
                            .get('estrategia','?'))
        f.write(json.dumps(h) + '\n')


# ── limpiar workers inactivos ─────────────────────────────────────────────────

def limpiar_workers():
    while True:
        time.sleep(30)
        ahora = time.time()
        with estado['lock']:
            muertos = [w for w,d in estado['workers'].items()
                       if ahora - d.get('ts_ultimo',0) > 120]
            for w in muertos: estado['workers'].pop(w, None)

threading.Thread(target=limpiar_workers, daemon=True).start()


# ── API endpoints ─────────────────────────────────────────────────────────────

@app.route('/mejor')
def get_mejor():
    with estado['lock']:
        return jsonify({
            'N':N,'OPT':OPT,
            'E':estado['mejor_E'], 'F':estado['mejor_F'],
            'seq':estado['mejor_seq'], 'ts':estado['mejor_ts'],
        })


@app.route('/pool_global')
def get_pool():
    """Devuelve las mejores 8 secuencias diversas — para cruce entre dispositivos."""
    with estado['lock']:
        return jsonify(estado['pool_global'])


@app.route('/reportar', methods=['POST'])
def reportar():
    data  = request.get_json(silent=True) or {}
    E     = data.get('E', 999999)
    seq   = data.get('seq', '')
    wid   = data.get('worker_id', 'anon')
    tands = data.get('tandas', 0)
    cpu   = data.get('cpu_pct', 0)
    disp  = data.get('dispositivo', '?')
    strat = data.get('estrategia', 'desconocida')

    nuevo = False
    with estado['lock']:
        estado['workers'][wid] = {
            'E': E, 'tandas': tands, 'cpu': cpu,
            'dispositivo': disp, 'estrategia': strat,
            'ts_ultimo': time.time(),
            'ts_str': datetime.now().strftime('%H:%M:%S'),
        }

        # Actualizar pool global siempre
        if seq: actualizar_pool(E, seq, wid)

        # Actualizar estadísticas por estrategia
        if strat not in estado['estrategias']:
            estado['estrategias'][strat] = {'records':0,'mejor_E':999999,'worker':''}
        est = estado['estrategias'][strat]
        if E < est['mejor_E']:
            est['mejor_E'] = E; est['worker'] = wid
        est['records'] += 1

        # Nuevo récord global?
        if E < estado['mejor_E']:
            estado['mejor_E']      = E
            estado['mejor_F']      = round(N*N/(2.0*E), 6)
            estado['mejor_seq']    = seq
            estado['mejor_ts']     = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            estado['mejor_worker'] = wid
            nuevo = True

            # Análisis estructural
            if seq:
                h = calcular_huella(seq, E, wid, disp, strat)
                estado['huellas'].append(h)
                estado['huellas'] = estado['huellas'][-100:]

            estado['records'].append({
                'E':E,'F':estado['mejor_F'],
                'worker':wid,'dispositivo':disp,
                'estrategia':strat,
                'ts':estado['mejor_ts'],
            })
            estado['records'] = estado['records'][-100:]
            guardar_disco(E, seq)
            print(f"  ★ E={E} F={estado['mejor_F']:.4f} {wid} ({disp}) [{strat}]")

    return jsonify({
        'aceptado':True,'nuevo_record':nuevo,
        'mejor_E':estado['mejor_E'],
        'mejor_seq':estado['mejor_seq'],
        'pool_size':len(estado['pool_global']),
    })


@app.route('/ping', methods=['POST'])
def ping():
    data = request.get_json(silent=True) or {}
    wid  = data.get('worker_id','anon')
    with estado['lock']:
        if wid in estado['workers']:
            estado['workers'][wid].update({
                'tandas':   data.get('tandas',0),
                'cpu':      data.get('cpu_pct',0),
                'ts_ultimo':time.time(),
                'ts_str':   datetime.now().strftime('%H:%M:%S'),
                'E':        data.get('E_local', estado['workers'][wid].get('E',999999)),
            })
        else:
            estado['workers'][wid] = {
                'E':data.get('E_local',999999),
                'tandas':data.get('tandas',0),
                'cpu':data.get('cpu_pct',0),
                'dispositivo':data.get('dispositivo','?'),
                'estrategia':data.get('estrategia','?'),
                'ts_ultimo':time.time(),
                'ts_str':datetime.now().strftime('%H:%M:%S'),
            }
        return jsonify({
            'mejor_E':estado['mejor_E'],
            'mejor_seq':estado['mejor_seq'],
            'pool':estado['pool_global'][:3],
        })


@app.route('/estado_completo')
def estado_completo():
    with estado['lock']:
        return jsonify({
            'mejor_E':    estado['mejor_E'],
            'mejor_F':    estado['mejor_F'],
            'workers':    list(estado['workers'].items()),
            'records':    estado['records'][-20:],
            'huellas':    estado['huellas'][-10:],
            'estrategias':estado['estrategias'],
            'pool_size':  len(estado['pool_global']),
        })


# ── dashboard ─────────────────────────────────────────────────────────────────

DASHBOARD = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LABS Distribuido v2</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
     background:#080808;color:#d0d0d0;padding:16px;min-height:100vh}
h1{font-size:1.3rem;font-weight:700;color:#fff;margin-bottom:2px}
.sub{color:#555;font-size:.8rem;margin-bottom:20px}
.grid-4{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin-bottom:16px}
.stat{background:#111;border:1px solid #222;border-radius:10px;padding:14px;text-align:center}
.stat-v{font-size:1.7rem;font-weight:700;color:#a78bfa;line-height:1.1}
.stat-l{font-size:.7rem;color:#555;margin-top:3px;text-transform:uppercase;letter-spacing:.06em}
.section{background:#111;border:1px solid #1e1e1e;border-radius:10px;padding:14px;margin-bottom:12px}
.section-title{font-size:.75rem;color:#555;text-transform:uppercase;
               letter-spacing:.08em;margin-bottom:10px;font-weight:600}
.workers-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
.worker{background:#0d0d0d;border:1px solid #1e1e1e;border-radius:8px;padding:12px}
.worker.on{border-color:#22c55e}
.wh{display:flex;align-items:center;gap:7px;margin-bottom:8px}
.dot{width:7px;height:7px;border-radius:50%;background:#374151;flex-shrink:0}
.dot.on{background:#22c55e;animation:p 1.2s infinite}
@keyframes p{0%,100%{opacity:1}50%{opacity:.3}}
.wn{font-weight:600;font-size:.88rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.wr{display:flex;justify-content:space-between;font-size:.75rem;
    color:#666;margin-bottom:2px}
.wr span:last-child{color:#bbb;font-weight:500}
.bar{height:5px;background:#1a1a1a;border-radius:3px;overflow:hidden;margin-top:6px}
.bf{height:100%;border-radius:3px;transition:width .6s}
.bc{background:linear-gradient(90deg,#6366f1,#a78bfa)}
.bp{background:linear-gradient(90deg,#10b981,#34d399)}
.bl{font-size:.65rem;color:#444;margin-bottom:1px}

/* Records */
.rec{display:flex;justify-content:space-between;align-items:center;
     padding:7px 0;border-bottom:1px solid #1a1a1a;font-size:.78rem}
.rec:last-child{border:none}
.re{font-weight:700;color:#a78bfa}
.rw{color:#555;font-size:.7rem}
.badge{padding:1px 7px;border-radius:20px;font-size:.65rem;font-weight:600;margin-left:6px}
.b-opt{background:#064e3b;color:#34d399}
.b-strat{background:#1e1b4b;color:#818cf8}

/* Huellas */
.huella{background:#0d0d0d;border:1px solid #1e1e1e;border-radius:8px;
        padding:10px;margin-bottom:8px;font-size:.75rem}
.hh{display:flex;justify-content:space-between;margin-bottom:6px}
.he{font-weight:700;color:#a78bfa;font-size:.9rem}
.hd{color:#555}
.hrow{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:4px}
.hm{color:#888}
.hm span{color:#c0c0c0;font-weight:500}
.zones{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;margin-top:6px}
.zone{background:#111;border-radius:4px;padding:4px 6px;text-align:center}
.zone-v{font-size:.8rem;font-weight:600;color:#6ee7b7}
.zone-l{font-size:.6rem;color:#444;margin-top:1px}

/* Estrategias */
.est-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:8px}
.est{background:#0d0d0d;border:1px solid #1e1e1e;border-radius:8px;padding:10px}
.est-name{font-size:.78rem;font-weight:600;color:#818cf8;margin-bottom:4px}
.est-row{display:flex;justify-content:space-between;font-size:.72rem;color:#666}
.est-row span:last-child{color:#bbb}

/* Pool */
.pool-item{display:flex;justify-content:space-between;align-items:center;
           padding:5px 0;border-bottom:1px solid #1a1a1a;font-size:.75rem}
.pool-item:last-child{border:none}
.pi-e{font-weight:600;color:#34d399}
.pi-w{color:#555;font-size:.7rem}
.seq-mini{font-family:monospace;font-size:.55rem;color:#333;
          word-break:break-all;margin-top:2px}

.best-seq{font-family:monospace;font-size:.65rem;color:#444;
          word-break:break-all;padding:8px;background:#0a0a0a;
          border-radius:6px;max-height:50px;overflow:hidden;margin-top:6px}
</style>
</head>
<body>
<h1>⚡ LABS Distribuido v2 — N=<span id="gN">{{ N }}</span></h1>
<p class="sub">Objetivo E={{ OPT }} (F≥{{ "%.4f"|format(N*N/(2.0*OPT)) }}) · Actualiza cada 3s</p>

<div class="grid-4">
  <div class="stat"><div class="stat-v" id="gE">—</div><div class="stat-l">Mejor E global</div></div>
  <div class="stat"><div class="stat-v" id="gF">—</div><div class="stat-l">Factor F</div></div>
  <div class="stat"><div class="stat-v" id="gW">0</div><div class="stat-l">Workers activos</div></div>
  <div class="stat"><div class="stat-v" id="gR">0</div><div class="stat-l">Récords totales</div></div>
  <div class="stat"><div class="stat-v" id="gP">0</div><div class="stat-l">Pool diverso</div></div>
  <div class="stat"><div class="stat-v" id="gS">0</div><div class="stat-l">Estrategias</div></div>
</div>

<div class="section">
  <div class="section-title">Workers conectados</div>
  <div class="workers-grid" id="workers-grid"><p style="color:#333;font-size:.8rem">Esperando...</p></div>
</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px">
  <div class="section">
    <div class="section-title">Competencia de estrategias</div>
    <div class="est-grid" id="est-grid"><p style="color:#333;font-size:.8rem">Sin datos</p></div>
  </div>
  <div class="section">
    <div class="section-title">Pool global diverso (top-8)</div>
    <div id="pool-list"><p style="color:#333;font-size:.8rem">Sin datos</p></div>
  </div>
</div>

<div class="section">
  <div class="section-title">Atlas en tiempo real — huellas estructurales</div>
  <div id="huellas-list"><p style="color:#333;font-size:.8rem">Sin huellas aún</p></div>
</div>

<div class="section">
  <div class="section-title">Historial de récords</div>
  <div id="records-list"><p style="color:#333;font-size:.8rem">Sin récords</p></div>
</div>

<div class="section">
  <div class="section-title">Mejor secuencia actual</div>
  <div class="best-seq" id="best-seq">—</div>
</div>

<script>
const N={{ N }}, OPT={{ OPT }};
const INICIO = N<80?543:N<100?700:850;

async function update(){
  try{
    const d = await fetch('/estado_completo').then(r=>r.json());

    // Stats globales
    document.getElementById('gE').textContent = d.mejor_E<999999?d.mejor_E:'—';
    document.getElementById('gF').textContent = d.mejor_E<999999?d.mejor_F.toFixed(4):'—';
    document.getElementById('gW').textContent = d.workers.length;
    document.getElementById('gR').textContent = d.records.length;
    document.getElementById('gP').textContent = d.pool_size;
    document.getElementById('gS').textContent = Object.keys(d.estrategias).length;

    // Workers
    const wg = document.getElementById('workers-grid');
    if(!d.workers.length){
      wg.innerHTML='<p style="color:#333;font-size:.8rem">Esperando workers...</p>';
    } else {
      wg.innerHTML = d.workers.map(([wid,w])=>{
        const cpu  = Math.min(100,w.cpu||0);
        const Ew   = w.E||INICIO;
        const RANGO= INICIO-OPT;
        const pct  = Math.max(0,Math.min(100,(RANGO-(Ew-OPT))*100/RANGO));
        const on   = (Date.now()/1000-(w.ts_ultimo||0))<60;
        return `<div class="worker ${on?'on':''}">
          <div class="wh"><div class="dot ${on?'on':''}"></div>
          <div class="wn">${wid}</div></div>
          <div class="wr"><span>Dispositivo</span><span>${w.dispositivo||'?'}</span></div>
          <div class="wr"><span>Estrategia</span><span>${w.estrategia||'?'}</span></div>
          <div class="wr"><span>Mejor E</span><span>${Ew<999999?Ew:'—'}</span></div>
          <div class="wr"><span>Tandas</span><span>${(w.tandas||0).toLocaleString()}</span></div>
          <div class="wr"><span>Último</span><span>${w.ts_str||'—'}</span></div>
          <div class="bl">CPU ${cpu}%</div>
          <div class="bar"><div class="bf bc" style="width:${cpu}%"></div></div>
          <div class="bl" style="margin-top:4px">Progreso ${pct.toFixed(1)}%</div>
          <div class="bar"><div class="bf bp" style="width:${pct}%"></div></div>
        </div>`;
      }).join('');
    }

    // Estrategias
    const eg = document.getElementById('est-grid');
    const ests = Object.entries(d.estrategias);
    if(!ests.length){
      eg.innerHTML='<p style="color:#333;font-size:.8rem">Sin datos</p>';
    } else {
      ests.sort((a,b)=>a[1].mejor_E-b[1].mejor_E);
      eg.innerHTML = ests.map(([name,e],i)=>`
        <div class="est">
          <div class="est-name">${i===0?'🏆 ':''}${name}</div>
          <div class="est-row"><span>Mejor E</span><span>${e.mejor_E<999999?e.mejor_E:'—'}</span></div>
          <div class="est-row"><span>Reportes</span><span>${e.records}</span></div>
          <div class="est-row"><span>Worker</span><span>${e.worker||'?'}</span></div>
        </div>`).join('');
    }

    // Pool global
    const pl = document.getElementById('pool-list');
    if(!d.pool_size){
      pl.innerHTML='<p style="color:#333;font-size:.8rem">Sin datos</p>';
    } else {
      const pool = await fetch('/pool_global').then(r=>r.json());
      pl.innerHTML = pool.map((p,i)=>`
        <div class="pool-item">
          <div>
            <span class="pi-e">#${i+1} E=${p.E}</span>
            <span class="pi-w"> — ${p.worker}</span>
            <div class="seq-mini">${(p.seq||'').slice(0,40)}${p.seq&&p.seq.length>40?'...':''}</div>
          </div>
          <span style="color:#333;font-size:.7rem">${p.ts||''}</span>
        </div>`).join('');
    }

    // Huellas estructurales
    const hl = document.getElementById('huellas-list');
    if(!d.huellas||!d.huellas.length){
      hl.innerHTML='<p style="color:#333;font-size:.8rem">Sin huellas aún — aparecen cuando hay récords nuevos</p>';
    } else {
      hl.innerHTML = [...d.huellas].reverse().slice(0,5).map(h=>`
        <div class="huella">
          <div class="hh">
            <span class="he">E=${h.E}  F=${h.F}</span>
            <span class="hd">${h.ts} · ${h.worker} · ${h.estrategia||'?'}</span>
          </div>
          <div class="hrow">
            <span class="hm">racha_max <span>${h.racha_max}</span></span>
            <span class="hm">densidad <span>${h.densidad}</span></span>
            <span class="hm">antisim <span>${h.antisim?'✓':'✗'}</span></span>
            <span class="hm">lags_dom <span>${(h.lags_dom||[]).slice(0,3).join(',')}</span></span>
            <span class="hm">C₁ <span>${h.C_1}</span></span>
          </div>
          <div class="zones">
            ${['k_corta','k_media_corta','k_media_larga','k_larga'].map(z=>`
              <div class="zone">
                <div class="zone-v">${h.E_zonas?Math.round(h.E_zonas[z]*100/h.E)+'%':'?'}</div>
                <div class="zone-l">${z.replace('k_','').replace('_',' ')}</div>
              </div>`).join('')}
          </div>
        </div>`).join('');
    }

    // Records
    const rl = document.getElementById('records-list');
    if(!d.records||!d.records.length){
      rl.innerHTML='<p style="color:#333;font-size:.8rem">Sin récords</p>';
    } else {
      rl.innerHTML=[...d.records].reverse().slice(0,15).map(r=>`
        <div class="rec">
          <div>
            <span class="re">E=${r.E}</span>
            ${r.E<=OPT?'<span class="badge b-opt">¡ÓPTIMO!</span>':''}
            <span class="badge b-strat">${r.estrategia||'?'}</span>
            <span class="rw"> ${r.worker} (${r.dispositivo})</span>
          </div>
          <span style="color:#333;font-size:.7rem">${r.ts}</span>
        </div>`).join('');
    }

    // Mejor seq
    const mj = await fetch('/mejor').then(r=>r.json());
    document.getElementById('best-seq').textContent = mj.seq||'—';

  }catch(e){console.error(e)}
}

update();
setInterval(update,3000);
</script>
</body>
</html>'''

@app.route('/')
def dashboard():
    return render_template_string(DASHBOARD, N=N, OPT=OPT)


# ── worker web iPhone/iPad ────────────────────────────────────────────────────

WORKER_WEB = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LABS Worker</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,sans-serif;background:#080808;color:#d0d0d0;
     padding:20px;min-height:100vh;display:flex;flex-direction:column;gap:14px}
h1{font-size:1.2rem;font-weight:700;color:#fff}
.card{background:#111;border:1px solid #1e1e1e;border-radius:12px;padding:14px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.stat-v{font-size:1.6rem;font-weight:700;color:#a78bfa}
.stat-l{font-size:.7rem;color:#555;margin-top:2px;text-transform:uppercase}
.btn{width:100%;padding:14px;border-radius:10px;border:none;
     font-size:1rem;font-weight:600;cursor:pointer}
.btn-on{background:#7c3aed;color:#fff}
.btn-off{background:#1f2937;color:#9ca3af}
input,select{background:#0d0d0d;border:1px solid #2a2a2a;border-radius:8px;
             color:#e0e0e0;padding:10px;width:100%;font-size:.9rem;margin-top:5px}
label{font-size:.78rem;color:#666}
.log{font-family:monospace;font-size:.7rem;color:#4ade80;
     max-height:160px;overflow-y:auto}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;
     background:#374151;margin-right:5px;vertical-align:middle}
.dot.on{background:#4ade80;animation:p 1s infinite}
@keyframes p{0%,100%{opacity:1}50%{opacity:.4}}
</style>
</head>
<body>
<h1>⚡ LABS Worker</h1>

<div class="card">
  <label>Tu nombre</label>
  <input type="text" id="wname" placeholder="iPhone-Juan">
  <label style="margin-top:10px;display:block">Estrategia</label>
  <select id="wstrat">
    <option value="tabu-web">Tabú Web</option>
    <option value="aleatorio-web">Aleatorio + Tabú</option>
    <option value="pool-cruce-web">Pool + Cruce</option>
  </select>
</div>

<div class="grid">
  <div class="card"><div class="stat-v" id="sE">—</div><div class="stat-l">Mejor E local</div></div>
  <div class="card"><div class="stat-v" id="sT">0</div><div class="stat-l">Tandas</div></div>
  <div class="card"><div class="stat-v" id="sG">—</div><div class="stat-l">Mejor E global</div></div>
  <div class="card"><div class="stat-v" id="sF">—</div><div class="stat-l">Factor F</div></div>
</div>

<button class="btn btn-on" id="btn" onclick="toggle()">▶ Iniciar</button>

<div class="card">
  <p style="font-size:.78rem;color:#555;margin-bottom:6px">
    <span class="dot" id="dot"></span><span id="stxt">Detenido</span>
  </p>
  <div class="log" id="log"></div>
</div>

<script>
const N={{ N }}, OPT={{ OPT }};
let running=false,tandas=0,mejorE=999999,mejorSeq='',pool=[];
let pingInt=null;

const log=(m)=>{
  const el=document.getElementById('log');
  el.innerHTML=`<div>[${new Date().toLocaleTimeString()}] ${m}</div>`+el.innerHTML;
};

// ID persistente — se guarda en localStorage para no cambiar al recargar
function wid(){
  const manual = document.getElementById('wname').value.trim();
  if(manual) return manual;
  let saved = localStorage.getItem('labs_worker_id');
  if(!saved){
    saved = 'Worker-'+Math.random().toString(36).slice(2,6).toUpperCase();
    localStorage.setItem('labs_worker_id', saved);
  }
  return saved;
}
// Cargar nombre guardado al arrancar
window.addEventListener('load', ()=>{
  const saved = localStorage.getItem('labs_worker_id');
  if(saved) document.getElementById('wname').value = saved;
});
// Guardar nombre cuando el usuario lo cambia
document.addEventListener('DOMContentLoaded', ()=>{
  document.getElementById('wname').addEventListener('change', function(){
    if(this.value.trim()) localStorage.setItem('labs_worker_id', this.value.trim());
  });
});
const strat=()=>document.getElementById('wstrat').value;
const disp=()=>/iPad/.test(navigator.userAgent)?'iPad':/iPhone/.test(navigator.userAgent)?'iPhone':'Web';

function calcC(s){
  const n=s.length,C=new Array(n).fill(0);
  for(let k=1;k<n;k++){let c=0;for(let i=0;i<n-k;i++)c+=s[i]*s[i+k];C[k]=c;}
  return C;
}
function E(C,n){let e=0;for(let k=1;k<n;k++)e+=C[k]*C[k];return e;}

function tabu(s,ITERS=2000){
  const n=s.length,C=calcC(s);
  let en=E(C,n),bE=en,bs=[...s];
  const th=new Array(n).fill(-1),ten=Math.max(4,Math.floor(n/4));
  for(let it=0;it<ITERS;it++){
    let mj=-1,mdE=Infinity,rj=0,rdE=Infinity;
    for(let j=0;j<n;j++){
      const sj=s[j];let dE=0;
      for(let k=1;k<n;k++){
        let oc=C[k],nc=oc;
        if(j+k<n)nc-=2*sj*s[j+k];
        if(j>=k) nc-=2*sj*s[j-k];
        dE+=nc*nc-oc*oc;
      }
      if(dE<rdE){rdE=dE;rj=j;}
      if((th[j]<=it||(en+dE<bE))&&dE<mdE){mdE=dE;mj=j;}
    }
    const j=mj>=0?mj:rj,dE=mj>=0?mdE:rdE,sj=s[j];
    for(let k=1;k<n;k++){if(j+k<n)C[k]-=2*sj*s[j+k];if(j>=k)C[k]-=2*sj*s[j-k];}
    s[j]=-sj;en+=dE;th[j]=it+ten;
    if(en<bE){bE=en;bs=[...s];}
  }
  return{E:bE,s:bs};
}

function cruzar(s1,s2){
  // Cruce de punto medio
  const p=Math.floor(N/4+Math.random()*N/2);
  return [...s1.slice(0,p),...s2.slice(p)];
}

function seqStr(s){return s.map(x=>x>0?'+':'-').join('');}
function fromStr(str){return[...str].map(c=>c==='+'?1:-1);}

async function tanda(){
  if(!running)return;
  const st=strat();
  let s;

  if(st==='pool-cruce-web'&&pool.length>=2){
    // Cruce entre dos del pool global
    const i1=Math.floor(Math.random()*Math.min(pool.length,4));
    let i2=Math.floor(Math.random()*Math.min(pool.length,4));
    while(i2===i1&&pool.length>1)i2=Math.floor(Math.random()*Math.min(pool.length,4));
    s=cruzar(fromStr(pool[i1].seq),fromStr(pool[i2].seq));
  } else if(mejorSeq&&Math.random()<0.35){
    s=fromStr(mejorSeq);
    const k=Math.floor(N/5+Math.random()*N/5);
    const pos=[...Array(N).keys()].sort(()=>Math.random()-.5).slice(0,k);
    pos.forEach(p=>s[p]*=-1);
  } else {
    s=Array.from({length:N},()=>Math.random()<.5?1:-1);
  }

  const res=tabu(s,Math.min(2500,N*35));
  tandas++;
  document.getElementById('sT').textContent=tandas;

  if(res.E<mejorE){
    mejorE=res.E;
    mejorSeq=seqStr(res.s);
    document.getElementById('sE').textContent=mejorE;
    document.getElementById('sF').textContent=(N*N/(2*mejorE)).toFixed(4);
    log(`★ NUEVO E=${mejorE} F=${(N*N/(2*mejorE)).toFixed(4)}`);
    await reportar(mejorE,mejorSeq);
  }

  if(running)setTimeout(tanda,5);
}

async function reportar(E,seq){
  try{
    const r=await fetch('/reportar',{
      method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({E,seq,worker_id:wid(),tandas,
        cpu_pct:90,dispositivo:disp(),estrategia:strat()})
    }).then(r=>r.json());
    if(r.nuevo_record)log('🌐 ¡RÉCORD GLOBAL! E='+E);
    if(r.mejor_E<mejorE)document.getElementById('sG').textContent=r.mejor_E;
    if(r.mejor_seq)mejorSeq=r.mejor_seq;
  }catch(e){log('err:'+e.message);}
}

async function pingS(){
  try{
    const r=await fetch('/ping',{
      method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({worker_id:wid(),tandas,cpu_pct:90,
        E_local:mejorE,dispositivo:disp(),estrategia:strat()})
    }).then(r=>r.json());
    document.getElementById('sG').textContent=r.mejor_E<999999?r.mejor_E:'—';
    if(r.mejor_seq)mejorSeq=r.mejor_seq;
    if(r.pool)pool=r.pool;
  }catch(e){}
}

function toggle(){
  running=!running;
  const btn=document.getElementById('btn');
  const dot=document.getElementById('dot');
  if(running){
    btn.textContent='⏹ Detener';btn.className='btn btn-off';
    dot.className='dot on';document.getElementById('stxt').textContent='Buscando...';
    log('Inicio N='+N+' OPT='+OPT+' estrategia='+strat());
    tanda();
    pingInt=setInterval(pingS,12000);
  } else {
    btn.textContent='▶ Iniciar';btn.className='btn btn-on';
    dot.className='dot';document.getElementById('stxt').textContent='Detenido';
    clearInterval(pingInt);log('Detenido.');
  }
}

// Cargar estado inicial
fetch('/mejor').then(r=>r.json()).then(d=>{
  if(d.E<999999){document.getElementById('sG').textContent=d.E;mejorSeq=d.seq||'';}
});
fetch('/pool_global').then(r=>r.json()).then(p=>{pool=p;});
</script>
</body>
</html>'''

@app.route('/worker')
def worker_web():
    return render_template_string(WORKER_WEB, N=N, OPT=OPT)


# ── worker Android (descarga) ─────────────────────────────────────────────────

WORKER_ANDROID = '''#!/usr/bin/env python3
"""
worker_android.py — Worker Android/Termux para LABS distribuido.

Setup:
  pkg install python clang
  pip install requests
  # Copiar labs_motor.c al mismo directorio
  gcc -O3 -ffast-math -shared -fPIC -o labs_motor.so labs_motor.c
  python3 worker_android.py URL_SERVIDOR MI_NOMBRE ESTRATEGIA

Estrategias: memetico | turbo | racha
"""
import sys,os,ctypes,random,time,json,math
try: import requests
except: os.system("pip install requests -q"); import requests

SERVIDOR  = sys.argv[1] if len(sys.argv)>1 else "http://TU_IP:5000"
NOMBRE    = sys.argv[2] if len(sys.argv)>2 else "Android"
ESTRATEGIA= sys.argv[3] if len(sys.argv)>3 else "memetico"
DIR       = os.path.dirname(os.path.abspath(__file__))

try:
    info=requests.get(f"{SERVIDOR}/mejor",timeout=5).json()
    N=info.get('N',90); OPT=info.get('OPT',500)
    print(f"Conectado: N={N} OPT={OPT}")
except Exception as e:
    print(f"ERROR: {e}"); sys.exit(1)

def compilar():
    src=os.path.join(DIR,'labs_motor.c')
    lib=os.path.join(DIR,'labs_motor.so')
    if not os.path.exists(lib):
        print("Compilando..."); os.system(f"gcc -O3 -ffast-math -shared -fPIC -o {lib} {src}")
    l=ctypes.CDLL(lib)
    l.labs_rng_seed.restype=None; l.labs_rng_seed.argtypes=[ctypes.c_uint64]
    l.labs_tabu_run.restype=ctypes.c_longlong
    l.labs_tabu_run.argtypes=[ctypes.POINTER(ctypes.c_int),ctypes.c_int,
        ctypes.c_longlong,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,
        ctypes.POINTER(ctypes.c_int)]
    return l

lib=compilar()
rng=random.Random()
mejorE=999999; mejorSeq=''; tandas=0; pool=[]

def sa(s,N,rng):
    C=[0]*N
    for k in range(1,N): C[k]=sum(s[i]*s[i+k] for i in range(N-k))
    E=sum(C[k]**2 for k in range(1,N)); T=10.0
    ratio=(0.05/10.0)**(1.0/max(1,N*60))
    for _ in range(max(2000,N*60)):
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
    return E,s

def cruzar(s1,s2):
    p=rng.randint(N//4,3*N//4)
    return s1[:p]+s2[p:]

def tabu_C(s):
    lib.labs_rng_seed(ctypes.c_uint64(rng.randint(1,2**63)))
    si=(ctypes.c_int*N)(*s); sb=(ctypes.c_int*N)()
    E=lib.labs_tabu_run(si,ctypes.c_int(N),ctypes.c_longlong(OPT),
        ctypes.c_int(25_000_000),ctypes.c_int(max(4,N//4)),
        ctypes.c_int(2*N),ctypes.c_int(150),sb)
    return E,list(sb)

def reportar(E,seq):
    global mejorE,mejorSeq,pool
    try:
        r=requests.post(f"{SERVIDOR}/reportar",json={
            'E':E,'seq':seq,'worker_id':NOMBRE,'tandas':tandas,
            'cpu_pct':95,'dispositivo':'Android-Termux','estrategia':ESTRATEGIA
        },timeout=5).json()
        if r.get('nuevo_record'): print(f"  ★ RÉCORD GLOBAL E={E}")
        gE=r.get('mejor_E',999999); gS=r.get('mejor_seq','')
        if gS and gE<mejorE: mejorE=gE; mejorSeq=gS
    except: pass

def ping_pool():
    global pool,mejorE,mejorSeq
    try:
        r=requests.post(f"{SERVIDOR}/ping",json={
            'worker_id':NOMBRE,'tandas':tandas,'cpu_pct':95,
            'E_local':mejorE,'dispositivo':'Android-Termux','estrategia':ESTRATEGIA
        },timeout=5).json()
        if r.get('pool'): pool=r['pool']
        gE=r.get('mejor_E',999999); gS=r.get('mejor_seq','')
        if gS and gE<mejorE: mejorE=gE; mejorSeq=gS
    except: pass

print(f"Worker '{NOMBRE}' estrategia={ESTRATEGIA}\\nCtrl+C para detener\\n")
t_ping=time.time()

while True:
    try:
        # Elegir inicio según estrategia
        r=rng.random()
        if ESTRATEGIA=='memetico' and pool and r<0.4:
            i1=rng.randrange(min(len(pool),4))
            i2=rng.randrange(min(len(pool),4))
            s1=[1 if c=='+' else -1 for c in pool[i1]['seq']]
            s2=[1 if c=='+' else -1 for c in pool[i2]['seq']]
            inicio=cruzar(s1,s2)
        elif mejorSeq and r<0.3:
            inicio=[1 if c=='+' else -1 for c in mejorSeq]
            k=rng.randint(N//4,N//3)
            for p in rng.sample(range(N),k): inicio[p]*=-1
        else:
            s0=[rng.choice([-1,1]) for _ in range(N)]
            _,inicio=sa(s0,N,rng)

        E,s_res=tabu_C(inicio)
        seq=''.join('+' if x>0 else '-' for x in s_res)
        tandas+=1

        if E<mejorE:
            mejorE=E; mejorSeq=seq
            print(f"  [t={tandas}] NUEVO E={mejorE} F={N*N/(2.0*mejorE):.4f}")
            reportar(E,seq)
            if mejorE<=OPT: print("¡ÓPTIMO!"); break

        if time.time()-t_ping>15:
            ping_pool(); t_ping=time.time()
            print(f"  [t={tandas}] local={mejorE}",flush=True)

    except KeyboardInterrupt:
        print(f"\\nDetenido. t={tandas} E={mejorE}"); break
    except Exception as e:
        print(f"Error: {e}"); time.sleep(2)
'''

@app.route('/worker_android.py')
def descargar_android():
    from flask import Response
    host = request.host
    script = WORKER_ANDROID.replace('http://TU_IP:5000', f'http://{host}')
    return Response(script, mimetype='text/plain',
                    headers={'Content-Disposition':'attachment;filename=worker_android.py'})


# ── main ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    cargar_disco()
    ip = os.popen("hostname -I 2>/dev/null | awk '{print $1}'").read().strip()
    print(f"\n{'='*55}")
    print(f"  LABS DISTRIBUIDO v2 — N={N}  OPT={OPT}")
    print(f"{'='*55}")
    print(f"  Dashboard:    http://{ip}:5000")
    print(f"  iPhone/iPad:  http://{ip}:5000/worker")
    print(f"  Android:      http://{ip}:5000/worker_android.py")
    print(f"{'='*55}\n")
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
