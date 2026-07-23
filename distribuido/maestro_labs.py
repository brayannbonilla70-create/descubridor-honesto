#!/usr/bin/env python3
"""
EL EXPERIMENTO MAESTRO — Une todos los descubrimientos.
Predice, visualiza y analiza cualquier N.
"""

import math
import os
import json

# ========== DESCUBRIMIENTOS INYECTADOS ==========

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

REALES = {
    70: 335, 80: 492, 90: 685, 100: 754, 110: 979, 120: 1208,
    183: 3127, 184: 3144
}

def factores(n):
    f = []
    d = 2
    while d*d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f

def predecir_oraculo(N):
    if N in FALLOS:
        base = N**2 / 11
        if N % 4 == 2:
            return int(base * 0.85)
        return int(base * 1.0)
    return int(N**2 / 12)

def min_salto(N):
    return 8 if N % 4 == 2 else 4

def es_transicion(N):
    return N >= 183

def analizar(N):
    print("\n" + "="*70)
    print(f"  ANÁLISIS COMPLETO DE N={N}")
    print("="*70)
    
    # 1. Propiedades básicas
    print(f"\n  📊 PROPIEDADES BÁSICAS:")
    print(f"    N mod 4: {N % 4}")
    print(f"    N mod 8: {N % 8}")
    print(f"    min_salto: {min_salto(N)}")
    print(f"    ¿Fallo? {'SÍ' if N in FALLOS else 'NO'}")
    print(f"    ¿Transición? {'SÍ' if es_transicion(N) else 'NO'}")
    
    # 2. Predicción
    pred = predecir_oraculo(N)
    real = REALES.get(N, None)
    print(f"\n  🔮 PREDICCIÓN DE ENERGÍA:")
    print(f"    Predicción: {pred}")
    if real:
        error = (real - pred) / pred * 100
        print(f"    Real: {real} (error: {error:+.1f}%)")
    else:
        print(f"    Real: (desconocido)")
    
    # 3. Código genético
    fs = factores(N)
    fs_nm1 = factores(N-1)
    print(f"\n  🧬 CÓDIGO GENÉTICO:")
    print(f"    Factores de N: {fs}")
    print(f"    Factores de N-1: {fs_nm1}")
    
    # 4. Conexiones con fallos
    conexiones = [f for f in fs_nm1 if f in FALLOS]
    print(f"    Conexiones con fallos: {conexiones}")
    
    # 5. Calificación
    print(f"\n  📌 CALIFICACIÓN:")
    if N in FALLOS:
        print("    ⚠️  N es un FALLO (excepción a la regla)")
    elif N % 4 == 2:
        print("    ✅ N≡2 mod4 → min_salto=8 (regla cumplida)")
    else:
        print("    ✅ N cumple la regla estándar")
    
    print("\n" + "="*70)

def main():
    print("\n" + "="*70)
    print("  🧬 EXPERIMENTO MAESTRO DE LABS")
    print("  Une todos los descubrimientos")
    print("="*70)
    
    # Analizar N=183-199
    for N in range(183, 200):
        analizar(N)
    
    print("\n" + "="*70)
    print("  📊 RESUMEN DE PREDICCIONES:")
    print("="*70)
    print(f"  {'N':>5} {'Predicción':>12} {'Real':>10} {'Error':>10}")
    print("-"*45)
    for N in range(183, 200):
        pred = predecir_oraculo(N)
        real = REALES.get(N, None)
        if real:
            error = (real - pred) / pred * 100
            print(f"  {N:>5} {pred:>12} {real:>10} {error:>+9.1f}%")
        else:
            print(f"  {N:>5} {pred:>12} {'---':>10} {'---':>10}")

if __name__ == '__main__':
    main()
