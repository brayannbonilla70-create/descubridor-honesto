#!/usr/bin/env python3
"""
servidor_labs.py — Coordinador central del sistema distribuido LABS.

Corre en tu PC. Expone una API REST que todos los workers (PC, iPhone,
Android, tablets) usan para compartir el mejor resultado en tiempo real.

Endpoints:
  GET  /                  → Dashboard web con estado de todos los workers
  GET  /mejor             → mejor secuencia actual (JSON)
  POST /reportar          → worker reporta nuevo récord
  GET  /workers           → lista de workers activos con stats
  GET  /huellas           → últimas N huellas del atlas
  POST /ping              → worker registra que sigue vivo

Uso:
  pip install flask flask-cors
  python3 servidor_labs.py [N] [OPT]
  python3 servidor_labs.py 90 500
"""

import sys, os, json, time, threading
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
    'mejor_E':   999999,
    'mejor_F':   0,
    'mejor_seq': '',
    'mejor_ts':  '',
    'mejor_worker': '',
    'records': [],        # historial de récords
    'workers': {},        # worker_id → {E, tandas, cpu, dispositivo, ts_ultimo}
    'lock': threading.Lock(),
}

# Cargar mejor del disco al arrancar
def cargar_disco():
    path = os.path.join(DIR, f'mejor_N{N}.json')
    if os.path.exists(path):
        try:
            with open(path) as f:
                data = json.load(f)
            with estado['lock']:
                estado['mejor_E']   = data['E']
                estado['mejor_F']   = data.get('F', 0)
                estado['mejor_seq'] = data.get('seq', '')
                estado['mejor_ts']  = data.get('ts', '')
                estado['mejor_worker'] = 'disco'
            print(f"  Cargado del disco: E={data['E']}")
        except: pass

def guardar_disco(E, seq):
    data = {
        'N': N, 'E': E,
        'F': round(N*N/(2.0*E), 6),
        'seq': seq,
        'ts': time.strftime('%Y-%m-%d %H:%M:%S')
    }
    path = os.path.join(DIR, f'mejor_N{N}.json')
    with open(path+'.tmp','w') as f: json.dump(data,f,indent=2)
    os.replace(path+'.tmp', path)


# ── limpiar workers inactivos cada 60s ───────────────────────────────────────

def limpiar_workers():
    while True:
        time.sleep(30)
        ahora = time.time()
        with estado['lock']:
            muertos = [wid for wid,w in estado['workers'].items()
                       if ahora - w.get('ts_ultimo',0) > 120]
            for wid in muertos:
                estado['workers'].pop(wid, None)

threading.Thread(target=limpiar_workers, daemon=True).start()


# ── endpoints API ─────────────────────────────────────────────────────────────

@app.route('/mejor')
def get_mejor():
    with estado['lock']:
        return jsonify({
            'N': N, 'OPT': OPT,
            'E': estado['mejor_E'],
            'F': estado['mejor_F'],
            'seq': estado['mejor_seq'],
            'ts': estado['mejor_ts'],
        })


@app.route('/reportar', methods=['POST'])
def reportar():
    data = request.get_json(silent=True) or {}
    E       = data.get('E', 999999)
    seq     = data.get('seq', '')
    worker  = data.get('worker_id', 'anon')
    tandas  = data.get('tandas', 0)
    cpu     = data.get('cpu_pct', 0)
    dispositivo = data.get('dispositivo', 'desconocido')

    nuevo_record = False
    with estado['lock']:
        # Actualizar stats del worker
        estado['workers'][worker] = {
            'E':          E,
            'tandas':     tandas,
            'cpu':        cpu,
            'dispositivo': dispositivo,
            'ts_ultimo':  time.time(),
            'ts_str':     datetime.now().strftime('%H:%M:%S'),
        }

        # Nuevo récord global?
        if E < estado['mejor_E']:
            estado['mejor_E']      = E
            estado['mejor_F']      = round(N*N/(2.0*E), 6)
            estado['mejor_seq']    = seq
            estado['mejor_ts']     = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            estado['mejor_worker'] = worker
            nuevo_record = True
            estado['records'].append({
                'E': E, 'F': estado['mejor_F'],
                'worker': worker, 'dispositivo': dispositivo,
                'ts': estado['mejor_ts'],
            })
            estado['records'] = estado['records'][-50:]  # últimos 50
            guardar_disco(E, seq)
            print(f"  ★ NUEVO RÉCORD  E={E}  F={estado['mejor_F']:.4f}"
                  f"  worker={worker}  ({dispositivo})")

    return jsonify({
        'aceptado': True,
        'nuevo_record': nuevo_record,
        'mejor_E': estado['mejor_E'],
        'mejor_seq': estado['mejor_seq'],
    })


