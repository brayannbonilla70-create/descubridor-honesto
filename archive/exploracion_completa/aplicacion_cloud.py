#!/usr/bin/env python3
"""
🚀 APLICACIÓN: ASIGNACIÓN DE RECURSOS EN CLOUD COMPUTING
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

def predecir_dificultad_cloud(n_servidores, n_tareas):
    """Predice la dificultad de asignar recursos en cloud."""
    n = n_servidores + n_tareas
    dificultad = es_fallo(n)
    
    if dificultad:
        return {
            'dificultad': 'ALTA',
            'mensaje': 'La asignación es difícil. Se recomienda usar algoritmos de optimización avanzados.',
            'estrategia': 'Usar programación entera mixta con heurísticas',
            'tiempo_estimado': 'Alto (varias horas)'
        }
    else:
        return {
            'dificultad': 'BAJA',
            'mensaje': 'La asignación es fácil.',
            'estrategia': 'Usar algoritmos greedy',
            'tiempo_estimado': 'Bajo (minutos)'
        }

def recomendar_instancias(n_servidores, n_tareas):
    """Recomienda el tipo de instancias para la asignación."""
    if es_fallo(n_servidores + n_tareas):
        return {
            'tipo': 'Instancias optimizadas (c5.xlarge)',
            'núcleos': 8,
            'memoria': '32GB'
        }
    else:
        return {
            'tipo': 'Instancias estándar (m5.large)',
            'núcleos': 2,
            'memoria': '8GB'
        }

print("=" * 70)
print("  🚀 APLICACIÓN: ASIGNACIÓN DE RECURSOS EN CLOUD")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA CLOUD COMPUTING:")
print(f"  {'Servidores':>10} {'Tareas':>10} {'Dificultad':>15} {'Instancias':>25}")
print("-" * 70)

for servidores in [10, 20, 50, 100]:
    for tareas in [10, 20, 50]:
        dificultad = predecir_dificultad_cloud(servidores, tareas)
        instancias = recomendar_instancias(servidores, tareas)
        print(f"  {servidores:>10} {tareas:>10} {dificultad['dificultad']:>15} {instancias['tipo'][:25]:>25}")

print("\n  📌 EJEMPLO DE USO:")
print("  Para 50 servidores y 100 tareas:")
cloud = predecir_dificultad_cloud(50, 100)
print(f"    - Dificultad: {cloud['dificultad']}")
print(f"    - Estrategia: {cloud['estrategia']}")
print(f"    - Tiempo estimado: {cloud['tiempo_estimado']}")

print("\n" + "=" * 70)
