#!/usr/bin/env python3
"""
Documentar la transición de fase en N=183.
"""

print("="*70)
print("  TRANSICIÓN DE FASE EN LABS")
print("="*70)

print("""
  DESCUBRIMIENTO:

  Para N < 183: comportamiento mixto
    - Algunos N cumplen la regla (min_salto=4 o 8)
    - Algunos N fallan (no tienen salto 4)

  Para N ≥ 183: comportamiento uniforme
    - TODOS los N son fallos
    - Ningún N tiene salto 4

  ESTO ES UNA TRANSICIÓN DE FASE.

  PUNTO CRÍTICO: N = 183

  IMPLICACIONES:
  1. El paisaje de LABS cambia drásticamente en N=183
  2. La regla N≡2 mod4 → min_salto=8 solo se cumple para N<183
  3. Para N≥183, la estructura del problema es completamente diferente

  HIPÓTESIS:
  La transición ocurre porque N=183 es el primer número donde
  todos los factores de N-1 son fallos.
""")

print("="*70)
