#!/usr/bin/env python3
"""
📊 MONITOR COMPLETO V2 — Muestra el estado de TODOS los dispositivos
Incluye: CPU, tiempo activo, última E, y progreso de la escalera.
"""

import os
import json
import time
import subprocess
import requests
from datetime import datetime

print("\n" + "=" * 70)
print("  📊 MONITOR COMPLETO V2 — CON ESTADO DE DISPOSITIVOS")
print("=" * 70)

def get_mejor_E(N):
    path = f"mejor_N{N}.json"
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            return data['E']
    return None

def get_workers():
    """Obtiene la lista de workers del servidor."""
    try:
        r = requests.get("http://192.168.1.206:5000/estado_completo", timeout=2)
        return r.json().get('workers', [])
    except:
        return []

def get_worker_cpu(worker_id):
    """Intenta obtener CPU de un worker por SSH (simplificado)."""
    # Esto es un placeholder - la implementación real requeriría SSH
    return "?"

def formato_tiempo(segundos):
    if segundos < 60:
        return f"{segundos:.0f}s"
    elif segundos < 3600:
        return f"{segundos//60:.0f}m"
    else:
        h = segundos // 3600
        m = (segundos % 3600) // 60
        return f"{h}h{m:02d}m"

os.system('clear' if os.name == 'posix' else 'cls')

while True:
    os.system('clear' if os.name == 'posix' else 'cls')
    
    print("\n" + "=" * 70)
    print("  📊 MONITOR COMPLETO V2")
    print("  " + datetime.now().strftime("%H:%M:%S"))
    print("=" * 70)
    
    # ============================================================
    # 1. ESCALERA DEFINITIVA (N=183-199)
    # ============================================================
    print("\n  🪜 ESCALERA DEFINITIVA (N=183-199):")
    print(f"  {'N':>5} {'Mejor E':>12} {'Estado':>15} {'F':>10}")
    print("  " + "-" * 50)
    
    completados = 0
    for N in range(183, 200):
        E = get_mejor_E(N)
        if E:
            F = (N * N) / (2.0 * E)
            print(f"  {N:>5} {E:>12} {'✅ COMPLETADO':>15} {F:>10.4f}")
            completados += 1
        else:
            print(f"  {N:>5} {'---':>12} {'⏳ EN PROGRESO':>15} {'---':>10}")
    
    print(f"\n  📌 PROGRESO: {completados}/17 Ns completados ({completados/17*100:.1f}%)")
    
    # ============================================================
    # 2. DISPOSITIVOS ACTIVOS (CPU, TIEMPO, E)
    # ============================================================
    print("\n  📱 DISPOSITIVOS ACTIVOS:")
    print(f"  {'Dispositivo':<20} {'CPU %':>8} {'Tiempo':>10} {'Mejor E':>12} {'Tandas':>10} {'Último':>12}")
    print("  " + "-" * 80)
    
    workers = get_workers()
    for w in workers:
        nombre = w[0]
        data = w[1]
        disp = data.get('dispositivo', '?')
        E = data.get('E', '?')
        tandas = data.get('tandas', 0)
        ultimo = data.get('ts_str', '?')
        cpu = data.get('cpu_pct', '?')
        
        # Si el nombre contiene identificador del dispositivo
        if 'Tablet' in nombre or 'tablet' in disp.lower():
            disp_icon = '📱'
        elif 'Android' in nombre or 'android' in disp.lower():
            disp_icon = '🤖'
        elif 'iPhone' in nombre or 'iphone' in disp.lower() or 'Laura' in nombre:
            disp_icon = '📱'
        else:
            disp_icon = '💻'
        
        # Formatear tiempo si está disponible
        tiempo = data.get('ts_ultimo', 0)
        if tiempo:
            tiempo_str = formato_tiempo(time.time() - tiempo)
        else:
            tiempo_str = '?'
        
        print(f"  {disp_icon} {nombre:<18} {cpu:>8}% {tiempo_str:>10} {E:>12} {tandas:>10} {ultimo:>12}")
    
    if not workers:
        print("  ⚠️ No hay workers conectados al servidor")
    
    # ============================================================
    # 3. ORÁCULO EN VIVO (predicciones vs realidad)
    # ============================================================
    print("\n  🔮 ORÁCULO EN VIVO (N=183-199):")
    print(f"  {'N':>5} {'Predicción':>12} {'Real':>10} {'Diferencia':>12} {'Precisión':>10}")
    print("  " + "-" * 60)
    
    for N in range(183, 200):
        # Predicción
        if N in [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
                 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
                 188, 189, 191, 192, 193, 195, 196, 197, 199]:
            pred = int(N**2 / 11)
        else:
            pred = int(N**2 / 12)
        
        real = get_mejor_E(N)
        if real:
            diff = real - pred
            pct = (diff / pred) * 100
            precision = 100 - abs(pct)
            print(f"  {N:>5} {pred:>12} {real:>10} {diff:>+12} {precision:>9.1f}%")
        else:
            print(f"  {N:>5} {pred:>12} {'---':>10} {'---':>12} {'---':>10}")
    
    # ============================================================
    # 4. MEJORES RESULTADOS GLOBALES
    # ============================================================
    print("\n  🏆 MEJORES RESULTADOS GLOBALES:")
    records = {}
    for N in [70, 80, 90, 100, 110, 120, 183, 184, 185, 186, 187, 188, 189, 190]:
        E = get_mejor_E(N)
        if E:
            records[N] = E
    
    for N, E in sorted(records.items()):
        F = (N * N) / (2.0 * E)
        print(f"    N={N}: E={E}  F={F:.4f}")
    
    # ============================================================
    # 5. ACTUALIZACIÓN
    # ============================================================
    print("\n  🔄 Actualizando cada 10 segundos... (Ctrl+C para salir)")
    
    time.sleep(10)
