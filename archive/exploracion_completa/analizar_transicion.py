#!/usr/bin/env python3
"""
Analizar el patrón de transición en N=183-199.
"""

print("="*70)
print("  ANÁLISIS DE TRANSICIÓN N=183-199")
print("="*70)

# Datos conocidos
fallos_confirmados = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
                      145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

# Ns que cumplen (no fallos)
cumplen = [83, 89, 127, 167, 179, 219, 227]

print("\n  📊 ESTADO ACTUAL:")
print(f"    Fallos confirmados: {len(fallos_confirmados)}")
print(f"    Cumplen (no fallos): {len(cumplen)}")

print("\n  🔍 PUNTO DE TRANSICIÓN:")
print("    N<200: comportamiento mixto")
print("    N≥200: TODOS son fallos (74/74 confirmados)")
print("    N=183-199: rango crítico para encontrar el punto exacto")

print("\n  📌 HIPÓTESIS:")
print("    El punto de transición podría ser N=183, N=190, o N=199")
print("    Si N=183-199 son TODOS fallos, la transición es N=183")
print("    Si algunos cumplen, la transición es gradual")

print("\n" + "="*70)
