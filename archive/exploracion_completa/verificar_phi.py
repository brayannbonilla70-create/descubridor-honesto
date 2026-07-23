#!/usr/bin/env python3
"""
🔬 VERIFICAR: ¿φ(N) divisible por 4 predice fallos?
"""

import math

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

# Ns que sabemos que son fallos
FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191]

# Ns que sabemos que NO son fallos (cumplen la regla)
CUMPLEN = [70, 80, 82, 86, 90, 98, 102, 106, 110, 114, 118, 122, 124, 126, 186, 190]

print("=" * 70)
print("  🔬 VERIFICANDO: ¿φ(N) divisible por 4 → FALLO?")
print("=" * 70)

print("\n  📊 FALLOS CONFIRMADOS:")
fallos_phi = 0
for n in FALLOS:
    phi_n = phi(n)
    if phi_n % 4 == 0:
        fallos_phi += 1
        print(f"    N={n}: φ(N)={phi_n} ✅")
    else:
        print(f"    N={n}: φ(N)={phi_n} ❌ (excepción)")

print(f"\n  {fallos_phi}/{len(FALLOS)} fallos tienen φ(N) divisible por 4 ({fallos_phi/len(FALLOS)*100:.1f}%)")

print("\n  📊 Ns que CUMPLEN (NO son fallos):")
cumplen_phi = 0
for n in CUMPLEN:
    phi_n = phi(n)
    if phi_n % 4 == 0:
        cumplen_phi += 1
        print(f"    N={n}: φ(N)={phi_n} ✅ (¡tiene φ divisible por 4 pero NO es fallo!)")
    else:
        print(f"    N={n}: φ(N)={phi_n} ❌")

print(f"\n  {cumplen_phi}/{len(CUMPLEN)} Ns que cumplen tienen φ(N) divisible por 4 ({cumplen_phi/len(CUMPLEN)*100:.1f}%)")

print("\n  📌 CONCLUSIÓN:")
if fallos_phi == len(FALLOS) and cumplen_phi == 0:
    print("  ✅ φ(N) divisible por 4 ES SUFICIENTE para predecir fallos.")
    print("  ¡Hemos encontrado la ley universal de fallos!")
elif fallos_phi > cumplen_phi:
    print("  ⚠️ φ(N) divisible por 4 es un predictor FUERTE pero no perfecto.")
    print("  Hay Ns que cumplen la regla pero también tienen φ(N) divisible por 4.")
else:
    print("  ❌ φ(N) divisible por 4 NO es un predictor confiable.")

print("\n" + "=" * 70)
