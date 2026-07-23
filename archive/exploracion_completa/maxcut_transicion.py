#!/usr/bin/env python3
"""
🔬 MAX-CUT: MAPA DE TRANSICIÓN DE FASE
Busca el punto crítico donde el comportamiento cambia drásticamente
"""

import random
import json
import math
from collections import defaultdict

class MaxCutTransicion:
    def __init__(self, n, densidad=0.5):
        self.n = n
        self.densidad = densidad
        self.grafo = self._generar_grafo()
    
    def _generar_grafo(self):
        grafo = [[0]*self.n for _ in range(self.n)]
        for i in range(self.n):
            for j in range(i+1, self.n):
                if random.random() < self.densidad:
                    peso = random.randint(1, 10)
                    grafo[i][j] = peso
                    grafo[j][i] = peso
        return grafo
    
    def energia(self, s):
        E = 0
        for i in range(self.n):
            for j in range(i+1, self.n):
                if s[i] != s[j]:
                    E += self.grafo[i][j]
        return -E
    
    def delta_flip(self, s, j):
        dE = 0
        for i in range(self.n):
            if i != j and self.grafo[i][j] > 0:
                if s[i] != s[j]:
                    dE += self.grafo[i][j]
                else:
                    dE -= self.grafo[i][j]
        return dE
    
    def buscar_optimo(self, max_iters=10000):
        s = [random.choice([-1, 1]) for _ in range(self.n)]
        E = self.energia(s)
        mejor_E = E
        
        for _ in range(max_iters):
            j = random.randrange(self.n)
            dE = self.delta_flip(s, j)
            if dE < 0:
                s[j] = -s[j]
                E += dE
                if E < mejor_E:
                    mejor_E = E
        
        return mejor_E

print("=" * 70)
print("  🔬 MAX-CUT: MAPA DE TRANSICIÓN DE FASE")
print("=" * 70)

resultados = {}

for n in range(10, 101, 5):
    print(f"\n  📊 N={n}")
    resultados[n] = {}
    
    for densidad in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]:
        mejores_E = []
        for semilla in range(20):
            random.seed(semilla + n * 100)
            mc = MaxCutTransicion(n, densidad)
            E = mc.buscar_optimo()
            mejores_E.append(E)
        
        promedio = sum(mejores_E) / len(mejores_E)
        min_E = min(mejores_E)
        max_E = max(mejores_E)
        
        # Detectar transición: cuando el promedio cae bruscamente
        resultados[n][densidad] = {
            'promedio': promedio,
            'min': min_E,
            'max': max_E,
            'rango': max_E - min_E
        }
        
        print(f"    densidad={densidad:.1f}: E_prom={promedio:.1f}, rango={max_E-min_E:.1f}")

# Buscar transiciones
print("\n  📊 TRANSICIONES DETECTADAS:")
transiciones = []
for n in sorted(resultados.keys()):
    densidades = sorted(resultados[n].keys())
    for i in range(1, len(densidades)):
        d1 = densidades[i-1]
        d2 = densidades[i]
        cambio = abs(resultados[n][d2]['promedio'] - resultados[n][d1]['promedio'])
        if cambio > 50:
            transiciones.append((n, d1, d2, cambio))
            print(f"    n={n}, {d1:.1f}→{d2:.1f}: cambio={cambio:.1f}")

# Guardar
with open('maxcut_transicion.json', 'w') as f:
    json.dump({
        'resultados': resultados,
        'transiciones': transiciones
    }, f, indent=2)

print("\n  ✅ Resultados guardados en maxcut_transicion.json")
print("=" * 70)
