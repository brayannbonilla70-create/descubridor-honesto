#!/usr/bin/env python3
"""
🚀 APLICACIÓN: RECOMENDACIÓN DE CONTENIDO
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

def predecir_dificultad_recomendacion(n_usuarios, n_items):
    """Predice la dificultad del sistema de recomendación."""
    n = n_usuarios + n_items
    dificultad = es_fallo(n)
    
    if dificultad:
        return {
            'dificultad': 'ALTA',
            'mensaje': 'El sistema es complejo. Se recomienda usar técnicas avanzadas.',
            'estrategia': 'Usar filtrado colaborativo con deep learning',
            'tiempo_estimado': 'Alto (varias horas)',
            'recomendacion': 'Implementar sistema de recomendación híbrido'
        }
    else:
        return {
            'dificultad': 'BAJA',
            'mensaje': 'El sistema es simple.',
            'estrategia': 'Usar filtrado colaborativo básico',
            'tiempo_estimado': 'Bajo (minutos)',
            'recomendacion': 'Usar recomendación basada en popularidad'
        }

def recomendar_metodo(n_usuarios, n_items):
    """Recomienda el método según la dificultad."""
    if es_fallo(n_usuarios + n_items):
        return {
            'metodo': 'Deep Learning + Collaborative Filtering',
            'precision_esperada': '>90%',
            'complejidad': 'Alta'
        }
    else:
        return {
            'metodo': 'Collaborative Filtering básico',
            'precision_esperada': '~70-80%',
            'complejidad': 'Baja'
        }

print("=" * 70)
print("  🚀 APLICACIÓN: RECOMENDACIÓN DE CONTENIDO")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA SISTEMAS DE RECOMENDACIÓN:")
print(f"  {'Usuarios':>10} {'Items':>10} {'Dificultad':>15} {'Método':>35}")
print("-" * 75)

for usuarios in [100, 1000, 10000]:
    for items in [100, 1000, 10000]:
        dificultad = predecir_dificultad_recomendacion(usuarios, items)
        metodo = recomendar_metodo(usuarios, items)
        print(f"  {usuarios:>10} {items:>10} {dificultad['dificultad']:>15} {metodo['metodo'][:35]:>35}")

print("\n  📌 EJEMPLO DE USO:")
print("  Para 10,000 usuarios y 10,000 ítems:")
recomendacion = predecir_dificultad_recomendacion(10000, 10000)
print(f"    - Dificultad: {recomendacion['dificultad']}")
print(f"    - Estrategia: {recomendacion['estrategia']}")
print(f"    - Recomendación: {recomendacion['recomendacion']}")

print("\n" + "=" * 70)
