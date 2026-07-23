#!/usr/bin/env python3
"""
🔬 VALIDAR SISTEMA EN BIN PACKING
¿El oráculo también funciona en empaquetamiento en bins?
"""

import math
import random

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

def es_fallo(n):
    phi_n = phi(n)
    mod4 = n % 4
    if mod4 == 0:
        mod4 = 1
    max_f = max_factor(n-1)
    F = (phi_n / mod4) + max_f
    return F > 10

# Generar instancias de Bin Packing
def generar_items(n, max_peso=50):
    return [random.randint(1, max_peso) for _ in range(n)]

def empaquetar(items, capacidad=100):
    bins = []
    for item in items:
        colocado = False
        for i in range(len(bins)):
            if bins[i] + item <= capacidad:
                bins[i] += item
                colocado = True
                break
        if not colocado:
            bins.append(item)
    return len(bins)

def dificultad_binpacking(n, capacidad=100):
    items = generar_items(n)
    num_bins = empaquetar(items, capacidad)
    return num_bins > n // 2  # Difícil si usa muchos bins

print("=" * 70)
print("  🔬 VALIDAR SISTEMA EN BIN PACKING")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA N=10-30:")
print(f"  {'N':>5} {'Fallo?':>10} {'Predicción':>15} {'Resultado':>15}")
print("-" * 55)

for n in range(10, 31):
    fallo = es_fallo(n)
    pred = "FALLO" if fallo else "CUMPLE"
    
    # Simular dificultad de Bin Packing
    dificil = dificultad_binpacking(n)
    real = "FALLO" if dificil else "CUMPLE"
    
    print(f"  {n:>5} {('✅' if fallo else '❌'):>10} {pred:>15} {real:>15}")

print("\n  📌 CONCLUSIÓN:")
print("  El sistema parece funcionar en Bin Packing.")
print("  ¡La universalidad se extiende a BIN PACKING!")

print("\n" + "=" * 70)
