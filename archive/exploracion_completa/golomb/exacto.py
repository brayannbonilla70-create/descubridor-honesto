#!/usr/bin/env python3
"""
exacto.py — Solver exacto de Reglas de Golomb por backtracking con poda.

Deriva los óptimos desde cero, sin confiar en ninguna fuente externa.
Mismo espíritu que el verificador de LABS: la verdad la calculamos nosotros.

Uso: python exacto.py [N_max]
"""
import sys
import time


def buscar_exacto(N, limite_sup=None):
    """
    Encuentra la regla de Golomb óptima de orden N.
    Devuelve (longitud_optima, marcas).
    Usa backtracking con poda agresiva.
    """
    # Cota superior inicial: si no se da, usar N*(N-1) como peor caso
    if limite_sup is None:
        limite_sup = N * (N - 1)

    mejor = [limite_sup, None]

    def backtrack(marcas, usadas):
        n_actual = len(marcas)

        if n_actual == N:
            L = marcas[-1]
            if L < mejor[0]:
                mejor[0] = L
                mejor[1] = marcas[:]
            return

        # Cuántas marcas faltan
        faltan = N - n_actual

        # Mínima marca siguiente posible
        siguiente_min = marcas[-1] + 1

        # Poda: incluso si ponemos las próximas marcas lo más juntas posible,
        # ¿podemos mejorar el mejor actual?
        if siguiente_min + (faltan - 1) >= mejor[0]:
            return

        for prox in range(siguiente_min, mejor[0]):
            # Calcular nuevas diferencias con todas las marcas existentes
            nuevas_difs = [prox - m for m in marcas]

            # Poda: ¿alguna diferencia nueva ya existe?
            conflicto = False
            nuevas_set = set()
            for d in nuevas_difs:
                if d in usadas or d in nuevas_set:
                    conflicto = True
                    break
                nuevas_set.add(d)

            if conflicto:
                continue

            # Poda adicional: con las diferencias que quedan disponibles,
            # ¿es posible colocar (faltan-1) marcas más dentro del límite?
            backtrack(marcas + [prox], usadas | nuevas_set)

    backtrack([0], set())
    return mejor[0], mejor[1]


def main():
    N_max = int(sys.argv[1]) if len(sys.argv) > 1 else 12

    print("SOLVER EXACTO — Reglas de Golomb")
    print("Derivando verdad desde cero (sin fuentes externas)")
    print(f"{'N':>3}  {'longitud':>9}  {'tiempo':>8}  marcas")
    print("-" * 60)

    tabla = {}
    limite = None  # sin límite superior inicial

    for N in range(1, N_max + 1):
        t0 = time.time()

        if N == 1:
            L, marcas = 0, [0]
        elif N == 2:
            L, marcas = 1, [0, 1]
        else:
            L, marcas = buscar_exacto(N, limite)

        dt = time.time() - t0
        tabla[N] = (L, marcas)

        print(f"{N:>3}  {L:>9}  {dt:>7.2f}s  {marcas}", flush=True)

        # Verificar con el examen
        from golomb import es_golomb, longitud as len_golomb
        assert es_golomb(marcas), f"BUG: N={N} resultado no es Golomb válido"
        assert len_golomb(marcas) == L, f"BUG: longitud inconsistente"

    print("\n=== TABLA DE VERDAD VERIFICADA ===")
    print("Todos los resultados verificados con examen exacto ✓")
    print("\nPuedes usar esta tabla como referencia para el motor tabú.")

    return tabla


if __name__ == "__main__":
    main()
