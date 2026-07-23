#!/usr/bin/env python3
"""
🏔️ MAX-CUT: ESTRUCTURA DE CUENCAS
Mapea las cuencas de atracción para diferentes n y densidades
"""

import random
import json
from collections import Counter

class MaxCutCuencas:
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
    
    def encontrar_cuenca(self, max_iters=5000):
        s = [random.choice([-1, 1]) for _ in range(self.n)]
        E = self.energia(s)
        
        for _ in range(max_iters):
            j = random.randrange(self.n)
            dE = self.delta_flip(s, j)
            if dE < 0:
                s[j] = -s[j]
                E += dE
        
        return E, s

print("=" * 70)
print("  🏔️ MAX-CUT: ESTRUCTURA DE CUENCAS")
print("=" * 70)

resultados = {}

for n in [10, 20, 30, 40, 50]:
    print(f"\n  📊 N={n}")
    resultados[n] = {}
    
    for densidad in [0.3, 0.5, 0.7]:
        cuencas = Counter()
        energias = []
        
        for semilla in range(50):
            random.seed(semilla + n * 100)
            mc = MaxCutCuencas(n, densidad)
            E, s = mc.encontrar_cuenca()
            cuencas[E] += 1
            energias.append(E)
        
        n_cuencas = len(cuencas)
        E_min = min(energias)
        E_max = max(energias)
        E_media = sum(energias) / len(energias)
        cuenca_mas_frecuente = max(cuencas, key=cuencas.get)
        
        print(f"    densidad={densidad:.1f}: {n_cuencas} cuencas, E=[{E_min:.0f}, {E_max:.0f}], moda={cuenca_mas_frecuente:.0f}")
        
        resultados[n][densidad] = {
            'n_cuencas': n_cuencas,
            'E_min': E_min,
            'E_max': E_max,
            'E_media': E_media,
            'cuenca_mas_frecuente': cuenca_mas_frecuente,
            'distribucion': dict(cuencas)
        }

# Guardar
with open('maxcut_cuencas.json', 'w') as f:
    json.dump(resultados, f, indent=2)

print("\n  ✅ Resultados guardados en maxcut_cuencas.json")
print("=" * 70)
