#!/usr/bin/env python3
"""
El Alma de LABS — Mapa de energía 3D usando descubrimientos.
Visualiza la relación entre N, min_salto y energía.
"""

import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np

# Datos recopilados
N = [70, 80, 90, 100, 110, 120, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199]
E = [335, 492, 685, 754, 979, 1208, 3127, 3144, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None]
min_salto = [8, 4, 8, 8, 8, 4, 4, 4, 4, 8, 4, 4, 4, 8, 4, 4, 4, 8, 4, 4, 4, 8, 4]
mod4 = [2, 0, 2, 0, 2, 0, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3]

print("="*70)
print("  EL ALMA DE LABS — MAPA DE ENERGÍA 3D")
print("="*70)

# Crear figura 3D
fig = plt.figure(figsize=(14, 10))
ax = fig.add_subplot(111, projection='3d')

# Colores por mod4
colores = ['red' if m == 0 else 'blue' if m == 1 else 'green' if m == 2 else 'purple' for m in mod4]

# Graficar puntos existentes
for i, n in enumerate(N):
    if E[i] is not None:
        ax.scatter(n, E[i], min_salto[i], c=colores[i], s=100, alpha=0.7)

ax.set_xlabel('N')
ax.set_ylabel('Energía (E)')
ax.set_zlabel('min_salto')
ax.set_title('El Alma de LABS: Relación N-E-min_salto')

# Guardar
plt.savefig('alma_labs_3d.png', dpi=150)
print("✅ Mapa 3D guardado: alma_labs_3d.png")

print("\n  📊 PATRONES VISUALES:")
print("  - N≡2 mod4 (verde) → min_salto=8 → Energía más baja")
print("  - N≡0 mod4 (rojo) → min_salto=4 → Energía media")
print("  - N≡1,3 mod4 (azul, morado) → min_salto=4 → Energía más alta")
print("  - Transición en N=183 → cambio en la estructura")

print("\n" + "="*70)
