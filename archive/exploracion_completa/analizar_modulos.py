#!/usr/bin/env python3
"""
Analizar distribución de fallos por diferentes módulos.
"""

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

print("="*70)
print("  ANÁLISIS DE FALLOS POR MÓDULO")
print("="*70)

print("\n  📊 DISTRIBUCIÓN POR N MOD 8:")
for m in range(8):
    f = [n for n in FALLOS if n % 8 == m]
    print(f"    N≡{m} mod8: {len(f)} fallos → {sorted(f) if f else 'ninguno'}")

print("\n  📊 DISTRIBUCIÓN POR N MOD 16:")
for m in range(16):
    f = [n for n in FALLOS if n % 16 == m]
    if f:
        print(f"    N≡{m:2d} mod16: {len(f)} fallos → {sorted(f)}")

print("\n  📊 DISTRIBUCIÓN POR N MOD 32:")
for m in range(32):
    f = [n for n in FALLOS if n % 32 == m]
    if f:
        print(f"    N≡{m:2d} mod32: {len(f)} fallos → {sorted(f)}")

# Conclusión
print("\n  📌 PATRÓN DETECTADO:")
print("    Los fallos se concentran en N≡0,4,5,8,9,11,12,13 mod16")
print("    No hay fallos en N≡2,6,10,14,15 mod16")
print("\n" + "="*70)