@app.route('/ping', methods=['POST'])
def ping():
    data    = request.get_json(silent=True) or {}
    worker  = data.get('worker_id', 'anon')
    tandas  = data.get('tandas', 0)
    cpu     = data.get('cpu_pct', 0)
    E_local = data.get('E_local', 999999)
    dispositivo = data.get('dispositivo', '?')

    with estado['lock']:
        if worker in estado['workers']:
            estado['workers'][worker].update({
                'tandas': tandas, 'cpu': cpu,
                'ts_ultimo': time.time(),
                'ts_str': datetime.now().strftime('%H:%M:%S'),
                'E': E_local,
            })
        else:
            estado['workers'][worker] = {
                'E': E_local, 'tandas': tandas, 'cpu': cpu,
                'dispositivo': dispositivo,
                'ts_ultimo': time.time(),
                'ts_str': datetime.now().strftime('%H:%M:%S'),
            }
        return jsonify({'mejor_E': estado['mejor_E'],
                        'mejor_seq': estado['mejor_seq']})


@app.route('/workers')
def get_workers():
    with estado['lock']:
        return jsonify(list(estado['workers'].items()))


@app.route('/records')
def get_records():
    with estado['lock']:
        return jsonify(estado['records'][-20:])


# ── dashboard web ─────────────────────────────────────────────────────────────

