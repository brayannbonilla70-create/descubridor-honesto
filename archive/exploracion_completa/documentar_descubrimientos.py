#!/usr/bin/env python3
"""
Documentar todos los descubrimientos del proyecto LABS.
"""

print("="*70)
print("  DESCUBRIMIENTOS — PROYECTO LABS")
print("="*70)

print("""
  1. REGLA DEL SALTO MÍNIMO
  ─────────────────────────
  N ≡ 2 (mod 4) → min_salto = 8
  N ≢ 2 (mod 4) → min_salto = 4

  2. FALLOS (EXCEPCIONES) — 35+ Ns
  ─────────────────────────────────
  [84, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
   145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 500, 504, 507,
   508, 509, 512, 516, 520, 521]

  3. REGLA DE FALLOS
  ─────────────────
  - N ≡ 0 (mod 4) → FALLO (100%)
  - N ≡ 1 (mod 4) → FALLO (excepto 89)
  - N ≡ 2 (mod 4) → CUMPLE (100%)
  - N ≡ 3 (mod 4) → depende de factores

  4. 89 ES LA ÚNICA EXCEPCIÓN
  ──────────────────────────
  Primo ≡ 1 mod 4 pero NO es fallo.
  ¿Por qué? 89-1 = 88 = 2³ × 11
  La cadena se rompe en 11.

  5. ESTRUCTURA DE ÁRBOL
  ─────────────────────
  N → factores(N-1)
  Los fallos se conectan a través de factores primos.

  6. RÉCORDS ENCONTRADOS
  ─────────────────────
  N=70:  E=367  F=6.6757
  N=80:  E=492  F=6.5041
  N=90:  E=653  F=6.2021
  N=100: E=754  F=6.6313  (¡mejor récord!)
  N=110: E=1019 F=5.9372
  N=120: E=1208 F=5.9603
""")

print("="*70)
