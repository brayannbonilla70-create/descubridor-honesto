#!/usr/bin/env python3
"""
🌳 ÁRBOL GENEALÓGICO DE FALLOS
Mapea cómo se conectan los fallos a través de factores.
"""

import math
from collections import defaultdict

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

def factores(n):
    f = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f

def es_primo(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

print("=" * 70)
print("  🌳 ÁRBOL GENEALÓGICO DE FALLOS")
print("=" * 70)

# Construir el árbol
arbol = defaultdict(list)
for n in FALLOS:
    fs = factores(n - 1)
    for f in fs:
        if f in FALLOS or f > 50:
            arbol[n].append(f)

# Mostrar el árbol
print("\n  CONEXIONES:")
for n in sorted(arbol.keys()):
    if arbol[n]:
        print(f"    {n} ← {arbol[n]}")

# Encontrar raíces (fallos que no tienen padres)
raices = [n for n in FALLOS if n not in [f for fs in arbol.values() for f in fs]]
print(f"\n  🌱 RAÍCES DEL ÁRBOL (fallos que no tienen padres):")
for r in sorted(raices):
    print(f"    {r}")

# Encontrar hojas (fallos que no tienen hijos)
hojas = [n for n in FALLOS if n not in arbol.keys()]
print(f"\n  🍃 HOJAS DEL ÁRBOL (fallos que no tienen hijos):")
for h in sorted(hojas):
    print(f"    {h}")

# Encontrar el camino más largo
def camino_mas_largo(grafo, inicio, visitados=None):
    if visitados is None:
        visitados = set()
    if inicio not in grafo or not grafo[inicio]:
        return [inicio]
    visitados.add(inicio)
    mejor = []
    for vecino in grafo[inicio]:
        if vecino not in visitados:
            camino = camino_mas_largo(grafo, vecino, visitados.copy())
            if len(camino) > len(mejor):
                mejor = camino
    return [inicio] + mejor

camino = []
for n in raices:
    c = camino_mas_largo(arbol, n)
    if len(c) > len(camino):
        camino = c

print(f"\n  🏔️ CAMINO MÁS LARGO:")
print(f"    {' → '.join(map(str, camino))}")

print("\n" + "=" * 70)
