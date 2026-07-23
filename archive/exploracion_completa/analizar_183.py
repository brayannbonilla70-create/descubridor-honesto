#!/usr/bin/env python3
"""
Analizar por qué N=183 es el punto de transición.
"""

import math

print("="*70)
print("  ¿POR QUÉ N=183?")
print("="*70)

# N=183
print("\n  N=183:")
print("    - 183 = 3 × 61")
print("    - 183 ≡ 3 mod 4")
print("    - 183-1 = 182 = 2 × 7 × 13")
print("    - Factores de 182: 2, 7, 13")
print("    - 7 es fallo (140, 168)")
print("    - 13 es fallo (156)")

# N=182
print("\n  N=182:")
print("    - 182 = 2 × 7 × 13")
print("    - 182 ≡ 2 mod 4")
print("    - 182-1 = 181")
print("    - 181 es fallo (primo ≡ 1 mod 4)")

print("\n  HIPÓTESIS:")
print("    N=183 es el punto de transición porque")
print("    N-1 = 182 = 2 × 7 × 13")
print("    Y 7 y 13 son fallos.")

print("\n" + "="*70)
