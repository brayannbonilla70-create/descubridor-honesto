#!/usr/bin/env python3
"""
motor.py — Motor tabú para Reglas de Golomb Óptimas.

Misma filosofía que buscar_tabu3.py para LABS:
  · Búsqueda tabú con memoria
  · Formulación penalizada: E = longitud + λ * colisiones²
    (permite moverse por espacio inválido para escapar mínimos locales)
  · Patadas de bloque adaptadas a Golomb
  · Pool de élite
  · Verificación exacta al final

Diferencia clave vs LABS:
  · Las marcas son enteros, no bits ±1
  · El movimiento es desplazar una marca a una nueva posición
  · La restricción (todas diferencias únicas) se maneja como penalización

Uso: python motor.py <N> <longitud_optima_conocida> [tandas]
"""
import sys
import random
import time
from golomb import es_golomb, longitud as lon, colisiones, normalizar


# ── Estructura incremental ────────────────────────────────────────────────────

def construir_diff_count(marcas):
    """Dict: diferencia → cuántas veces aparece."""
    from collections import defaultdict
    dc = defaultdict(int)
    N = len(marcas)
    for i in range(N):
        for j in range(i + 1, N):
            dc[abs(marcas[j] - marcas[i])] += 1
    return dc

def penalizacion(diff_count):
    """Suma de excesos al cuadrado (0 = regla válida)."""
    return sum((c - 1) ** 2 for c in diff_count.values() if c > 1)

def delta_mover(marcas, diff_count, idx, nueva_pos):
    """
    Calcula el cambio en (longitud, penalización) al mover marcas[idx] a nueva_pos.
    No modifica nada. Devuelve (dL, dP, nuevas_diffs_a_agregar, viejas_diffs_a_quitar).
    """
    N = len(marcas)
    vieja_pos = marcas[idx]

    # Diferencias que desaparecen
    quitar = [abs(vieja_pos - marcas[j]) for j in range(N) if j != idx]
    # Diferencias que aparecen
    agregar = [abs(nueva_pos - marcas[j]) for j in range(N) if j != idx]

    # Simular cambio en diff_count para calcular dP
    dc_sim = dict(diff_count)
    for d in quitar:
        dc_sim[d] = dc_sim.get(d, 0) - 1
        if dc_sim[d] == 0:
            del dc_sim[d]
    for d in agregar:
        dc_sim[d] = dc_sim.get(d, 0) + 1

    P_nueva = sum((c - 1) ** 2 for c in dc_sim.values() if c > 1)
    P_vieja = penalizacion(diff_count)
    dP = P_nueva - P_vieja

    # Cambio de longitud (normalizamos: marca 0 siempre en 0)
    nuevas_marcas = marcas[:]
    nuevas_marcas[idx] = nueva_pos
    nuevas_marcas_norm = normalizar(nuevas_marcas)
    dL = max(nuevas_marcas_norm) - max(normalizar(marcas))

    return dL, dP, agregar, quitar

def aplicar_movimiento(marcas, diff_count, idx, nueva_pos):
    """Aplica el movimiento en el lugar."""
    vieja_pos = marcas[idx]
    quitar = [abs(vieja_pos - marcas[j]) for j in range(len(marcas)) if j != idx]
    agregar = [abs(nueva_pos - marcas[j]) for j in range(len(marcas)) if j != idx]
    for d in quitar:
        diff_count[d] -= 1
        if diff_count[d] == 0:
            del diff_count[d]
    for d in agregar:
        diff_count[d] = diff_count.get(d, 0) + 1
    marcas[idx] = nueva_pos


# ── Construcción greedy inicial ───────────────────────────────────────────────

def construir_golomb_greedy(N, rng=None, ruido=0):
    """
    Construye una regla de Golomb válida de forma greedy.
    Con ruido > 0, randomiza un poco para diversificar.
    """
    marcas = [0]
    usadas = set()
    for _ in range(N - 1):
        candidato = marcas[-1] + 1
        while True:
            nuevas = [abs(candidato - m) for m in marcas]
            if len(set(nuevas) & usadas) == 0 and len(nuevas) == len(set(nuevas)):
                # válido, pero con ruido a veces saltamos
                if ruido > 0 and rng and rng.random() < ruido:
                    candidato += rng.randint(1, max(1, len(marcas)))
                    continue
                break
            candidato += 1
        marcas.append(candidato)
        usadas.update([abs(candidato - m) for m in marcas[:-1]])
    return marcas


# ── Búsqueda tabú ─────────────────────────────────────────────────────────────

LAMBDA = 8.0   # peso de penalización vs longitud

