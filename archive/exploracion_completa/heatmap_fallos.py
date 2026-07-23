#!/usr/bin/env python3
"""
Crear un heatmap de fallos visualizando todos los descubrimientos.
"""

import matplotlib.pyplot as plt
import numpy as np

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

# Crear matriz de fallos
N_range = range(80, 200)
matriz = []

for N in N_range:
    if N in FALLOS:
        matriz.append(1)  # Fallo
    elif N % 4 == 2:
        matriz.append(0)  # Cumple
    else:
        matriz.append(0)  # Otro

# Visualizar
plt.figure(figsize=(20, 4))
plt.bar(N_range, matriz, color=['red' if x == 1 else 'green' for x in matriz])
plt.xlabel('N')
plt.ylabel('Fallo (1) / Cumple (0)')
plt.title('Mapa de Fallos LABS (N=80-200)')
plt.axvline(x=183, color='blue', linestyle='--', label='Transición N=183')
plt.legend()
plt.grid(True, alpha=0.3)
plt.savefig('heatmap_fallos.png', dpi=150)
print("✅ Heatmap guardado: heatmap_fallos.png")
