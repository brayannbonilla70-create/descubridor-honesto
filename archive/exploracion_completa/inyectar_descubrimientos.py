#!/usr/bin/env python3
"""
Inyectar todos los descubrimientos en el programa principal.
"""

import os, sys, json, random, math, ctypes, subprocess

DIR = os.path.dirname(os.path.abspath(__file__))

# ========== DESCUBRIMIENTOS ==========

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

def es_fallo(N):
    return N in FALLOS

def min_salto(N):
    return 8 if N % 4 == 2 else 4

def es_transicion(N):
    return N >= 183

# ========== NUEVA ESCALERA CON DESCUBRIMIENTOS ==========

def escalera_inteligente():
    print("\n" + "="*70)
    print("  ESCALERA INTELIGENTE (con descubrimientos inyectados)")
    print("="*70)
    
    for N in range(183, 200):
        # Ajustar timeouts según descubrimientos
        if es_fallo(N):
            timeout = 20  # 20 minutos para fallos
            print(f"\n  N={N} (FALLO) → timeout={timeout}min")
        elif es_transicion(N):
            timeout = 15  # 15 minutos para transición
            print(f"\n  N={N} (TRANSICIÓN) → timeout={timeout}min")
        else:
            timeout = 10  # 10 minutos para normales
            print(f"\n  N={N} → timeout={timeout}min")

if __name__ == '__main__':
    escalera_inteligente()
