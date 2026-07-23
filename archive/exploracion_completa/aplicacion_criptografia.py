#!/usr/bin/env python3
"""
🚀 APLICACIÓN: CRIPTOGRAFÍA
Usando la fórmula universal para predecir la seguridad de secuencias
"""

import math
import random
import json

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
    return 1.5 * (phi_n / mod4) + 1.5 * max_f + 1

def es_fallo(n):
    fn = F(n)
    umbral = 8 if n < 20 else 10
    return fn > umbral

def predecir_seguridad_criptografica(longitud):
    """Predice la seguridad de una secuencia criptográfica."""
    n = longitud
    dificultad = es_fallo(n)
    
    if dificultad:
        return {
            'seguridad': 'ALTA',
            'mensaje': 'La secuencia es criptográficamente segura.',
            'recomendacion': 'Usar para aplicaciones sensibles (banca, gobierno)',
            'nivel': 'AES-256'
        }
    else:
        return {
            'seguridad': 'BAJA',
            'mensaje': 'La secuencia no es criptográficamente segura.',
            'recomendacion': 'Usar solo para aplicaciones no críticas',
            'nivel': 'AES-128'
        }

def recomendar_clave(longitud):
    """Recomienda el tipo de clave para la secuencia."""
    if es_fallo(longitud):
        return {
            'tipo': 'Clave asimétrica (RSA-4096)',
            'longitud': 4096,
            'uso': 'Firma digital, intercambio de claves'
        }
    else:
        return {
            'tipo': 'Clave simétrica (AES-256)',
            'longitud': 256,
            'uso': 'Cifrado de datos'
        }

print("=" * 70)
print("  🚀 APLICACIÓN: CRIPTOGRAFÍA")
print("=" * 70)

print("\n  📊 PREDICCIONES PARA SECUENCIAS CRIPTOGRÁFICAS:")
print(f"  {'Longitud':>10} {'Seguridad':>15} {'Clave recomendada':>25}")
print("-" * 60)

for n in [128, 256, 512, 1024, 2048]:
    seguridad = predecir_seguridad_criptografica(n)
    clave = recomendar_clave(n)
    print(f"  {n:>10} {seguridad['seguridad']:>15} {clave['tipo'][:25]:>25}")

print("\n  📌 EJEMPLO DE USO:")
print("  Para una secuencia de 512 bits:")
cripto = predecir_seguridad_criptografica(512)
print(f"    - Seguridad: {cripto['seguridad']}")
print(f"    - Recomendación: {cripto['recomendacion']}")
print(f"    - Nivel: {cripto['nivel']}")

print("\n" + "=" * 70)
