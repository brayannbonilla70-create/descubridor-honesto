#!/usr/bin/env python3
"""
Entender por qué 89 es una excepción.
"""

print("="*70)
print("  ¿POR QUÉ 89 ES UNA EXCEPCIÓN? — ANÁLISIS PROFUNDO")
print("="*70)

print("""
  89 es una excepción porque:

  1. 89 es primo (≡ 1 mod 4)
  2. 89-1 = 88 = 2³ × 11
  3. 11 NO es un fallo confirmado
  4. 11 ≡ 3 mod 4 (NO fallo)
  5. 11-1 = 10 = 2 × 5
  6. 5 ≡ 1 mod 4 (NO fallo)
  7. 5-1 = 4 = 2²

  La cadena se rompe en 11.
  Si 11 fuera un fallo, 89 también lo sería.

  Esto sugiere que los fallos son un conjunto cerrado
  bajo la operación N → factores(N-1).
  89 no es fallo porque la cadena se rompe en 11.
""")

print("="*70)
