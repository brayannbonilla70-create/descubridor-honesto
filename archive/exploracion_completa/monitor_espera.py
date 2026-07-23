#!/usr/bin/env python3
"""
📊 MONITOR DE ESPERA
Muestra el progreso de la escalera N=200-250 en tiempo real
"""

import os
import time
import json

print("=" * 70)
print("  📊 MONITOR DE ESPERA — ESCALERA N=200-250")
print("  Actualizando cada 30 segundos... (Ctrl+C para salir)")
print("=" * 70)

while True:
    os.system('clear' if os.name == 'posix' else 'cls')
    
    print("\n" + "=" * 70)
    print("  📊 MONITOR DE ESPERA — ESCALERA N=200-250")
    print("  " + time.strftime("%H:%M:%S"))
    print("=" * 70)
    
    # Ver archivos generados
    print("\n  📁 ARCHIVOS GENERADOS:")
    for N in [200, 205, 210, 215, 220, 225, 230, 235, 240, 245, 250]:
        path = f"mejor_N{N}.json"
        if os.path.exists(path):
            with open(path) as f:
                data = json.load(f)
                E = data.get('E', '?')
                F = data.get('F', '?')
                print(f"  ✅ N={N}: E={E} F={F:.4f}")
        else:
            print(f"  ⏳ N={N}: Pendiente")
    
    # Ver progreso general
    completados = sum(1 for N in [200, 205, 210, 215, 220, 225, 230, 235, 240, 245, 250] 
                     if os.path.exists(f"mejor_N{N}.json"))
    total = 11
    print(f"\n  📊 PROGRESO: {completados}/{total} ({completados/total*100:.0f}%)")
    
    # Ver proceso
    print("\n  🔄 PROCESO ACTIVO:")
    os.system("ps aux | grep escalera_200_250 | grep -v grep | awk '{print \"  \" $0}'")
    
    print("\n  ⏳ Próxima actualización en 30 segundos...")
    time.sleep(30)
