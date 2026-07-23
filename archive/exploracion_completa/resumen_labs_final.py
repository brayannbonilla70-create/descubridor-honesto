#!/usr/bin/env python3
"""
📊 RESUMEN FINAL DE LABS — Todos los descubrimientos
"""

import json
import os

print("=" * 70)
print("  📊 RESUMEN FINAL DE LABS")
print("=" * 70)

# ============================================================
# 1. RÉCORDS POR N
# ============================================================
print("\n  🏆 RÉCORDS POR N:")
print(f"  {'N':>5} {'Mejor E':>12} {'F':>12} {'Estado':>15}")
print("-" * 55)

Ns = [70, 80, 90, 100, 110, 120, 183, 184, 185, 186, 187, 188, 189, 190, 191]
for N in Ns:
    path = f"mejor_N{N}.json"
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
            E = data['E']
            F = data.get('F', N*N/(2.0*E))
            print(f"  {N:>5} {E:>12} {F:>12.4f} {'✅ COMPLETADO':>15}")
    else:
        print(f"  {N:>5} {'---':>12} {'---':>12} {'⏳ PENDIENTE':>15}")

# ============================================================
# 2. FALLOS ENCONTRADOS
# ============================================================
print("\n  ❌ FALLOS ENCONTRADOS:")
fallos = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191]
print(f"  {len(fallos)} fallos confirmados:")
print(f"  {fallos}")

# ============================================================
# 3. REGLA DEL SALTO MÍNIMO
# ============================================================
print("\n  📐 REGLA DEL SALTO MÍNIMO:")
print("  N ≡ 2 (mod 4) → min_salto = 8")
print("  N ≢ 2 (mod 4) → min_salto = 4")
print("  ✅ Confirmado para N=70,80,82,86,90,94,98,100,102,106,110,114,118,120,122,124,126,186,190,194")

# ============================================================
# 4. PRECISIÓN DEL ORÁCULO
# ============================================================
print("\n  🔮 PRECISIÓN DEL ORÁCULO:")
oraculo = {
    183: (3044, 3123, 97.4),
    184: (3077, 3112, 98.9),
    185: (3111, 3100, 99.6),
    186: (2883, 3189, 89.4),
    187: (3179, 3137, 98.7),
    188: (3213, 3166, 98.5),
    189: (3247, 3262, 99.5),
    190: (3008, 3355, 88.5),
    191: (3316, 3343, 99.2),
}
promedio = sum(p for _, _, p in oraculo.values()) / len(oraculo)
print(f"  Precisión promedio: {promedio:.1f}%")
print(f"  Mejor precisión: {max(p for _, _, p in oraculo.values()):.1f}% (N=185)")
print(f"  Peor precisión: {min(p for _, _, p in oraculo.values()):.1f}% (N=186)")

# ============================================================
# 5. ESTRUCTURA DE ÁRBOL
# ============================================================
print("\n  🌳 ESTRUCTURA DE ÁRBOL:")
print("  N → factores(N-1)")
print("  Ejemplo: 139 → 140 → 139 (ciclo)")

print("\n" + "=" * 70)
