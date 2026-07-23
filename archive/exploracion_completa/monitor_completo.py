#!/usr/bin/env python3
"""
📊 MONITOR COMPLETO — Muestra todo el progreso en tiempo real
"""

import os
import json
import time
import subprocess

print("\n" + "=" * 70)
print("  📊 MONITOR COMPLETO DE LABS")
print("  Mostrando progreso en tiempo real")
print("=" * 70)

def get_mejor_E(N):
    path = f"mejor_N{N}.json"
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            return data['E']
    return None

def get_ultimo_N():
    """Encuentra el último N completado."""
    for N in range(199, 182, -1):
        if os.path.exists(f"mejor_N{N}.json"):
            return N
    return 182

def formato_tiempo(segundos):
    m = segundos // 60
    s = segundos % 60
    return f"{m:02d}:{s:02d}"

# Limpiar pantalla
os.system('clear' if os.name == 'posix' else 'cls')

while True:
    os.system('clear' if os.name == 'posix' else 'cls')
    
    print("\n" + "=" * 70)
    print("  📊 MONITOR COMPLETO DE LABS")
    print("  " + time.strftime("%H:%M:%S"))
    print("=" * 70)
    
    # ============================================================
    # 1. ESCALERA DEFINITIVA (N=183-199)
    # ============================================================
    print("\n  🪜 ESCALERA DEFINITIVA (N=183-199):")
    print(f"  {'N':>5} {'Mejor E':>12} {'Estado':>15} {'F':>10}")
    print("  " + "-" * 50)
    
    for N in range(183, 200):
        E = get_mejor_E(N)
        if E:
            F = (N * N) / (2.0 * E)
            print(f"  {N:>5} {E:>12} {'✅ COMPLETADO':>15} {F:>10.4f}")
        else:
            print(f"  {N:>5} {'---':>12} {'⏳ EN PROGRESO':>15} {'---':>10}")
    
    # ============================================================
    # 2. ÚLTIMO N COMPLETADO
    # ============================================================
    ultimo = get_ultimo_N()
    print(f"\n  📌 ÚLTIMO N COMPLETADO: {ultimo}")
    
    # ============================================================
    # 3. HÍBRIDO EXTREMO (N=90, 100)
    # ============================================================
    print("\n  ⚡ HÍBRIDO EXTREMO:")
    for N in [90, 100]:
        E = get_mejor_E(N)
        if E:
            F = (N * N) / (2.0 * E)
            print(f"    N={N}: E={E}  F={F:.4f}")
        else:
            print(f"    N={N}: ⏳ En progreso")
    
    # ============================================================
    # 4. ORÁCULO EN VIVO (predicciones vs realidad)
    # ============================================================
    print("\n  🔮 ORÁCULO EN VIVO:")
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
    # 5. ESTADÍSTICAS
    # ============================================================
    completados = sum(1 for N in range(183, 200) if get_mejor_E(N))
    total = 17
    progreso = (completados / total) * 100
    
    print(f"\n  📊 PROGRESO GENERAL: {completados}/{total} Ns completados ({progreso:.1f}%)")
    
    # ============================================================
    # 6. MEJORES RESULTADOS GLOBALES
    # ============================================================
    print("\n  🏆 MEJORES RESULTADOS GLOBALES:")
    records = {}
    for N in [70, 80, 90, 100, 110, 120, 183, 184]:
        E = get_mejor_E(N)
        if E:
            records[N] = E
    
    for N, E in sorted(records.items()):
        F = (N * N) / (2.0 * E)
        print(f"    N={N}: E={E}  F={F:.4f}")
    
    # ============================================================
    # 7. ACTUALIZACIÓN
    # ============================================================
    print("\n  🔄 Actualizando cada 10 segundos... (Ctrl+C para salir)")
    
    time.sleep(10)
