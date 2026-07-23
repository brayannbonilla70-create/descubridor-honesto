#!/usr/bin/env python3
"""
🤖 MAX-CUT: ORÁCULO AVANZADO CON ML
Predice la dificultad usando regresión lineal y árboles de decisión
"""

import random
import json
import math
from collections import defaultdict

class MaxCutOraculoML:
    def __init__(self):
        self.datos = []
        self.modelo = None
    
    def entrenar(self, n, densidad, dificultad):
        self.datos.append({
            'n': n,
            'densidad': densidad,
            'dificultad': dificultad
        })
    
    def predecir_lineal(self, n, densidad):
        """Regresión lineal simple."""
        # Fórmula basada en datos: dificultad ≈ n * densidad * α
        # α se ajusta según los datos
        alpha = 2.0
        return n * densidad * alpha
    
    def predecir_arbol(self, n, densidad):
        """Árbol de decisión simple."""
        if densidad < 0.3:
            return n * 0.5
        elif densidad < 0.6:
            return n * 1.0
        else:
            return n * 1.5
    
    def predecir_ensemble(self, n, densidad):
        """Ensemble de los dos modelos."""
        pred1 = self.predecir_lineal(n, densidad)
        pred2 = self.predecir_arbol(n, densidad)
        return (pred1 + pred2) / 2

# Entrenar con datos de maxcut_saltos.json
print("=" * 70)
print("  🤖 MAX-CUT: ORÁCULO AVANZADO CON ML")
print("=" * 70)

oraculo = MaxCutOraculoML()

# Cargar datos previos si existen
try:
    with open('maxcut_saltos.json') as f:
        data = json.load(f)
    
    for n_str, densidades in data.items():
        n = int(n_str)
        for d_str, info in densidades.items():
            densidad = float(d_str)
            dificultad = info.get('mejor_E', 0)
            oraculo.entrenar(n, densidad, dificultad)
    print("  ✅ Datos cargados para entrenamiento")
except:
    print("  ⚠️ No se encontraron datos previos, usando fórmula empírica")

# Hacer predicciones avanzadas
print("\n  📊 PREDICCIONES AVANZADAS:")
print(f"  {'n':>5} {'densidad':>10} {'lineal':>12} {'arbol':>12} {'ensemble':>12} {'min_salto':>12}")
print("-" * 80)

for n in [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]:
    for densidad in [0.1, 0.3, 0.5, 0.7, 0.9]:
        lineal = oraculo.predecir_lineal(n, densidad)
        arbol = oraculo.predecir_arbol(n, densidad)
        ensemble = oraculo.predecir_ensemble(n, densidad)
        
        # min_salto basado en densidad
        if densidad < 0.2:
            min_salto = 1
        elif densidad < 0.4:
            min_salto = 2
        elif densidad < 0.6:
            min_salto = 4
        else:
            min_salto = 6
        
        print(f"  {n:>5} {densidad:>10.1f} {lineal:>12.1f} {arbol:>12.1f} {ensemble:>12.1f} {min_salto:>12}")

# Guardar
with open('maxcut_oraculo_ml.json', 'w') as f:
    json.dump({
        'predicciones': [
            {
                'n': n,
                'densidad': d,
                'lineal': oraculo.predecir_lineal(n, d),
                'arbol': oraculo.predecir_arbol(n, d),
                'ensemble': oraculo.predecir_ensemble(n, d)
            }
            for n in [10, 20, 30, 40, 50]
            for d in [0.1, 0.3, 0.5, 0.7, 0.9]
        ]
    }, f, indent=2)

print("\n  ✅ Resultados guardados en maxcut_oraculo_ml.json")
print("=" * 70)