def tabu_golomb(N, OPT, rng, max_iters, tenure, inicio=None):
    """
    Búsqueda tabú para Golomb. Minimiza L + λ·P.
    Para cuando P=0 y L <= OPT.
    """
    marcas = inicio[:] if inicio else construir_golomb_greedy(N, rng, ruido=0.2)
    marcas = sorted(marcas)
    # normalizar: primera marca = 0
    base = marcas[0]
    marcas = [m - base for m in marcas]

    dc = construir_diff_count(marcas)
    L  = max(marcas)
    P  = penalizacion(dc)
    E  = L + LAMBDA * P

    bestE_val = E
    bestL_val = L if P == 0 else float('inf')
    best_marcas = marcas[:]

    tabu_h = {}   # (idx, pos) → iteración hasta la que es tabú
    sin_mejora = 0
    umbral_kick = 3 * N

    # Rango de movimiento para cada marca
    rango_mov = max(10, L // 2)

    for it in range(max_iters):
        mejor_mov = None
        mejor_dE  = float('inf')
        respaldo  = None

        for idx in range(1, N):   # nunca mover la primera marca (siempre 0)
            pos_actual = marcas[idx]
            # Probar posiciones candidatas
            candidatos = list(range(max(1, pos_actual - rango_mov),
                                     pos_actual + rango_mov + 1))
            # Quitar la posición actual y posiciones ya ocupadas
            ocupadas = set(marcas)
            candidatos = [p for p in candidatos
                         if p != pos_actual and p > 0 and p not in ocupadas]

            for nueva_pos in candidatos:
                dL, dP, _, _ = delta_mover(marcas, dc, idx, nueva_pos)
                nuevo_E = (L + dL) + LAMBDA * (P + dP)
                dE = nuevo_E - E

                es_tabu = tabu_h.get((idx, nueva_pos), 0) > it
                # Criterio de aspiración: si mejora el mejor global, ignorar tabú
                nueva_L_real = (L + dL) if (P + dP) == 0 else float('inf')
                aspiracion = (nueva_L_real < bestL_val)

                if respaldo is None or dE < respaldo[2]:
                    respaldo = (idx, nueva_pos, dE)
                if (not es_tabu or aspiracion) and dE < mejor_dE:
                    mejor_mov = (idx, nueva_pos, dE)
                    mejor_dE  = dE

        if mejor_mov is None:
            mejor_mov = respaldo
        if mejor_mov is None:
            break

        idx, nueva_pos, dE = mejor_mov
        vieja_pos = marcas[idx]
        aplicar_movimiento(marcas, dc, idx, nueva_pos)
        L = max(marcas)
        P = penalizacion(dc)
        E = L + LAMBDA * P
        tabu_h[(idx, vieja_pos)] = it + tenure

        # ¿Mejoramos?
        if P == 0 and L < bestL_val:
            bestL_val = L
            best_marcas = marcas[:]
            sin_mejora = 0
            if bestL_val <= OPT:
                return bestL_val, best_marcas

        if E < bestE_val:
            bestE_val = E
            sin_mejora = 0
        else:
            sin_mejora += 1

        # Kick cuando atascado
        if sin_mejora >= umbral_kick:
            # Perturbar: mover 2-3 marcas a posiciones aleatorias
            for _ in range(rng.randint(2, 3)):
                i = rng.randint(1, N - 1)
                max_pos = max(marcas) + rng.randint(5, 20)
                ocupadas = set(marcas)
                candidatos = [p for p in range(1, max_pos + 1) if p not in ocupadas]
                if candidatos:
                    nueva = rng.choice(candidatos[:30])
                    aplicar_movimiento(marcas, dc, i, nueva)
            # Re-normalizar
            base = min(marcas)
            marcas = [m - base for m in marcas]
            dc = construir_diff_count(marcas)
            L  = max(marcas)
            P  = penalizacion(dc)
            E  = L + LAMBDA * P
            sin_mejora = 0
            rango_mov = max(10, L // 2)

    return bestL_val, best_marcas


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    N    = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    OPT  = int(sys.argv[2]) if len(sys.argv) > 2 else None
    tandas = int(sys.argv[3]) if len(sys.argv) > 3 else 200

    rng = random.Random(42)
    mejorL, mejor_marcas = None, None
    pool = []
    MAX_POOL = 8

    tenures = [max(2, N//4), max(2, N//3), max(2, N//2), N]

    for t in range(1, tandas + 1):
        tenure = tenures[t % len(tenures)]

        # Inicio: del pool o greedy fresco
        if pool and t % 3 != 0:
            _, base_m = pool[rng.randrange(min(3, len(pool)))]
            inicio = base_m[:]
            # Perturbar levemente
            for _ in range(rng.randint(1, 3)):
                i = rng.randint(1, N - 1)
                delta = rng.randint(-max(5, N), max(5, N))
                inicio[i] = max(inicio[i-1] + 1, inicio[i] + delta)
            inicio = sorted(set(inicio))
            while len(inicio) < N:
                inicio.append(max(inicio) + rng.randint(1, 5))
            inicio = sorted(inicio[:N])
        else:
            inicio = construir_golomb_greedy(N, rng, ruido=0.3)

        L, marcas = tabu_golomb(N, OPT or 10**9, rng,
                                 max_iters=50000, tenure=tenure,
                                 inicio=inicio)

        # Actualizar pool
        if marcas and es_golomb(marcas):
            entry = (L, marcas[:])
            if len(pool) < MAX_POOL:
                pool.append(entry)
                pool.sort()
            elif L < pool[-1][0]:
                pool[-1] = entry
                pool.sort()

            if mejorL is None or L < mejorL:
                mejorL, mejor_marcas = L, marcas[:]
                print(f"  tanda {t}: NUEVO mejor longitud={mejorL}  "
                      f"marcas={mejor_marcas}", flush=True)

        if t % 10 == 0:
            print(f"  ...tanda {t}, mejor={mejorL}  (objetivo {OPT})", flush=True)

        if OPT and mejorL is not None and mejorL <= OPT:
            break

    # Verificación final
    if mejor_marcas and es_golomb(mejor_marcas):
        assert lon(mejor_marcas) == mejorL, "longitud inconsistente"
        print(f"\nFIN N={N}: longitud={mejorL}  objetivo={OPT}")
        if OPT and mejorL <= OPT:
            print("¡ÓPTIMO ALCANZADO ✓!")
        else:
            diff = mejorL - OPT if OPT else '?'
            print(f"quedó a {diff} del objetivo")
        print(f"marcas: {mejor_marcas}")
    else:
        print(f"\nNo se encontró regla válida en {tandas} tandas.")


if __name__ == "__main__":
    main()
