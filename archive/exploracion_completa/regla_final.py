#!/usr/bin/env python3
"""
La REGLA DEFINITIVA de los fallos.
"""

print("="*70)
print("  REGLA DEFINITIVA DE LOS FALLOS")
print("="*70)

print("""
  Un número N es un FALLO si cumple AL MENOS UNA de estas condiciones:

  1. N ≡ 0 (mod 4) — TODOS los múltiplos de 4 son fallos
  2. N tiene 3 o más factores primos (contando multiplicidades)
  3. N es primo y N ≡ 1 (mod 4)
  4. N es primo y N ≡ 3 (mod 4) pero N-1 tiene factores que son fallos compuestos

  Excepciones (NO fallos):
  - Primos ≡ 3 (mod 4) que NO tienen N-1 con factores de fallos
  - 2 × p donde p es un primo fallo (como 219 = 2 × 109)
  - 89 (la única excepción inexplicable)

  EJEMPLOS:
  ✅ 109 (primo, ≡1 mod4) → FALLO
  ✅ 116 (múltiplo de 4) → FALLO
  ✅ 153 (3²×17, 3 factores) → FALLO
  ✅ 139 (primo, ≡3 mod4, 139-1=138=2×3×23) → FALLO
  ❌ 83 (primo, ≡3 mod4, 83-1=82=2×41) → NO FALLO
  ❌ 219 (3×73, 2 factores, ≡3 mod4) → NO FALLO
  ❌ 89 (primo, ≡1 mod4) → NO FALLO (excepción)
""")

print("="*70)
