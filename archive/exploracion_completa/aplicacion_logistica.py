#!/usr/bin/env python3
"""
🚀 APLICACIÓN: OPTIMIZACIÓN DE RUTAS DE LOGÍSTICA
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

def predecir_dificultad_ruta(n_entregas):
    """Predice la dificultad de optimizar rutas de logística."""
    n = n_entregas
    dificultad = es_fallo(n)
    
    if dificultad:
        return {
            'dificultad': 'ALTA',
            'mensaje': 'La ruta es difícil de optimizar. Se recomienda usar VRP avanzado.',
            'estrategia': 'Usar VRP con múltiples vehículos y ventanas de tiempo',
            'tiempo_estimado': 'Alto (varias horas)'
        }
    else:
        return {
            'dificultad': 'BAJA',
            'mensaje': 'La ruta es fácil de optimizar.',
            'estrategia': 'Usar VRP básico',
            'tiempo_estimado': 'Bajo (minutos)'
        }

def recomendar_vehiculos(n_entregas):
    """Recomienda el número de vehículos para la ruta."""
    if es_fallo(n_entregas):
        return n_entregas // 5 + 1
    else:
        return n_entregas // 10 + 1

print("=" * 70)
print("  🚀 APLICACIÓN: OPTIMIZACIÓN DE RUTAS DE LOGÍSTICA")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA RUTAS DE LOGÍSTICA:")
print(f"  {'Entregas':>10} {'Dificultad':>15} {'Vehículos':>12} {'Estrategia':>25}")
print("-" * 70)

for n in [10, 20, 50, 100, 200]:
    dificultad = predecir_dificultad_ruta(n)
    vehiculos = recomendar_vehiculos(n)
    print(f"  {n:>10} {dificultad['dificultad']:>15} {vehiculos:>12} {dificultad['estrategia'][:25]:>25}")

print("\n  📌 EJEMPLO DE USO:")
print("  Para una ruta de 100 entregas:")
ruta = predecir_dificultad_ruta(100)
print(f"    - Dificultad: {ruta['dificultad']}")
print(f"    - Estrategia: {ruta['estrategia']}")
print(f"    - Tiempo estimado: {ruta['tiempo_estimado']}")

print("\n" + "=" * 70)
