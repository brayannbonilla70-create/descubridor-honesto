#!/usr/bin/env python3
"""
📊 MAX-CUT: MAPA DE SALTOS
Mide la distribución de saltos para diferentes n y densidades
"""

import random
import json
from collections import Counter

class MaxCutSaltos:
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
    
    def buscar(self, max_iters=5000):
        s = [random.choice([-1, 1]) for _ in range(self.n)]
        E = self.energia(s)
        saltos = []
        mejor_E = E
        
        for _ in range(max_iters):
            j = random.randrange(self.n)
            dE = self.delta_flip(s, j)
            if dE < 0:
                s[j] = -s[j]
                E += dE
                saltos.append(-dE)
                if E < mejor_E:
                    mejor_E = E
        
        return mejor_E, saltos

print("=" * 70)
print("  📊 MAX-CUT: MAPA DE SALTOS")
print("=" * 70)

resultados = {}

for n in [10, 20, 30, 40, 50]:
    print(f"\n  📊 N={n}")
    resultados[n] = {}
    
    for densidad in [0.2, 0.4, 0.6, 0.8]:
        todos_saltos = []
        mejores_E = []
        
        for semilla in range(10):
            random.seed(semilla + n * 100)
            mc = MaxCutSaltos(n, densidad)
            E, saltos = mc.buscar()
            mejores_E.append(E)
            todos_saltos.extend(saltos)
        
        min_salto = min(todos_saltos) if todos_saltos else 0
        max_salto = max(todos_saltos) if todos_saltos else 0
        promedio_salto = sum(todos_saltos) / len(todos_saltos) if todos_saltos else 0
        saltos_unicos = sorted(set(todos_saltos))
        
        print(f"    densidad={densidad:.1f}: saltos={saltos_unicos[:10]}, min={min_salto}, max={max_salto}")
        
        resultados[n][densidad] = {
            'saltos_unicos': saltos_unicos,
            'min_salto': min_salto,
            'max_salto': max_salto,
            'promedio_salto': promedio_salto,
            'mejor_E': min(mejores_E)
        }

# Guardar resultados
with open('maxcut_saltos.json', 'w') as f:
    json.dump(resultados, f, indent=2)

print("\n  ✅ Resultados guardados en maxcut_saltos.json")
print("=" * 70)
