#!/usr/bin/env python3
"""
Buscar la ley de generación de fallos.
¿Qué propiedad comparten TODOS los fallos?
"""

import math

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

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

def phi(n):
    result = n
    for p in set(factores(n)):
        result *= (1 - 1/p)
    return int(result)

print("="*70)
print("  BUSCANDO LA LEY DE GENERACIÓN DE FALLOS")
print("="*70)

# 1. ¿Todos los fallos tienen φ(N) divisible por 4?
print("\n  1. φ(N) divisible por 4:")
for n in FALLOS[:10]:
    phi_n = phi(n)
    print(f"    N={n:3d}: φ(N)={phi_n:3d} {'✅' if phi_n % 4 == 0 else '❌'}")

# 2. ¿Todos los fallos tienen N-1 con factores especiales?
print("\n  2. N-1 y sus factores:")
for n in FALLOS[:10]:
    nm1 = n - 1
    fs = factores(nm1)
    print(f"    {n:3d}: {nm1:3d} = {' × '.join(map(str, fs))}")

# 3. ¿Todos los fallos son números donde N-1 tiene un factor que es fallo?
print("\n  3. N-1 tiene factor que es fallo:")
for n in FALLOS[:10]:
    nm1 = n - 1
    fs = factores(nm1)
    tiene_fallo = any(f in FALLOS for f in fs)
    print(f"    {n:3d}: {nm1:3d} → {'✅' if tiene_fallo else '❌'}")

print("\n" + "="*70)
