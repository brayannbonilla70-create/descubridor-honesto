#!/usr/bin/env python3
"""
🚀 APLICACIÓN: PLANIFICACIÓN DE PRODUCCIÓN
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

def predecir_dificultad_produccion(n_productos, n_maquinas):
    """Predice la dificultad de planificar la producción."""
    n = n_productos + n_maquinas
    dificultad = es_fallo(n)
    
    if dificultad:
        return {
            'dificultad': 'ALTA',
            'mensaje': 'La planificación es difícil. Se recomienda usar optimización avanzada.',
            'estrategia': 'Usar programación entera mixta con restricciones',
            'tiempo_estimado': 'Alto (varias horas)',
            'recomendacion': 'Implementar sistema de planificación avanzado (APS)'
        }
    else:
        return {
            'dificultad': 'BAJA',
            'mensaje': 'La planificación es fácil.',
            'estrategia': 'Usar reglas heurísticas simples',
            'tiempo_estimado': 'Bajo (minutos)',
            'recomendacion': 'Usar planificación manual con Excel'
        }

def recomendar_personal(n_productos, n_maquinas):
    """Recomienda el personal necesario para la producción."""
    if es_fallo(n_productos + n_maquinas):
        return {
            'ingenieros': n_productos // 5 + 2,
            'operarios': n_maquinas // 3 + 2,
            'supervisores': max(1, (n_productos + n_maquinas) // 20)
        }
    else:
        return {
            'ingenieros': n_productos // 10 + 1,
            'operarios': n_maquinas // 5 + 1,
            'supervisores': 1
        }

print("=" * 70)
print("  🚀 APLICACIÓN: PLANIFICACIÓN DE PRODUCCIÓN")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA PLANIFICACIÓN DE PRODUCCIÓN:")
print(f"  {'Productos':>10} {'Máquinas':>10} {'Dificultad':>15} {'Estrategia':>30}")
print("-" * 75)

for productos in [10, 20, 50]:
    for maquinas in [5, 10, 20]:
        dificultad = predecir_dificultad_produccion(productos, maquinas)
        print(f"  {productos:>10} {maquinas:>10} {dificultad['dificultad']:>15} {dificultad['estrategia'][:30]:>30}")

print("\n  📌 EJEMPLO DE USO:")
print("  Para 50 productos y 20 máquinas:")
produccion = predecir_dificultad_produccion(50, 20)
print(f"    - Dificultad: {produccion['dificultad']}")
print(f"    - Estrategia: {produccion['estrategia']}")
print(f"    - Recomendación: {produccion['recomendacion']}")

print("\n" + "=" * 70)