DASHBOARD = '''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LABS Distribuido — N={{ N }}</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
     background:#0f0f0f;color:#e0e0e0;min-height:100vh;padding:20px}
h1{font-size:1.4rem;font-weight:600;color:#fff;margin-bottom:4px}
.sub{color:#888;font-size:.85rem;margin-bottom:24px}
.card{background:#1a1a1a;border:1px solid #2a2a2a;border-radius:12px;
      padding:20px;margin-bottom:16px}
.global{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin-bottom:20px}
.stat{background:#1a1a1a;border:1px solid #2a2a2a;border-radius:10px;padding:16px;text-align:center}
.stat-val{font-size:1.8rem;font-weight:700;color:#a78bfa;line-height:1}
.stat-lbl{font-size:.75rem;color:#888;margin-top:4px;text-transform:uppercase;letter-spacing:.05em}
.workers-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.worker{background:#111;border:1px solid #2a2a2a;border-radius:10px;padding:14px;position:relative}
.worker.active{border-color:#4ade80}
.w-name{font-weight:600;font-size:.95rem;margin-bottom:8px;display:flex;align-items:center;gap:8px}
.dot{width:8px;height:8px;border-radius:50%;background:#4ade80;flex-shrink:0}
.dot.idle{background:#888}
.w-rows{display:flex;flex-direction:column;gap:4px}
.w-row{display:flex;justify-content:space-between;font-size:.8rem;color:#aaa}
.w-row span:last-child{color:#e0e0e0;font-weight:500}
.bar-wrap{margin-top:8px}
.bar-lbl{font-size:.7rem;color:#666;margin-bottom:2px}
.bar{height:6px;background:#222;border-radius:3px;overflow:hidden}
.bar-fill{height:100%;border-radius:3px;transition:width .5s}
.bar-cpu{background:linear-gradient(90deg,#818cf8,#a78bfa)}
.progress{background:linear-gradient(90deg,#34d399,#10b981)}
.records{max-height:240px;overflow-y:auto}
.rec{display:flex;justify-content:space-between;align-items:center;
     padding:8px 0;border-bottom:1px solid #222;font-size:.82rem}
.rec:last-child{border:none}
.rec-e{font-weight:700;color:#a78bfa}
.rec-w{color:#888;font-size:.75rem}
.opt-badge{background:#065f46;color:#34d399;padding:2px 8px;border-radius:20px;
           font-size:.7rem;font-weight:600;margin-left:8px}
.seq{font-family:monospace;font-size:.7rem;color:#555;word-break:break-all;
     margin-top:8px;padding:8px;background:#111;border-radius:6px;
     max-height:60px;overflow:hidden}
</style>
</head>
<body>
<h1>⚡ LABS Distribuido — N={{ N }}</h1>
<p class="sub">Objetivo E={{ OPT }} (F≥{{ "%.4f"|format(N*N/(2.0*OPT)) }})  ·  Se actualiza cada 3s</p>

<div class="global" id="global-stats">
  <div class="stat"><div class="stat-val" id="g-E">—</div><div class="stat-lbl">Mejor E</div></div>
  <div class="stat"><div class="stat-val" id="g-F">—</div><div class="stat-lbl">Factor F</div></div>
  <div class="stat"><div class="stat-val" id="g-W">0</div><div class="stat-lbl">Workers activos</div></div>
  <div class="stat"><div class="stat-val" id="g-R">0</div><div class="stat-lbl">Récords totales</div></div>
</div>

<div class="card">
  <h2 style="font-size:.9rem;color:#888;margin-bottom:12px;text-transform:uppercase;letter-spacing:.05em">Workers conectados</h2>
  <div class="workers-grid" id="workers-grid"><p style="color:#555;font-size:.85rem">Esperando workers...</p></div>
</div>

<div class="card">
  <h2 style="font-size:.9rem;color:#888;margin-bottom:12px;text-transform:uppercase;letter-spacing:.05em">Historial de récords</h2>
  <div class="records" id="records-list"><p style="color:#555;font-size:.85rem">Sin récords aún</p></div>
</div>

<div class="card">
  <h2 style="font-size:.9rem;color:#888;margin-bottom:8px;text-transform:uppercase;letter-spacing:.05em">Mejor secuencia actual</h2>
  <div class="seq" id="best-seq">—</div>
</div>

<script>
const N={{ N }}, OPT={{ OPT }};
let records_count=0;

async function update(){
  try{
    const [mj, ws, rc] = await Promise.all([
      fetch('/mejor').then(r=>r.json()),
      fetch('/workers').then(r=>r.json()),
      fetch('/records').then(r=>r.json()),
    ]);

    // Global stats
    document.getElementById('g-E').textContent = mj.E < 999999 ? mj.E : '—';
    document.getElementById('g-F').textContent = mj.E < 999999 ? mj.F.toFixed(4) : '—';
    document.getElementById('g-W').textContent = ws.length;
    document.getElementById('g-R').textContent = rc.length;
    document.getElementById('best-seq').textContent = mj.seq || '—';

    // Workers
    const grid = document.getElementById('workers-grid');
    if(ws.length === 0){
      grid.innerHTML = '<p style="color:#555;font-size:.85rem">Esperando workers...</p>';
    } else {
      grid.innerHTML = ws.map(([wid, w])=>{
        const cpu = Math.min(100, w.cpu||0);
        const INICIO = N < 80 ? 543 : N < 100 ? 700 : 850;
        const RANGO  = INICIO - OPT;
        const E_w = w.E || INICIO;
        const avance = Math.max(0, Math.min(100, (RANGO-(E_w-OPT))*100/RANGO));
        const isActive = (Date.now()/1000 - (w.ts_ultimo||0)) < 60;
        return `<div class="worker ${isActive?'active':''}">
          <div class="w-name"><div class="dot ${isActive?'':'idle'}"></div>${wid}</div>
          <div class="w-rows">
            <div class="w-row"><span>Dispositivo</span><span>${w.dispositivo||'?'}</span></div>
            <div class="w-row"><span>Mejor E local</span><span>${E_w < 999999 ? E_w : '—'}</span></div>
            <div class="w-row"><span>Tandas</span><span>${(w.tandas||0).toLocaleString()}</span></div>
            <div class="w-row"><span>Último ping</span><span>${w.ts_str||'—'}</span></div>
          </div>
          <div class="bar-wrap">
            <div class="bar-lbl">CPU ${cpu}%</div>
            <div class="bar"><div class="bar-fill bar-cpu" style="width:${cpu}%"></div></div>
          </div>
          <div class="bar-wrap">
            <div class="bar-lbl">Progreso ${avance.toFixed(1)}%</div>
            <div class="bar"><div class="bar-fill progress" style="width:${avance}%"></div></div>
          </div>
        </div>`;
      }).join('');
    }

    // Records
    const rl = document.getElementById('records-list');
    if(rc.length === 0){
      rl.innerHTML = '<p style="color:#555;font-size:.85rem">Sin récords aún</p>';
    } else {
      rl.innerHTML = [...rc].reverse().map(r=>`
        <div class="rec">
          <div>
            <span class="rec-e">E=${r.E}</span>
            ${r.E <= OPT ? '<span class="opt-badge">¡ÓPTIMO!</span>' : ''}
            <span class="rec-w"> — ${r.worker} (${r.dispositivo})</span>
          </div>
          <div style="color:#555;font-size:.75rem">${r.ts}</div>
        </div>`).join('');
    }

  } catch(e){ console.error(e); }
}

update();
setInterval(update, 3000);
</script>
</body>
</html>'''

