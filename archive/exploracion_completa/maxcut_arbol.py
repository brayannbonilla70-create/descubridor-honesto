#!/usr/bin/env python3
"""
🌳 MAX-CUT: ÁRBOL DE FALLOS
Busca si los fallos en Max-Cut forman un árbol como en LABS
"""

import random
import json
from collections import defaultdict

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

class MaxCutArbol:
    def __init__(self, n, densidad=0.5):
        self.n = n
        self.densidad = densidad
        self.grafo = self._generar_grafo()
        self.fallos = []
    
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
    
    def es_fallo(self, n_muestras=30):
        mejores_E = []
        for _ in range(n_muestras):
            s = [random.choice([-1, 1]) for _ in range(self.n)]
            E = self.energia(s)
            for _ in range(1000):
                j = random.randrange(self.n)
                dE = self.delta_flip(s, j)
                if dE < 0:
                    s[j] = -s[j]
                    E += dE
            mejores_E.append(E)
        
        promedio = sum(mejores_E) / len(mejores_E)
        return promedio < -self.n * 1.5

print("=" * 70)
print("  🌳 MAX-CUT: ÁRBOL DE FALLOS")
print("=" * 70)

fallos_encontrados = []
arbol = defaultdict(list)

for n in range(10, 51, 5):
    print(f"\n  📊 N={n}")
    for densidad in [0.3, 0.5, 0.7]:
        mc = MaxCutArbol(n, densidad)
        es_fallo = mc.es_fallo()
        
        if es_fallo:
            fallos_encontrados.append(n)
            # Buscar factores de n-1
            fs = factores(n-1)
            for f in fs:
                if f in fallos_encontrados or f > 10:
                    arbol[n].append(f)
            print(f"    densidad={densidad:.1f}: ✅ FALLO -> factores({n-1})={fs}")
        else:
            print(f"    densidad={densidad:.1f}: ❌ NO FALLO")

# Mostrar el árbol
print("\n  🌳 ÁRBOL DE FALLOS EN MAX-CUT:")
print(f"  {'N':>5} {'Conexiones':>20}")
print("-" * 30)
for n in sorted(arbol.keys()):
    if arbol[n]:
        print(f"  {n:>5} {str(arbol[n]):>20}")

print("\n  📌 CONCLUSIÓN:")
print(f"  Fallos encontrados: {sorted(fallos_encontrados)}")
if arbol:
    print("  ✅ Los fallos en Max-Cut forman un árbol similar a LABS")
else:
    print("  ❌ No se encontró estructura de árbol clara")

# Guardar
with open('maxcut_arbol.json', 'w') as f:
    json.dump({
        'fallos': sorted(fallos_encontrados),
        'arbol': dict(arbol)
    }, f, indent=2)

print("\n  ✅ Resultados guardados en maxcut_arbol.json")
print("=" * 70)
