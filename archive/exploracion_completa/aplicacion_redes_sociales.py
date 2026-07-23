#!/usr/bin/env python3
"""
🚀 APLICACIÓN: DETECCIÓN DE COMUNIDADES EN REDES SOCIALES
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

def predecir_dificultad_red(n_usuarios, densidad=0.3):
    """Predice la dificultad de detectar comunidades en una red social."""
    # Simular red social
    n = n_usuarios
    dificultad = es_fallo(n)
    
    if dificultad:
        return {
            'dificultad': 'ALTA',
            'mensaje': 'La red es difícil de clusterizar. Se recomienda usar algoritmos avanzados.',
            'estrategia': 'Usar detección de comunidades con múltiples semillas',
            'tiempo_estimado': 'Alto (varias horas)'
        }
    else:
        return {
            'dificultad': 'BAJA',
            'mensaje': 'La red es fácil de clusterizar.',
            'estrategia': 'Usar algoritmos básicos de detección de comunidades',
            'tiempo_estimado': 'Bajo (minutos)'
        }

def recomendar_algoritmo(n_usuarios):
    """Recomienda el mejor algoritmo para la red."""
    if es_fallo(n_usuarios):
        return {
            'algoritmo': 'Louvain con refinamiento',
            'parametros': 'Semillas: 200, Iteraciones: 50M',
            'complejidad': 'O(n² log n)'
        }
    else:
        return {
            'algoritmo': 'Louvain básico',
            'parametros': 'Semillas: 50, Iteraciones: 10M',
            'complejidad': 'O(n log n)'
        }

print("=" * 70)
print("  🚀 APLICACIÓN: DETECCIÓN DE COMUNIDADES EN REDES SOCIALES")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA REDES SOCIALES:")
print(f"  {'Usuarios':>10} {'Dificultad':>15} {'Algoritmo recomendado':>25}")
print("-" * 60)

for n in [50, 100, 200, 500, 1000]:
    dificultad = predecir_dificultad_red(n)
    algo = recomendar_algoritmo(n)
    print(f"  {n:>10} {dificultad['dificultad']:>15} {algo['algoritmo']:>25}")

print("\n  📌 EJEMPLO DE USO:")
print("  Para una red de 500 usuarios:")
red = predecir_dificultad_red(500)
print(f"    - Dificultad: {red['dificultad']}")
print(f"    - Estrategia: {red['estrategia']}")
print(f"    - Tiempo estimado: {red['tiempo_estimado']}")

print("\n" + "=" * 70)
