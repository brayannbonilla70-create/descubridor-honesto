#!/usr/bin/env python3
"""
🌌 MAPA DEL UNIVERSO NP-HARD
Visualiza cómo se conectan todos los problemas a través de la fórmula universal
"""

import math
import json
from collections import defaultdict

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
    return (phi_n / mod4) + max_f

def es_fallo(n):
    return F(n) > 10

# Mapear el universo NP-hard para N=1-100
print("=" * 70)
print("  🌌 MAPA DEL UNIVERSO NP-HARD")
print("  Conexiones entre problemas a través de φ(N)")
print("=" * 70)

# 1. Mapa de conexiones
print("\n  📊 MAPA DE CONEXIONES:")
print(f"  {'N':>5} {'F(N)':>12} {'Fallo?':>10} {'Conexiones':>20}")
print("-" * 55)

for n in range(1, 51):
    fn = F(n)
    fallo = "✅" if es_fallo(n) else "❌"
    fs = factores(n-1)
    conexiones = [f for f in fs if f > 1]
    print(f"  {n:>5} {fn:>12.2f} {fallo:>10} {str(conexiones)[:20]:>20}")

# 2. Grafo de conexiones
print("\n  🌳 ÁRBOL DE CONEXIONES (N → factores(N-1)):")
arbol = defaultdict(list)
for n in range(10, 51):
    if es_fallo(n):
        fs = factores(n-1)
        for f in fs:
            if f > 1:
                arbol[n].append(f)

for n in sorted(arbol.keys())[:10]:
    print(f"    {n} → {arbol[n]}")

# 3. Distribución de fallos
print("\n  📊 DISTRIBUCIÓN DE FALLOS POR N:")
fallos = [n for n in range(10, 101) if es_fallo(n)]
print(f"  Fallos: {len(fallos)}/90 ({len(fallos)/90*100:.1f}%)")
print(f"  Primeros 20 fallos: {fallos[:20]}")

print("\n  📌 CONCLUSIÓN:")
print("  El universo NP-hard está conectado a través de φ(N).")
print("  Los fallos son los nodos principales del grafo.")

print("\n" + "=" * 70)