@app.route('/')
def dashboard():
    return render_template_string(DASHBOARD, N=N, OPT=OPT)


# ── worker web (para iPhone/iPad en navegador) ────────────────────────────────

WORKER_WEB = '''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LABS Worker</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,sans-serif;background:#0f0f0f;color:#e0e0e0;
     padding:24px;min-height:100vh;display:flex;flex-direction:column;gap:16px}
h1{font-size:1.3rem;font-weight:700;color:#fff}
.card{background:#1a1a1a;border:1px solid #2a2a2a;border-radius:12px;padding:16px}
.stat{font-size:2rem;font-weight:700;color:#a78bfa}
.lbl{font-size:.8rem;color:#888;margin-top:2px;text-transform:uppercase;letter-spacing:.05em}
.btn{width:100%;padding:14px;border-radius:10px;border:none;font-size:1rem;
     font-weight:600;cursor:pointer;transition:all .2s}
.btn-start{background:#7c3aed;color:#fff}
.btn-stop{background:#374151;color:#e0e0e0}
.log{font-family:monospace;font-size:.75rem;color:#6ee7b7;
     max-height:200px;overflow-y:auto;word-break:break-all}
.status-dot{display:inline-block;width:8px;height:8px;border-radius:50%;
            background:#888;margin-right:6px;vertical-align:middle}
.status-dot.running{background:#4ade80;animation:pulse 1s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}
input{background:#111;border:1px solid #333;border-radius:8px;color:#e0e0e0;
      padding:10px 12px;width:100%;font-size:.9rem;margin-top:6px}
label{font-size:.82rem;color:#888}
</style>
</head>
<body>
<h1>⚡ LABS Worker</h1>

<div class="card">
  <label>Tu nombre (para el dashboard)</label>
  <input type="text" id="worker-name" placeholder="ej: iPhone-Juan" value="">
</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
  <div class="card"><div class="stat" id="stat-E">—</div><div class="lbl">Mejor E local</div></div>
  <div class="card"><div class="stat" id="stat-T">0</div><div class="lbl">Tandas</div></div>
  <div class="card"><div class="stat" id="stat-G">—</div><div class="lbl">Mejor E global</div></div>
  <div class="card"><div class="stat" id="stat-F">—</div><div class="lbl">Factor F</div></div>
</div>

<button class="btn btn-start" id="btn" onclick="toggleWorker()">▶ Iniciar búsqueda</button>

<div class="card">
  <p style="font-size:.8rem;color:#888;margin-bottom:8px">
    <span class="status-dot" id="dot"></span>
    <span id="status-txt">Detenido</span>
  </p>
  <div class="log" id="log"></div>
</div>

<script>
const N={{ N }}, OPT={{ OPT }};
let running=false, tandas=0, mejorE=999999, mejorSeq='';
let workerInterval=null, pingInterval=null;

function log(msg){
  const el=document.getElementById('log');
  const ts=new Date().toLocaleTimeString();
  el.innerHTML = `<div>[${ts}] ${msg}</div>` + el.innerHTML;
}

function workerId(){
  let n=document.getElementById('worker-name').value.trim();
  return n || ('iPhone-'+Math.random().toString(36).slice(2,6));
}

// Tabú simple en JavaScript (más lento que C pero funciona en navegador)
function calcularC(s){
  const n=s.length, C=new Array(n).fill(0);
  for(let k=1;k<n;k++){
    let c=0;
    for(let i=0;i<n-k;i++) c+=s[i]*s[i+k];
    C[k]=c;
  }
  return C;
}

function energia(C,n){
  let E=0;
  for(let k=1;k<n;k++) E+=C[k]*C[k];
  return E;
}

function tabuStep(s,C,n,tabuH,it,bestE,tenure){
  let mj=-1,mdE=Infinity,rj=0,rdE=Infinity;
  for(let j=0;j<n;j++){
    const sj=s[j];let dE=0;
    for(let k=1;k<n;k++){
      let oc=C[k],nc=oc;
      if(j+k<n) nc-=2*sj*s[j+k];
      if(j>=k)  nc-=2*sj*s[j-k];
      dE+=nc*nc-oc*oc;
    }
    if(dE<rdE){rdE=dE;rj=j;}
    if((tabuH[j]<=it||(bestE+dE<bestE))&&dE<mdE){mdE=dE;mj=j;}
  }
  const j=mj>=0?mj:rj, dE=mj>=0?mdE:rdE, sj=s[j];
  for(let k=1;k<n;k++){
    if(j+k<n) C[k]-=2*sj*s[j+k];
    if(j>=k)  C[k]-=2*sj*s[j-k];
  }
  s[j]=-sj;
  tabuH[j]=it+tenure;
  return dE;
}

function seqStr(s){ return s.map(x=>x>0?'+':'-').join(''); }

async function runaTanda(){
  if(!running) return;
  const n=N;
  // Inicio aleatorio o desde mejor global
  let s;
  if(mejorSeq && Math.random()<0.3){
    s=[...mejorSeq].map(c=>c==='+'?1:-1);
    const k=Math.floor(n/4+Math.random()*n/4);
    const pos=[...Array(n).keys()].sort(()=>Math.random()-.5).slice(0,k);
    pos.forEach(p=>s[p]*=-1);
  } else {
    s=Array.from({length:n},()=>Math.random()<.5?1:-1);
  }

  const C=calcularC(s);
  let E=energia(C,n);
  let bE=E, bs=[...s];
  const tabuH=new Array(n).fill(-1);
  const tenure=Math.max(4,Math.floor(n/4));
  const ITERS=Math.min(3000, n*40); // limitado para no congelar el navegador

  for(let it=0;it<ITERS;it++){
    const dE=tabuStep(s,C,n,tabuH,it,bE,tenure);
    E+=dE;
    if(E<bE){ bE=E; bs=[...s]; }
  }

  tandas++;
  document.getElementById('stat-T').textContent=tandas;

  if(bE<mejorE){
    mejorE=bE;
    mejorSeq=seqStr(bs);
    document.getElementById('stat-E').textContent=mejorE;
    document.getElementById('stat-F').textContent=(n*n/(2*mejorE)).toFixed(4);
    log(`★ NUEVO E=${mejorE}  F=${(n*n/(2*mejorE)).toFixed(4)}`);
    await reportar(bE, mejorSeq);
  }

  // Siguiente tanda sin bloquear UI
  if(running) setTimeout(runaTanda, 10);
}

async function reportar(E, seq){
  try{
    const r=await fetch('/reportar',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({
        E, seq, worker_id:workerId(),
        tandas, cpu_pct:85,
        dispositivo: /iPhone|iPad/.test(navigator.userAgent)?'iPhone/iPad':'Web'
      })
    }).then(r=>r.json());
    if(r.nuevo_record) log(`🌐 ¡RÉCORD GLOBAL! E=${E}`);
    if(r.mejor_E < mejorE){
      document.getElementById('stat-G').textContent=r.mejor_E;
      mejorSeq=r.mejor_seq||mejorSeq;
    }
  }catch(e){ log('Error reportando: '+e.message); }
}

async function pingServidor(){
  try{
    const r=await fetch('/ping',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({
        worker_id:workerId(), tandas, cpu_pct:85,
        E_local:mejorE,
        dispositivo:/iPhone|iPad/.test(navigator.userAgent)?'iPhone/iPad':'Web'
      })
    }).then(r=>r.json());
    document.getElementById('stat-G').textContent=r.mejor_E<999999?r.mejor_E:'—';
    if(r.mejor_seq) mejorSeq=r.mejor_seq;
  }catch(e){}
}

function toggleWorker(){
  running=!running;
  const btn=document.getElementById('btn');
  const dot=document.getElementById('dot');
  const txt=document.getElementById('status-txt');
  if(running){
    btn.textContent='⏹ Detener';
    btn.className='btn btn-stop';
    dot.className='status-dot running';
    txt.textContent='Buscando...';
    log('Iniciando búsqueda N='+N+' OPT='+OPT);
    runaTanda();
    pingInterval=setInterval(pingServidor,15000);
  } else {
    btn.textContent='▶ Iniciar búsqueda';
    btn.className='btn btn-start';
    dot.className='status-dot';
    txt.textContent='Detenido';
    clearInterval(pingInterval);
    log('Detenido.');
  }
}

// Cargar mejor global al entrar
fetch('/mejor').then(r=>r.json()).then(d=>{
  if(d.E<999999){
    document.getElementById('stat-G').textContent=d.E;
    mejorSeq=d.seq||'';
    log('Mejor global actual: E='+d.E);
  }
});
</script>
</body>
</html>'''

