#!/usr/bin/env python3
"""
Extender la regla de fallos a N=500-1000.
"""

import math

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

def es_fallo(n):
    """Aplicar la regla definitiva."""
    fs = factores(n)
    n_factores = len(fs)
    
    # Condición 1: N ≡ 0 mod 4
    if n % 4 == 0:
        return True
    
    # Condición 2: 3 o más factores
    if n_factores >= 3:
        return True
    
    # Condición 3: primo ≡ 1 mod 4
    if es_primo(n) and n % 4 == 1:
        return True
    
    # Condición 4: primo ≡ 3 mod 4 con N-1 que tiene factores de fallos
    if es_primo(n) and n % 4 == 3:
        nm1 = n - 1
        fs_nm1 = factores(nm1)
        # Si algún factor de N-1 está en FALLOS (lista conocida)
        FALLOS_CONOCIDOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]
        if any(f in FALLOS_CONOCIDOS for f in fs_nm1):
            return True
    
    return False

print("="*70)
print("  EXTENSIÓN DE LA REGLA A N=500-1000")
print("="*70)

candidatos = []
for N in range(500, 1001):
    if es_fallo(N):
        candidatos.append(N)

print(f"\n  CANDIDATOS A FALLOS EN N=500-1000: {len(candidatos)} números")
print(f"  Primeros 20: {candidatos[:20]}")

print("\n  PREDICCIÓN:")
print("  Si la regla es correcta, TODOS estos números deberían ser fallos.")
print("  Para verificar, ejecuta el script de verificación en estos N.")

print("\n" + "="*70)
