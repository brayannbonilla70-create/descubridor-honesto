#!/usr/bin/env python3
"""
Generar gráfico de la regla N≡2 mod4 → sin salto 4
"""

import json
import matplotlib.pyplot as plt
import numpy as np

with open('regla_verificada_hasta_200.json') as f:
    data = json.load(f)

# Extraer datos
Ns = []
frecuencias = []
colores = []
for n_str, r in data.items():
    if not isinstance(n_str, int):
        continue
    n = n_str
    Ns.append(n)
    frec = r.get('frecuencia_pct', 0)
    frecuencias.append(frec)
    # Color según mod4
    if n % 4 == 0:
        colores.append('blue')   # N≡0 mod4 → espera salto 4
    elif n % 4 == 1:
        colores.append('green')  # N≡1 mod4 → espera salto 4
    elif n % 4 == 2:
        colores.append('red')    # N≡2 mod4 → espera NO salto 4
    else:
        colores.append('orange') # N≡3 mod4 → espera salto 4

plt.figure(figsize=(14, 6))
plt.scatter(Ns, frecuencias, c=colores, s=30, alpha=0.7)

# Línea horizontal en 0%
plt.axhline(y=0, color='black', linestyle='-', linewidth=0.5)

# Destacar fallos (N con frecuencia 0 pero esperaban salto 4)
fallos = [n for n, f in zip(Ns, frecuencias) if f == 0 and n % 4 != 2]
if fallos:
    plt.scatter(fallos, [0]*len(fallos), c='red', s=100, marker='x', label='Fallos')

plt.xlabel('N')
plt.ylabel('Frecuencia de salto 4 (%)')
plt.title('Regla del Salto Mínimo en LABS: N≡2 mod4 → sin salto 4')
plt.legend(['Espera NO salto 4 (N≡2)', 'Espera SÍ salto 4 (N≡0,1,3)'])
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('regla_salto_minimo.png', dpi=150)
print("✅ Gráfico guardado: regla_salto_minimo.png")