@app.route('/worker')
def worker_web():
    return render_template_string(WORKER_WEB, N=N, OPT=OPT)


# ── worker script para Android (Termux) ──────────────────────────────────────

WORKER_ANDROID = '''#!/usr/bin/env python3
"""
worker_android.py — Worker para Android con Termux.
Usa el motor C nativo via ctypes — máxima velocidad.

Setup en Termux:
  pkg install python clang
  pip install requests
  # Copiar labs_motor.c al mismo directorio
  gcc -O3 -march=native -ffast-math -shared -fPIC -o labs_motor.so labs_motor.c
  python3 worker_android.py http://IP_DE_TU_PC:5000 MiAndroid

Uso:
  python3 worker_android.py [URL_SERVIDOR] [MI_NOMBRE]
"""
import sys, os, ctypes, random, time, json, math
try: import requests
except: os.system("pip install requests"); import requests

SERVIDOR = sys.argv[1] if len(sys.argv)>1 else "http://192.168.1.X:5000"
NOMBRE   = sys.argv[2] if len(sys.argv)>2 else "Android"
DIR      = os.path.dirname(os.path.abspath(__file__))

# Obtener N y OPT del servidor
try:
    info = requests.get(f"{SERVIDOR}/mejor", timeout=5).json()
    N    = info.get('N', 90)
    OPT  = info.get('OPT', 500)
    print(f"  Conectado al servidor: N={N}  OPT={OPT}")
except Exception as e:
    print(f"ERROR conectando a {SERVIDOR}: {e}")
    sys.exit(1)

# Compilar y cargar motor C
def compilar():
    src = os.path.join(DIR,'labs_motor.c')
    lib = os.path.join(DIR,'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src)>os.path.getmtime(lib):
        print("  Compilando motor C...")
        os.system(f"gcc -O3 -ffast-math -shared -fPIC -o {lib} {src}")
    l = ctypes.CDLL(lib)
    l.labs_rng_seed.restype  = None
    l.labs_rng_seed.argtypes = [ctypes.c_uint64]
    l.labs_tabu_run.restype  = ctypes.c_longlong
    l.labs_tabu_run.argtypes = [
        ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_longlong,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_int)]
    return l

lib = compilar()
rng = random.Random()
mejorE  = 999999
mejorSeq = ''
tandas   = 0

def sa_calentar(s,N,rng):
    C=[0]*N
    for k in range(1,N):
        C[k]=sum(s[i]*s[i+k] for i in range(N-k))
    E=sum(C[k]*C[k] for k in range(1,N))
    T=10.0; ratio=(0.05/10.0)**(1.0/max(1,N*80))
    for _ in range(max(3000,N*80)):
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

def reportar(E,seq):
    try:
        r=requests.post(f"{SERVIDOR}/reportar",json={
            'E':E,'seq':seq,'worker_id':NOMBRE,
            'tandas':tandas,'cpu_pct':95,'dispositivo':'Android-Termux'
        },timeout=5).json()
        if r.get('nuevo_record'): print(f"  ★ RÉCORD GLOBAL E={E}")
        return r.get('mejor_E',999999), r.get('mejor_seq','')
    except: return mejorE, mejorSeq

def ping():
    try:
        r=requests.post(f"{SERVIDOR}/ping",json={
            'worker_id':NOMBRE,'tandas':tandas,'cpu_pct':95,
            'E_local':mejorE,'dispositivo':'Android-Termux'
        },timeout=5).json()
        return r.get('mejor_E',999999), r.get('mejor_seq','')
    except: return mejorE, mejorSeq

print(f"  Worker '{NOMBRE}' iniciado — N={N}  OPT={OPT}")
print(f"  Servidor: {SERVIDOR}")
print(f"  Ctrl+C para detener\\n")

t_ping=time.time()
while True:
    try:
        # Inicio
        if mejorSeq and rng.random()<0.3:
            s=[1 if c=='+' else -1 for c in mejorSeq]
            k=rng.randint(N//4,N//3)
            for p in rng.sample(range(N),k): s[p]*=-1
        else:
            s=[rng.choice([-1,1]) for _ in range(N)]
            _,s=sa_calentar(s,N,rng)

        lib.labs_rng_seed(ctypes.c_uint64(rng.randint(1,2**63)))
        s_in=(ctypes.c_int*N)(*s); s_best=(ctypes.c_int*N)()
        E=lib.labs_tabu_run(
            s_in,ctypes.c_int(N),ctypes.c_longlong(OPT),
            ctypes.c_int(30_000_000),ctypes.c_int(max(4,N//4)),
            ctypes.c_int(2*N),ctypes.c_int(150),s_best)
        s_res=list(s_best)
        seq=''.join('+' if x>0 else '-' for x in s_res)
        tandas+=1

        if E<mejorE:
            mejorE=E; mejorSeq=seq
            print(f"  [t={tandas}] NUEVO E={mejorE}  F={N*N/(2.0*mejorE):.4f}")
            gE,gSeq=reportar(E,seq)
            if gSeq: mejorSeq=gSeq
            if gE<mejorE: mejorE=gE
            if mejorE<=OPT: print("  ¡ÓPTIMO GLOBAL!"); break

        if time.time()-t_ping>15:
            gE,gSeq=ping()
            if gSeq and gE<mejorE: mejorE=gE; mejorSeq=gSeq
            t_ping=time.time()
            print(f"  [t={tandas}] E_local={mejorE}  E_global={gE}",flush=True)

    except KeyboardInterrupt:
        print(f"\\n  Detenido. Tandas={tandas}  Mejor E={mejorE}")
        break
    except Exception as e:
        print(f"  Error: {e}"); time.sleep(2)
'''

@app.route('/worker_android.py')
def descargar_worker_android():
    from flask import Response
    # Inyectar la IP del servidor automáticamente
    host = request.host
    script = WORKER_ANDROID.replace(
        'http://192.168.1.X:5000', f'http://{host}')
    return Response(script, mimetype='text/plain',
                    headers={'Content-Disposition':
                             'attachment;filename=worker_android.py'})


# ── main ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    cargar_disco()
    ip = os.popen("hostname -I 2>/dev/null | awk '{print $1}'").read().strip()
    print(f"\n{'='*55}")
    print(f"  LABS DISTRIBUIDO — N={N}  OPT={OPT}")
    print(f"{'='*55}")
    print(f"\n  Dashboard:    http://{ip}:5000")
    print(f"  iPhone/iPad:  http://{ip}:5000/worker")
    print(f"  Android:      http://{ip}:5000/worker_android.py")
    print(f"\n  Para acceso mundial instala ngrok:")
    print(f"    ngrok http 5000")
    print(f"\n{'='*55}\n")
    app.run(host='0.0.0.0', port=5000, debug=False)
