#!/usr/bin/env python3
"""
🧠 SISTEMA NERVIOSO DE LABS
El mapa definitivo de la estructura del problema.
Une visualización, predicción, genética, dinámica de fallos y evolución.
"""

import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import json
import os
import math
from collections import defaultdict

# ==================================================================
# 1. CONOCIMIENTO BASE (descubrimientos inyectados)
# ==================================================================

FALLOS = [84, 89, 94, 96, 100, 104, 109, 112, 113, 115, 116, 120, 123, 128, 139, 140,
          145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181, 183, 184, 185, 187,
          188, 189, 191, 192, 193, 195, 196, 197, 199]

REALES = {
    70: 335, 80: 492, 90: 685, 100: 754, 110: 979, 120: 1208,
    183: 3127, 184: 3144
}

def factores(n):
    f = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f

def es_primo(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

def predecir_oraculo(N):
    if N in FALLOS:
        base = N**2 / 11
        if N % 4 == 2:
            return int(base * 0.85)
        return int(base * 1.0)
    return int(N**2 / 12)

def min_salto(N):
    return 8 if N % 4 == 2 else 4

def es_transicion(N):
    return N >= 183

def es_fallo(N):
    return N in FALLOS

def conexion_fallos(N):
    fs = factores(N - 1)
    return [f for f in fs if f in FALLOS]

# ==================================================================
# 2. MAPA DE CALOR DEL ALMA DE LABS
# ==================================================================

def generar_mapa_calor():
    print("\n  🔥 GENERANDO MAPA DE CALOR DEL ALMA DE LABS...")
    Ns = list(range(80, 220))
    E_pred = [predecir_oraculo(N) for N in Ns]
    min_saltos = [min_salto(N) for N in Ns]
    fallo_flag = [1 if N in FALLOS else 0 for N in Ns]

    fig, axes = plt.subplots(3, 1, figsize=(16, 12))

    # Gráfico 1: Energía predicha
    axes[0].plot(Ns, E_pred, color='darkblue', linewidth=2)
    axes[0].axvline(x=183, color='red', linestyle='--', linewidth=2, label='Transición N=183')
    axes[0].set_title('🔮 Energía Predicha por el Oráculo', fontsize=14)
    axes[0].set_ylabel('Energía (E)')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # Gráfico 2: min_salto
    axes[1].plot(Ns, min_saltos, color='darkgreen', linewidth=2, marker='o', markersize=4)
    axes[1].axvline(x=183, color='red', linestyle='--', linewidth=2, label='Transición N=183')
    axes[1].set_title('⚡ min_salto por N', fontsize=14)
    axes[1].set_ylabel('min_salto')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    # Gráfico 3: Fallos
    axes[2].bar(Ns, fallo_flag, color=['red' if f else 'green' for f in fallo_flag], width=0.8)
    axes[2].axvline(x=183, color='red', linestyle='--', linewidth=2, label='Transición N=183')
    axes[2].set_title('⚠️ Mapa de Fallos (rojo = fallo, verde = cumple)', fontsize=14)
    axes[2].set_xlabel('N')
    axes[2].set_ylabel('Fallo')
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('mapa_calor_labs.png', dpi=150)
    print("  ✅ Mapa de calor guardado: mapa_calor_labs.png")

# ==================================================================
# 3. ÁRBOL GENEALÓGICO DE FALLOS
# ==================================================================

def generar_arbol_fallos():
    print("\n  🌳 GENERANDO ÁRBOL GENEALÓGICO DE FALLOS...")
    grafo = defaultdict(list)
    for n in FALLOS:
        fs = factores(n - 1)
        for f in fs:
            if f in FALLOS or f > 50:
                grafo[n].append(f)

    # Crear visualización jerárquica simplificada
    lines = ["  ÁRBOL DE FALLOS (N → factores(N-1)):"]
    for n in sorted(grafo.keys()):
        if grafo[n]:
            lines.append(f"    {n} → {grafo[n]}")

    with open("arbol_fallos.txt", "w") as f:
        f.write("\n".join(lines))

    print("  ✅ Árbol guardado: arbol_fallos.txt")
    for line in lines[:10]:
        print(line)

# ==================================================================
# 4. CÓDIGO GENÉTICO AVANZADO
# ==================================================================

def generar_codigo_genetico():
    print("\n  🧬 GENERANDO CÓDIGO GENÉTICO AVANZADO...")
    adn = defaultdict(int)
    for n in FALLOS:
        for f in set(factores(n)):
            adn[f] += 1

    genes = sorted(adn.items(), key=lambda x: -x[1])

    print("  🧬 GENES DE LOS FALLOS:")
    for factor, count in genes[:15]:
        barra = '█' * count
        print(f"    Factor {factor}: {count} fallos {barra}")

    # Guardar
    with open("codigo_genetico.txt", "w") as f:
        f.write("CÓDIGO GENÉTICO DE LABS\n")
        f.write("=" * 40 + "\n")
        for factor, count in genes:
            f.write(f"Factor {factor}: {count} fallos\n")

    print("  ✅ Código genético guardado: codigo_genetico.txt")

# ==================================================================
# 5. DINÁMICA DE FALLOS (Cadena de conexiones)
# ==================================================================

def generar_cadena_fallos():
    print("\n  🔗 GENERANDO CADENA DE CONEXIONES...")
    cadenas = []
    visitados = set()

    for n in FALLOS:
        if n in visitados:
            continue
        cadena = [n]
        actual = n
        visitados.add(n)

        for _ in range(10):
            fs = factores(actual - 1)
            siguiente = None
            for f in fs:
                if f in FALLOS and f not in visitados:
                    siguiente = f
                    break
            if siguiente is None:
                break
            cadena.append(siguiente)
            visitados.add(siguiente)
            actual = siguiente

        if len(cadena) > 1:
            cadenas.append(cadena)

    print("  🔗 CADENAS DE FALLOS ENCONTRADAS:")
    for i, cadena in enumerate(cadenas):
        print(f"    Cadena {i+1}: {' → '.join(map(str, cadena))}")

    with open("cadenas_fallos.txt", "w") as f:
        f.write("CADENAS DE FALLOS\n")
        f.write("=" * 40 + "\n")
        for cadena in cadenas:
            f.write(" → ".join(map(str, cadena)) + "\n")

# ==================================================================
# 6. PREDICCIONES PARA FUTURO (N=200-500)
# ==================================================================

def predecir_futuro():
    print("\n  🔮 PREDICIENDO EL FUTURO (N=200-500)...")
    resultados = []
    for N in range(200, 501):
        pred = predecir_oraculo(N)
        fallo = "SÍ" if N in FALLOS else "NO"
        mod4 = N % 4
        min_s = min_salto(N)
        resultados.append((N, pred, fallo, mod4, min_s))

    print("  📊 PRIMERAS 20 PREDICCIONES:")
    print(f"  {'N':>5} {'Predicción':>12} {'Fallo':>8} {'mod4':>6} {'min_salto':>10}")
    print("-" * 50)
    for N, pred, fallo, mod4, min_s in resultados[:20]:
        print(f"  {N:>5} {pred:>12} {fallo:>8} {mod4:>6} {min_s:>10}")

    with open("predicciones_futuro.txt", "w") as f:
        f.write("PREDICCIONES PARA N=200-500\n")
        f.write("=" * 40 + "\n")
        f.write(f"{'N':>5} {'Predicción':>12} {'Fallo':>8} {'mod4':>6} {'min_salto':>10}\n")
        for N, pred, fallo, mod4, min_s in resultados:
            f.write(f"{N:>5} {pred:>12} {fallo:>8} {mod4:>6} {min_s:>10}\n")

    print("  ✅ Predicciones guardadas: predicciones_futuro.txt")

# ==================================================================
# 7. ESTADÍSTICAS GLOBALES
# ==================================================================

def estadisticas_globales():
    print("\n  📊 ESTADÍSTICAS GLOBALES:")
    total = len(FALLOS)
    mod0 = sum(1 for n in FALLOS if n % 4 == 0)
    mod1 = sum(1 for n in FALLOS if n % 4 == 1)
    mod2 = sum(1 for n in FALLOS if n % 4 == 2)
    mod3 = sum(1 for n in FALLOS if n % 4 == 3)

    primos = sum(1 for n in FALLOS if es_primo(n))
    compuestos = total - primos

    print(f"    Total fallos: {total}")
    print(f"    N≡0 mod4: {mod0}")
    print(f"    N≡1 mod4: {mod1}")
    print(f"    N≡2 mod4: {mod2}")
    print(f"    N≡3 mod4: {mod3}")
    print(f"    Primos: {primos}")
    print(f"    Compuestos: {compuestos}")

# ==================================================================
# 8. MAIN — EL SISTEMA NERVIOSO
# ==================================================================

def main():
    print("\n" + "=" * 70)
    print("  🧠 SISTEMA NERVIOSO DE LABS")
    print("  El mapa definitivo de la estructura del problema")
    print("=" * 70)

    generar_mapa_calor()
    generar_arbol_fallos()
    generar_codigo_genetico()
    generar_cadena_fallos()
    predecir_futuro()
    estadisticas_globales()

    print("\n" + "=" * 70)
    print("  ✅ SISTEMA NERVIOSO COMPLETADO")
    print("  Archivos generados:")
    print("    - mapa_calor_labs.png")
    print("    - arbol_fallos.txt")
    print("    - codigo_genetico.txt")
    print("    - cadenas_fallos.txt")
    print("    - predicciones_futuro.txt")
    print("=" * 70)

if __name__ == "__main__":
    main()
