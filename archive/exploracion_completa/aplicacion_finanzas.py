#!/usr/bin/env python3
"""
🚀 APLICACIÓN: ANÁLISIS DE RIESGO FINANCIERO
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

def predecir_dificultad_financiera(n_activos, n_escenarios):
    """Predice la dificultad del análisis de riesgo financiero."""
    n = n_activos + n_escenarios
    dificultad = es_fallo(n)
    
    if dificultad:
        return {
            'dificultad': 'ALTA',
            'mensaje': 'El análisis es complejo. Se recomienda usar modelos avanzados.',
            'estrategia': 'Usar simulación de Monte Carlo con optimización',
            'tiempo_estimado': 'Alto (varias horas)',
            'recomendacion': 'Implementar sistema de gestión de riesgos (VaR)'
        }
    else:
        return {
            'dificultad': 'BAJA',
            'mensaje': 'El análisis es simple.',
            'estrategia': 'Usar análisis de sensibilidad básico',
            'tiempo_estimado': 'Bajo (minutos)',
            'recomendacion': 'Usar Excel para análisis de riesgos'
        }

def recomendar_metricas(n_activos, n_escenarios):
    """Recomienda métricas de riesgo según la dificultad."""
    if es_fallo(n_activos + n_escenarios):
        return {
            'metricas': ['VaR', 'CVaR', 'Sharpe', 'Sortino'],
            'frecuencia': 'Diaria',
            'complejidad': 'Alta'
        }
    else:
        return {
            'metricas': ['Volatilidad', 'Beta'],
            'frecuencia': 'Mensual',
            'complejidad': 'Baja'
        }

print("=" * 70)
print("  🚀 APLICACIÓN: ANÁLISIS DE RIESGO FINANCIERO")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA RIESGO FINANCIERO:")
print(f"  {'Activos':>10} {'Escenarios':>12} {'Dificultad':>15} {'Estrategia':>30}")
print("-" * 75)

for activos in [10, 20, 50]:
    for escenarios in [100, 500, 1000]:
        dificultad = predecir_dificultad_financiera(activos, escenarios)
        print(f"  {activos:>10} {escenarios:>12} {dificultad['dificultad']:>15} {dificultad['estrategia'][:30]:>30}")

print("\n  📌 EJEMPLO DE USO:")
print("  Para 50 activos y 1000 escenarios:")
finanzas = predecir_dificultad_financiera(50, 1000)
print(f"    - Dificultad: {finanzas['dificultad']}")
print(f"    - Estrategia: {finanzas['estrategia']}")
print(f"    - Recomendación: {finanzas['recomendacion']}")

print("\n" + "=" * 70)
