#!/usr/bin/env python3
"""
labs.py — EL EXAMEN SAGRADO del problema LABS (Low-Autocorrelation Binary Sequences).

Una secuencia es una lista de +1 y -1. Sus "autocorrelaciones laterales" miden
cuánto se parece la secuencia a copias desplazadas de sí misma:

    C_k = sum_i  s[i] * s[i+k]      (k = 1 .. N-1)

Energía:        E = sum_k  C_k^2          (queremos que sea PEQUEÑA)
Factor de mérito: F = N^2 / (2*E)         (queremos que sea GRANDE)

El verificador es EXACTO (aritmética entera, cero ruido). Es un problema ABIERTO
de verdad (física de spin glasses + radar/telecom), donde los récords se baten
incrementalmente — terreno con hueco real, a diferencia de lo ya mapeado.

Antes de buscar nada, VALIDAMOS el examen contra una verdad conocida: la secuencia
de Barker de longitud 13, cuyo factor de mérito documentado es ~14.08.
"""

# Barker-13: la secuencia clásica de mínima autocorrelación (verdad conocida).
BARKER13 = [1, 1, 1, 1, 1, -1, -1, 1, 1, -1, 1, -1, 1]


def energia(s):
    """E = sum_{k=1}^{N-1} C_k^2, con C_k = sum_i s[i]*s[i+k]. Entero exacto."""
    n = len(s)
    E = 0
    for k in range(1, n):
        c = 0
        for i in range(n - k):
            c += s[i] * s[i + k]
        E += c * c
    return E


def factor_merito(s):
    n = len(s)
    E = energia(s)
    return float("inf") if E == 0 else (n * n) / (2.0 * E)


if __name__ == "__main__":
    print("=== VALIDACIÓN DEL EXAMEN (verdad conocida: Barker-13) ===")
    E = energia(BARKER13)
    F = factor_merito(BARKER13)
    print(f"  Barker-13: energía E = {E}")
    print(f"  Barker-13: factor de mérito F = {F:.4f}")
    print(f"  Documentado: F ≈ 14.08")
    ok = 13.9 < F < 14.2
    print(f"  {'PASA: el verificador reproduce la verdad conocida' if ok else 'FALLA'}")

    # Una secuencia mala (todos +1) para contraste: autocorrelación máxima.
    mala = [1] * 13
    print(f"\n  Contraste — todos +1: F = {factor_merito(mala):.4f} (pésimo, como debe ser)")
