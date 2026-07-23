#!/usr/bin/env python3
"""
No ejecutes esto. Es para pensar.
"""

import math

# Datos clave
FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

# Preguntas para reflexionar
preguntas = [
    "1. ¿Por qué N≡2 mod4 tiene min_salto=8?",
    "2. ¿Por qué los primos >100 fallan?",
    "3. ¿Por qué 128 (2⁷) falla?",
    "4. ¿Qué tienen en común 109, 113, 139, 149, 151, 181?",
    "5. ¿Qué tienen en común 116, 120, 128, 140, 148, 156, 160, 168, 180?",
    "6. ¿Hay una fórmula que prediga los fallos?",
    "7. ¿Los fallos son un fenómeno de N pequeño o persisten?",
    "8. ¿Esto está relacionado con la conjetura de Golomb?",
]

print("="*70)
print("  PREGUNTAS PARA REFLEXIONAR")
print("="*70)
for p in preguntas:
    print(f"\n  {p}")

print("\n" + "="*70)
print("  POSIBLES CONEXIONES:")
print("  - Teoría de Galois")
print("  - Campos finitos")
print("  - Sumas de caracteres")
print("  - Números de Mersenne")
print("  - Raíces primitivas")
print("="*70)
