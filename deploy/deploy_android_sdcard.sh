#!/bin/bash
echo "=== DESPLEGANDO WORKER ANDROID (usando /sdcard) ==="

# Crear worker en /sdcard
cat > worker_android_optimized.py << 'INNEREOF'
#!/usr/bin/env python3
import os, sys, json, time, math, random, ctypes, subprocess, threading
from datetime import datetime

SERVIDOR = sys.argv[1] if len(sys.argv) > 1 else "http://192.168.1.206:5000"
NOMBRE_BASE = sys.argv[2] if len(sys.argv) > 2 else "Android"
N_HILOS = int(sys.argv[3]) if len(sys.argv) > 3 else 4

# Usar /sdcard (sin permisos especiales)
DIR = "/sdcard/descubridor-honesto"
N, OPT = 100, 620

def compilar_motor():
    src, lib = os.path.join(DIR, 'labs_motor.c'), os.path.join(DIR, 'labs_motor.so')
    if not os.path.exists(lib) or os.path.getmtime(src) > os.path.getmtime(lib):
        subprocess.run(['gcc', '-O3', '-ffast-math', '-shared', '-fPIC', '-o', lib, src], check=True)
    l = ctypes.CDLL(lib)
    l.labs_rng_seed.argtypes = [ctypes.c_uint64]
    l.labs_tabu_run.restype = ctypes.c_longlong
    l.labs_tabu_run.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_longlong,
                                ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                ctypes.POINTER(ctypes.c_int)]
    return l

def sa_calentar(s, N, rng, iters=None):
    if iters is None: iters = max(3000, N*80)
    s = s[:]
    C = [0]*N
    for k in range(1,N): C[k] = sum(s[i]*s[i+k] for i in range(N-k))
    E = sum(C[k]**2 for k in range(1,N))
    T, ratio = 10.0, (0.05/10.0)**(1.0/iters)
    for _ in range(iters):
        j = rng.randrange(N); sj = s[j]; dE = 0
        for k in range(1,N):
            oc, nc = C[k], C[k]
            if j+k < N: nc -= 2*sj*s[j+k]
            if j >= k: nc -= 2*sj*s[j-k]
            dE += nc*nc - oc*oc
        if dE <= 0 or rng.random() < math.exp(-dE/T):
            for k in range(1,N):
                if j+k < N: C[k] -= 2*sj*s[j+k]
                if j >= k: C[k] -= 2*sj*s[j-k]
            s[j], E = -sj, E + dE
        T *= ratio
    return E, s

def worker_hilo(wid):
    lib, rng = compilar_motor(), random.Random(wid*1234567 + int(time.time()))
    mejorE, mejors, tandas = 999999, None, 0
    nombre = f"{NOMBRE_BASE}-H{wid}"
    try:
        import requests
        r = requests.get(f"{SERVIDOR}/mejor", timeout=5).json()
        if r.get('seq') and len(r['seq']) == N:
            mejorE, mejors = r['E'], [1 if c=='+' else -1 for c in r['seq']]
    except: pass
    
    while True:
        if mejors and rng.random() < 0.4:
            inicio = mejors[:]
            for p in rng.sample(range(N), rng.randint(N//4, N//3)):
                inicio[p] *= -1
        else:
            inicio = [rng.choice([-1,1]) for _ in range(N)]
            _, inicio = sa_calentar(inicio, N, rng)
        
        lib.labs_rng_seed(rng.randint(1, 2**63))
        s_in = (ctypes.c_int*N)(*inicio)
        s_best = (ctypes.c_int*N)()
        E = lib.labs_tabu_run(s_in, N, OPT, 25_000_000, max(4,N//4), 2*N, 150, s_best)
        tandas += 1
        
        if E < mejorE:
            mejorE, mejors = int(E), list(s_best)
            seq = ''.join('+' if x>0 else '-' for x in mejors)
            try:
                import requests
                requests.post(f"{SERVIDOR}/reportar", json={
                    'E': mejorE, 'seq': seq, 'worker_id': nombre, 'tandas': tandas,
                    'cpu_pct': 90, 'dispositivo': 'Android', 'estrategia': 'tabu'
                }, timeout=5)
            except: pass
            print(f"[{nombre}] ★ E={mejorE}")

def main():
    global N, OPT
    try:
        import requests
        r = requests.get(f"{SERVIDOR}/mejor", timeout=5).json()
        N, OPT = r.get('N', 100), r.get('OPT', 620)
    except: pass
    print(f"Android worker | N={N} OPT={OPT} | {N_HILOS} hilos")
    for i in range(N_HILOS):
        threading.Thread(target=worker_hilo, args=(i,), daemon=True).start()
    while True: time.sleep(60)

if __name__ == '__main__':
    main()
INNEREOF

# Crear directorio en /sdcard
echo "📁 Creando directorio en /sdcard..."
adb shell "mkdir -p /sdcard/descubridor-honesto"

# Copiar archivos
echo "📄 Copiando archivos..."
adb push labs_motor.c /sdcard/descubridor-honesto/
adb push worker_android_optimized.py /sdcard/descubridor-honesto/

# Instalar dependencias en el teléfono (se ejecuta en el shell del teléfono)
echo "📦 Instalando dependencias (esto toma 1-2 minutos)..."
adb shell "pkg update -y -q" 2>/dev/null
adb shell "pkg install python clang -y -q" 2>/dev/null
adb shell "pip install requests -q" 2>/dev/null

# Compilar motor
echo "🔧 Compilando motor C..."
adb shell "cd /sdcard/descubridor-honesto && gcc -O3 -ffast-math -shared -fPIC -o labs_motor.so labs_motor.c"

echo ""
echo "✅ ARCHIVOS PREPARADOS EN /sdcard/descubridor-honesto/"
echo ""
echo "🔴 AHORA EN EL TELÉFONO (Termux):"
echo "   1. Abre Termux"
echo "   2. Ejecuta estos comandos:"
echo ""
echo "   cd /sdcard/descubridor-honesto"
echo "   python3 worker_android_optimized.py http://192.168.1.206:5000 Android1 4"
echo ""
echo "📌 Para que corra en segundo plano con tmux:"
echo "   tmux new -s labs"
echo "   cd /sdcard/descubridor-honesto"
echo "   python3 worker_android_optimized.py http://192.168.1.206:5000 Android1 4"
echo "   (Ctrl+B, luego D para salir)"
