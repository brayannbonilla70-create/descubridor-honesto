#!/usr/bin/env python3
"""
Mapa completo del árbol de fallos.
"""

import math

# Datos actualizados
FALLOS_CONFIRMADOS = [
    109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181
]
CANDIDATOS = [53, 61, 83, 89, 127, 167, 179, 219, 227, 279, 299]

print("="*70)
print("  MAPA COMPLETO DEL ÁRBOL DE FALLOS")
print("="*70)

print("\n  FALLOS CONFIRMADOS:")
print(f"  {len(FALLOS_CONFIRMADOS)} números: {sorted(FALLOS_CONFIRMADOS)}")

print("\n  CANDIDATOS A VERIFICAR:")
for n in sorted(CANDIDATOS):
    nm1 = n - 1
    print(f"    {n:3d} ← {nm1:3d} = {n-1}")

print("\n  ESTRUCTURA DEL ÁRBOL:")
# Mostrar las conexiones principales
conexiones = {
    109: [3], 113: [7], 115: [5,23], 116: [5,23], 120: [7,17],
    123: [61], 128: [127], 139: [3,23], 140: [139], 145: [3],
    148: [3,7], 149: [37], 151: [3,5], 153: [19], 156: [5,31],
    160: [53], 168: [167], 171: [5,17], 180: [179], 181: [3,5]
}

print("\n  N → factores(N-1) que son fallos o candidatos:")
for n in sorted(FALLOS_CONFIRMADOS):
    if n in conexiones:
        print(f"    {n:3d} ← {conexiones[n]}")

print("\n" + "="*70)
