#!/usr/bin/env python3
"""
🚀 APLICACIÓN: BIOLOGÍA COMPUTACIONAL
Usando la fórmula universal para predecir la dificultad
"""

import math
import random
import json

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
    return 1.5 * (phi_n / mod4) + 1.5 * max_f + 1

def es_fallo(n):
    fn = F(n)
    umbral = 8 if n < 20 else 10
    return fn > umbral

def predecir_dificultad_biologia(n_secuencias, longitud):
    """Predice la dificultad del alineamiento de secuencias."""
    n = n_secuencias + longitud // 10
    dificultad = es_fallo(n)
    
    if dificultad:
        return {
            'dificultad': 'ALTA',
            'mensaje': 'El alineamiento es complejo. Se recomienda usar algoritmos avanzados.',
            'estrategia': 'Usar alineamiento múltiple con optimización',
            'tiempo_estimado': 'Alto (varias horas)',
            'recomendacion': 'Implementar BLAST o Clustal Omega'
        }
    else:
        return {
            'dificultad': 'BAJA',
            'mensaje': 'El alineamiento es simple.',
            'estrategia': 'Usar alineamiento por pares básico',
            'tiempo_estimado': 'Bajo (minutos)',
            'recomendacion': 'Usar Needleman-Wunsch básico'
        }

def recomendar_algoritmo(n_secuencias, longitud):
    """Recomienda el algoritmo según la dificultad."""
    if es_fallo(n_secuencias + longitud // 10):
        return {
            'algoritmo': 'Clustal Omega (alineamiento múltiple)',
            'complejidad': 'O(n² log n)',
            'memoria': 'Alta (>16GB)'
        }
    else:
        return {
            'algoritmo': 'Needleman-Wunsch (alineamiento por pares)',
            'complejidad': 'O(n²)',
            'memoria': 'Baja (<4GB)'
        }

print("=" * 70)
print("  🚀 APLICACIÓN: BIOLOGÍA COMPUTACIONAL")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA ALINEAMIENTO DE SECUENCIAS:")
print(f"  {'Secuencias':>12} {'Longitud':>10} {'Dificultad':>15} {'Algoritmo':>35}")
print("-" * 75)

for secuencias in [10, 50, 100]:
    for longitud in [100, 500, 1000]:
        dificultad = predecir_dificultad_biologia(secuencias, longitud)
        algoritmo = recomendar_algoritmo(secuencias, longitud)
        print(f"  {secuencias:>12} {longitud:>10} {dificultad['dificultad']:>15} {algoritmo['algoritmo'][:35]:>35}")

print("\n  📌 EJEMPLO DE USO:")
print("  Para 50 secuencias de 500 bases:")
biologia = predecir_dificultad_biologia(50, 500)
print(f"    - Dificultad: {biologia['dificultad']}")
print(f"    - Estrategia: {biologia['estrategia']}")
print(f"    - Recomendación: {biologia['recomendacion']}")

print("\n" + "=" * 70)
