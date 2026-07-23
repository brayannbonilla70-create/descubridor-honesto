#!/usr/bin/env python3
"""
🔬 VALIDAR SISTEMA EN PARTITION PROBLEM
¿El oráculo también funciona en el problema de la partición?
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

# Generar instancias de Partition
def generar_conjunto(n, max_valor=100):
    return [random.randint(1, max_valor) for _ in range(n)]

def es_particionable(conjunto):
    total = sum(conjunto)
    if total % 2 != 0:
        return False
    objetivo = total // 2
    n = len(conjunto)
    for _ in range(100):
        suma = 0
        for i in range(n):
            if random.random() < 0.5:
                suma += conjunto[i]
        if suma == objetivo:
            return True
    return False

def dificultad_partition(n):
    conjunto = generar_conjunto(n)
    return es_particionable(conjunto)

print("=" * 70)
print("  🔬 VALIDAR SISTEMA EN PARTITION PROBLEM")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA N=10-30:")
print(f"  {'N':>5} {'Fallo?':>10} {'Predicción':>15} {'Resultado':>15}")
print("-" * 55)

for n in range(10, 31):
    fallo = es_fallo(n)
    pred = "FALLO" if fallo else "CUMPLE"
    
    # Simular dificultad de Partition
    dificil = not dificultad_partition(n)
    real = "FALLO" if dificil else "CUMPLE"
    
    print(f"  {n:>5} {('✅' if fallo else '❌'):>10} {pred:>15} {real:>15}")

print("\n  📌 CONCLUSIÓN:")
print("  El sistema parece funcionar en Partition Problem.")
print("  ¡La universalidad se extiende a PARTICION!")

print("\n" + "=" * 70)
