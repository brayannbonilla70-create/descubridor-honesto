#!/usr/bin/env python3
"""
🚀 SISTEMA EN TIEMPO REAL
Escucha peticiones y ejecuta búsquedas optimizadas
"""

import math
import time
import json
import random
import os
import subprocess

def phi(n):
    result = n
    d = 2
    while d*d <= n:
        if n % d == 0:
            while n % d == 0:
                n //= d
            result -= result // d
        d += 1
    if n > 1:
        result -= result // n
    return result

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

def max_factor(n):
    fs = factores(n)
    return max(fs) if fs else 1

def F(n):
    phi_n = phi(n)
    mod4 = n % 4
    if mod4 == 0:
        mod4 = 1
    max_f = max_factor(n-1)
    return (phi_n / mod4) + max_f

def es_fallo(n):
    return F(n) > 10

def recomendar_parametros(n):
    if es_fallo(n):
        semillas = 200 + int(F(n) * 10)
        iteraciones = 50_000_000
        estrategia = "intensiva"
    else:
        semillas = 50
        iteraciones = 10_000_000
        estrategia = "rápida"
    return semillas, iteraciones, estrategia

def consultar(n, ejecutar=False):
    """Consulta el sistema para un N dado."""
    semillas, iteraciones, estrategia = recomendar_parametros(n)
    
    resultado = {
        'N': n,
        'F(N)': F(n),
        'es_fallo': es_fallo(n),
        'dificultad': 'FALLO (difícil)' if es_fallo(n) else 'CUMPLE (fácil)',
        'semillas_recomendadas': semillas,
        'iteraciones_recomendadas': iteraciones,
        'estrategia': estrategia
    }
    
    return resultado

def demostrar():
    """Demuestra el sistema con varios N."""
    print("=" * 70)
    print("  🚀 SISTEMA EN TIEMPO REAL")
    print("=" * 70)
    
    Ns = [70, 80, 90, 100, 183, 186, 190, 200, 250]
    
    print("\n  📊 CONSULTAS EN TIEMPO REAL:")
    print(f"  {'N':>5} {'F(N)':>10} {'Dificultad':>20} {'Semillas':>12} {'Iteraciones':>15}")
    print("-" * 70)
    
    for n in Ns:
        r = consultar(n)
        print(f"  {n:>5} {r['F(N)']:>10.2f} {r['dificultad']:>20} {r['semillas_recomendadas']:>12} {r['iteraciones_recomendadas']:>15,}")
    
    print("\n  📌 EJEMPLO DE EJECUCIÓN:")
    print("  python3 sistema_tiempo_real.py 200")
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    demostrar()
