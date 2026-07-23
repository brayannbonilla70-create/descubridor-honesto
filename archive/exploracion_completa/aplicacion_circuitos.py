#!/usr/bin/env python3
"""
🚀 APLICACIÓN: DISEÑO DE CIRCUITOS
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

def predecir_dificultad_circuito(n_componentes):
    """Predice la dificultad de diseñar un circuito."""
    n = n_componentes
    dificultad = es_fallo(n)
    
    if dificultad:
        return {
            'dificultad': 'ALTA',
            'mensaje': 'El circuito es difícil de diseñar. Se recomienda usar optimización avanzada.',
            'estrategia': 'Usar algoritmos genéticos con múltiples objetivos',
            'tiempo_estimado': 'Alto (varias horas)'
        }
    else:
        return {
            'dificultad': 'BAJA',
            'mensaje': 'El circuito es fácil de diseñar.',
            'estrategia': 'Usar algoritmos básicos de optimización',
            'tiempo_estimado': 'Bajo (minutos)'
        }

def recomendar_herramienta(n_componentes):
    """Recomienda la herramienta para el diseño del circuito."""
    if es_fallo(n_componentes):
        return {
            'herramienta': 'Cadence Virtuoso',
            'nivel': 'Avanzado',
            'costo': 'Alto (licencia profesional)'
        }
    else:
        return {
            'herramienta': 'KiCad',
            'nivel': 'Básico',
            'costo': 'Gratuito (open source)'
        }

print("=" * 70)
print("  🚀 APLICACIÓN: DISEÑO DE CIRCUITOS")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA DISEÑO DE CIRCUITOS:")
print(f"  {'Componentes':>12} {'Dificultad':>15} {'Herramienta':>25}")
print("-" * 60)

for n in [10, 20, 50, 100, 200]:
    dificultad = predecir_dificultad_circuito(n)
    herramienta = recomendar_herramienta(n)
    print(f"  {n:>12} {dificultad['dificultad']:>15} {herramienta['herramienta'][:25]:>25}")

print("\n  📌 EJEMPLO DE USO:")
print("  Para un circuito de 100 componentes:")
circuito = predecir_dificultad_circuito(100)
print(f"    - Dificultad: {circuito['dificultad']}")
print(f"    - Estrategia: {circuito['estrategia']}")
print(f"    - Tiempo estimado: {circuito['tiempo_estimado']}")

print("\n" + "=" * 70)
