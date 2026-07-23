#!/usr/bin/env python3
"""
buscar.py — el motor de búsqueda LABS (Día 1: descenso local + reinicios).

Así se persiguen los récords de LABS en la práctica: búsqueda local que voltea
bits para bajar la energía, con muchos reinicios aleatorios para escapar de
óptimos locales. Es el esqueleto honesto; luego (sesiones futuras) le sumamos
actualización incremental, recocido/tabú, meta-estrategias propuestas por la IA,
y lo dejamos correr días en segundo plano. Paciencia de capitán.

Validación: para N=13 DEBE encontrar el óptimo conocido (energía E=6, F~14.08).
Si lo halla solo, el buscador es confiable.
"""
import random
import labs

# Óptimos conocidos de energía mínima (de la literatura LABS) para validar.
OPTIMO_CONOCIDO = {13: 6, 20: 26}


def descenso(s):
    """Descenso más pronunciado: voltea repetidamente el bit que MÁS baja la
    energía, hasta llegar a un óptimo local. Devuelve la energía final."""
    n = len(s)
    E = labs.energia(s)
    mejorando = True
    while mejorando:
        mejorando = False
        mejor_j, mejor_E = -1, E
        for j in range(n):
            s[j] = -s[j]
            Ej = labs.energia(s)
            s[j] = -s[j]
            if Ej < mejor_E:
                mejor_E, mejor_j = Ej, j
        if mejor_j >= 0:
            s[mejor_j] = -s[mejor_j]
            E, mejorando = mejor_E, True
    return E


def buscar(N, reinicios=150, semilla=0):
    rng = random.Random(semilla)
    mejor_E, mejor_s = None, None
    for _ in range(reinicios):
        s = [rng.choice([-1, 1]) for _ in range(N)]
        E = descenso(s)
        if mejor_E is None or E < mejor_E:
            mejor_E, mejor_s = E, s[:]
    F = float("inf") if mejor_E == 0 else (N * N) / (2.0 * mejor_E)
    return mejor_E, F, mejor_s


if __name__ == "__main__":
    print("=== VALIDACIÓN DEL BUSCADOR (debe hallar el óptimo de N=13) ===")
    E13, F13, s13 = buscar(13, reinicios=150)
    print(f"  N=13: encontró E={E13}, F={F13:.4f}  (óptimo conocido E=6)")
    print(f"  {'PASA: el buscador halla el óptimo conocido' if E13 == 6 else 'revisar'}\n")

    print("=== BÚSQUEDA en varios tamaños (mejor factor de mérito hallado) ===")
    print(f"{'N':>4s} {'E hallada':>10s} {'F hallado':>11s} {'óptimo conocido':>16s}")
    for N in (13, 20, 30, 40):
        E, F, _ = buscar(N, reinicios=120)
        ref = OPTIMO_CONOCIDO.get(N, "—")
        print(f"{N:>4d} {E:>10d} {F:>11.4f} {str(ref):>16s}")
    print("\nDía 1 listo: verificador exacto + buscador que halla óptimos conocidos.")
    print("Siguiente: escalar (incremental + recocido + IA) y correr con paciencia.")
