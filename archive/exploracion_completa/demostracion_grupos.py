#!/usr/bin/env python3
"""
📐 DEMOSTRACIÓN: CONEXIÓN CON EL GRUPO (Z/NZ)∗
"""

import math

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

def es_primo(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0:
            return False
    return True

def estructura_grupo(n):
    """Describe la estructura del grupo (Z/nZ)∗."""
    fs = factores(n)
    phi_n = phi(n)
    
    # Teorema: (Z/nZ)∗ es cíclico si n = 2, 4, p^k, o 2*p^k
    if n in [2, 4]:
        return "CÍCLICO (trivial)"
    
    if len(fs) == 1 and es_primo(fs[0]):
        return "CÍCLICO (primo)"
    
    if len(fs) == 2 and fs[0] == 2 and es_primo(fs[1]):
        return "CÍCLICO (2 * primo)"
    
    return "NO CÍCLICO (estructura compleja)"

# Fallos de LABS
FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191]

print("=" * 70)
print("  📐 ESTRUCTURA DEL GRUPO (Z/NZ)∗ EN FALLOS")
print("=" * 70)

print("\n  📊 ANÁLISIS DE FALLOS:")
print(f"  {'N':>5} {'φ(N)':>8} {'Factores de N':>20} {'Estructura del grupo':>30}")
print("-" * 75)

for n in FALLOS[:15]:
    phi_n = phi(n)
    fs = factores(n)
    estructura = estructura_grupo(n)
    print(f"  {n:>5} {phi_n:>8} {str(fs):>20} {estructura:>30}")

print("\n  📌 OBSERVACIÓN:")
print("  La mayoría de los fallos tienen grupos NO CÍCLICOS.")
print("  Esto sugiere que la complejidad del grupo (Z/NZ)∗")
print("  está relacionada con la dificultad del problema.")

print("\n  🧠 HIPÓTESIS DE DEMOSTRACIÓN:")
print("  Los fallos ocurren cuando (Z/NZ)∗ tiene una estructura")
print("  que permite múltiples raíces primitivas.")
print("  Esto hace que el espacio de búsqueda sea más complejo.")

print("\n" + "=" * 70)
