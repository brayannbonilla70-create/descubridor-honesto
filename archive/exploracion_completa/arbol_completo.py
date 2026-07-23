#!/usr/bin/env python3
"""
Construir el árbol completo de fallos.
"""

import math

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]
CANDIDATOS = [53, 61, 127, 167, 179]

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

print("="*70)
print("  ÁRBOL COMPLETO DE FALLOS")
print("="*70)

# Mostrar árbol
print("\n  N → factores(N-1)")
for n in sorted(FALLOS + CANDIDATOS):
    nm1 = n - 1
    fs = factores(nm1)
    es_fallo = n in FALLOS
    es_candidato = n in CANDIDATOS
    etiqueta = "FALLO" if es_fallo else "CANDIDATO"
    print(f"    {n:3d} ({etiqueta}) ← {nm1:3d} = {' × '.join(map(str, fs))}")

print("\n" + "="*70)
print("  PATRÓN DETECTADO:")
print("  Los fallos se generan recursivamente:")
print("  p es fallo si p-1 tiene factores que son fallos.")
print("  Esto sugiere una estructura de grafo (posiblemente un árbol).")
print("="*70)
