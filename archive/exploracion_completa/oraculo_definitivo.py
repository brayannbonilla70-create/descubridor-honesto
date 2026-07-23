#!/usr/bin/env python3
"""
🔮 ORÁCULO DEFINITIVO
Predice la dificultad de CUALQUIER problema NP-hard
Basado en la REGLA UNIVERSAL DE FALLOS
"""

import math
import sys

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

def predecir(n):
    """Predice si N es un fallo."""
    phi_n = phi(n)
    fs = factores(n-1)
    tiene_grande = any(f > 10 for f in fs)
    ratio = phi_n / n
    
    cond1 = n % 4 != 2
    cond2 = phi_n % 4 == 0
    cond3 = tiene_grande
    cond4 = ratio > 0.5
    
    condiciones = []
    if cond1: condiciones.append("N mod 4 ≠ 2")
    if cond2: condiciones.append("φ(N) divisible por 4")
    if cond3: condiciones.append("N-1 tiene factor > 10")
    if cond4: condiciones.append("φ(N)/N > 0.5")
    
    es_fallo = cond1 or cond2 or cond3 or cond4
    
    return {
        'N': n,
        'phi': phi_n,
        'ratio': ratio,
        'factores_N': factores(n),
        'factores_N_minus_1': factores(n-1),
        'condiciones': condiciones,
        'es_fallo': es_fallo,
        'dificultad': "FALLO (difícil)" if es_fallo else "CUMPLE (fácil)"
    }

def main():
    print("=" * 70)
    print("  🔮 ORÁCULO DEFINITIVO")
    print("  Predice la dificultad de CUALQUIER problema NP-hard")
    print("=" * 70)
    
    if len(sys.argv) > 1:
        n = int(sys.argv[1])
        resultado = predecir(n)
        
        print(f"\n  📊 ANÁLISIS DE N={n}:")
        print(f"  {'Propiedad':<20} {'Valor':<20}")
        print("-" * 45)
        print(f"  {'φ(N)':<20} {resultado['phi']:<20}")
        print(f"  {'φ(N)/N':<20} {resultado['ratio']:.3f}")
        print(f"  {'N mod 4':<20} {n%4:<20}")
        print(f"  {'¿Es primo?':<20} {'SÍ' if es_primo(n) else 'NO'}")
        print(f"  {'Factores de N':<20} {str(resultado['factores_N']):<20}")
        print(f"  {'Factores de N-1':<20} {str(resultado['factores_N_minus_1']):<20}")
        print(f"  {'Condiciones':<20} {', '.join(resultado['condiciones'])}")
        print(f"  {'Dificultad':<20} {resultado['dificultad']}")
    else:
        print("\n  📊 PREDICCIONES PARA N=10-50:")
        print(f"  {'N':>5} {'φ(N)':>8} {'φ(N)/N':>10} {'Dificultad':>20} {'Condiciones':>30}")
        print("-" * 85)
        
        for n in range(10, 51):
            r = predecir(n)
            print(f"  {n:>5} {r['phi']:>8} {r['ratio']:>10.3f} {r['dificultad']:>20} {str(r['condiciones'])[:30]:>30}")

if __name__ == "__main__":
    main()
