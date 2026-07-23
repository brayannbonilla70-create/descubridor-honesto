#!/usr/bin/env python3
"""
recolector.py — Fase 2: recolector de conocimiento estructural.

Corre en paralelo al motor sin tocarlo. Lee mejor_N70.json cada 30 segundos.
Cuando detecta un récord nuevo, analiza la secuencia y guarda su huella en
huellas_N70.jsonl (una línea JSON por récord).

Cada huella contiene:
  - La secuencia completa
  - Energía y factor de mérito
  - Distribución de autocorrelaciones C_k (las primeras 10 y las 10 peores)
  - Densidad de +1 y -1 por cuartos de la secuencia
  - Longitud de las rachas (runs) de bits iguales
  - Qué bits cambiaron respecto al récord anterior (si existe)
  - Simetría: ¿cuánto se parece la secuencia a su reversa / complemento?

Esto es el combustible de la Fase 3.

Uso:
  python3 recolector.py              # busca mejor_N70.json en el dir actual
  python3 recolector.py 80           # para N=80
  python3 recolector.py 70 /ruta/    # N y directorio explícitos
"""

import sys
import os
import json
import time
import math
from datetime import datetime


# ─── parámetros ───────────────────────────────────────────────────────────────

N       = int(sys.argv[1]) if len(sys.argv) > 1 else 70
DIR     = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
FUENTE  = os.path.join(DIR, f"mejor_N{N}.json")
SALIDA  = os.path.join(DIR, f"huellas_N{N}.jsonl")
INTERVALO = 30   # segundos entre lecturas


# ─── análisis estructural ─────────────────────────────────────────────────────

def calcular_C(s):
    n = len(s)
    C = []
    for k in range(1, n):
        c = sum(s[i] * s[i+k] for i in range(n-k))
        C.append(c)
    return C   # C[0] = C_1, C[k-1] = C_k


def energia_exacta(s):
    return sum(c*c for c in calcular_C(s))


def huella(s, E_prev=None, s_prev=None):
    n   = len(s)
    C   = calcular_C(s)
    E   = sum(c*c for c in C)
    F   = round(n*n / (2.0*E), 6)

    # ── autocorrelaciones ─────────────────────────────────────────────────────
    C_abs      = [abs(c) for c in C]
    idx_peores = sorted(range(len(C)), key=lambda i: -C_abs[i])[:10]
    C_top10    = {f"C_{i+1}": C[i] for i in idx_peores}
    C_primeras = {f"C_{i+1}": C[i] for i in range(min(10, len(C)))}
    energia_por_k = [c*c for c in C]

    # ── densidad por cuartos ──────────────────────────────────────────────────
    q = n // 4
    cuartos = []
    for i in range(4):
        bloque = s[i*q:(i+1)*q] if i < 3 else s[i*q:]
        pos = sum(1 for x in bloque if x > 0)
        cuartos.append(round(pos / len(bloque), 4))

    # ── rachas (runs) ─────────────────────────────────────────────────────────
    rachas = []
    actual = s[0]; largo = 1
    for x in s[1:]:
        if x == actual:
            largo += 1
        else:
            rachas.append(largo)
            actual = x; largo = 1
    rachas.append(largo)
    racha_max  = max(rachas)
    racha_mean = round(sum(rachas) / len(rachas), 3)
    racha_dist = {}
    for r in rachas:
        racha_dist[r] = racha_dist.get(r, 0) + 1

    # ── simetría ──────────────────────────────────────────────────────────────
    reversa     = s[::-1]
    complemento = [-x for x in s]
    sim_reversa     = sum(1 for a,b in zip(s, reversa)     if a == b) / n
    sim_complemento = sum(1 for a,b in zip(s, complemento) if a == b) / n
    # simetría de media vuelta: s[i] vs s[n-1-i]
    sim_media = sum(1 for i in range(n//2) if s[i] == s[n-1-i]) / (n//2)

    # ── diferencia con récord anterior ───────────────────────────────────────
    bits_cambiados = None
    posiciones_cambio = None
    if s_prev is not None and len(s_prev) == n:
        cambios = [i for i in range(n) if s[i] != s_prev[i]]
        bits_cambiados    = len(cambios)
        posiciones_cambio = cambios

    # ── perfil de energía por zona de k ──────────────────────────────────────
    # Divide las k en 4 zonas: corta, media-corta, media-larga, larga
    zona = n // 4
    energia_zonas = {
        "k_corta":       sum(energia_por_k[:zona]),
        "k_media_corta": sum(energia_por_k[zona:2*zona]),
        "k_media_larga": sum(energia_por_k[2*zona:3*zona]),
        "k_larga":       sum(energia_por_k[3*zona:]),
    }

    return {
        "ts":               datetime.now().isoformat(timespec="seconds"),
        "N":                n,
        "E":                E,
        "F":                F,
        "seq":              "".join("+" if x > 0 else "-" for x in s),
        "densidad_global":  round(sum(1 for x in s if x > 0) / n, 4),
        "densidad_cuartos": cuartos,
        "racha_max":        racha_max,
        "racha_mean":       racha_mean,
        "racha_distribucion": racha_dist,
        "sim_reversa":      round(sim_reversa, 4),
        "sim_complemento":  round(sim_complemento, 4),
        "sim_media_vuelta": round(sim_media, 4),
        "C_primeras_10":    C_primeras,
        "C_10_peores":      C_top10,
        "energia_zonas":    energia_zonas,
        "bits_cambiados_vs_anterior":    bits_cambiados,
        "posiciones_cambio_vs_anterior": posiciones_cambio,
    }


# ─── loop principal ───────────────────────────────────────────────────────────

def main():
    print(f"[recolector] N={N}  leyendo {FUENTE}")
    print(f"[recolector] guardando huellas en {SALIDA}")
    print(f"[recolector] intervalo={INTERVALO}s  (Ctrl+C para detener)\n")

    E_ultimo   = None
    s_ultimo   = None
    n_huellas  = 0

    # contar huellas ya existentes
    if os.path.exists(SALIDA):
        with open(SALIDA) as f:
            n_huellas = sum(1 for _ in f)
        print(f"[recolector] {n_huellas} huellas previas encontradas en {SALIDA}")

    while True:
        try:
            if not os.path.exists(FUENTE):
                print(f"[recolector] esperando {FUENTE}...", flush=True)
                time.sleep(INTERVALO)
                continue

            with open(FUENTE) as f:
                data = json.load(f)

            E_actual = data["E"]
            s_actual = [1 if c == "+" else -1 for c in data["seq"]]

            if E_ultimo is None or E_actual < E_ultimo:
                # nuevo récord detectado
                h = huella(s_actual, E_prev=E_ultimo, s_prev=s_ultimo)

                # verificar consistencia
                E_calc = energia_exacta(s_actual)
                h["energia_verificada"] = (E_calc == E_actual)
                if not h["energia_verificada"]:
                    print(f"[recolector] AVISO: energía del archivo ({E_actual}) "
                          f"!= calculada ({E_calc})")

                # guardar en jsonl
                with open(SALIDA, "a") as f:
                    f.write(json.dumps(h) + "\n")

                n_huellas += 1
                delta = f"  Δbits={h['bits_cambiados_vs_anterior']}" if h['bits_cambiados_vs_anterior'] else ""
                print(f"[recolector] récord #{n_huellas}  E={E_actual}  "
                      f"F={h['F']:.4f}{delta}  "
                      f"sim_rev={h['sim_reversa']:.3f}  "
                      f"racha_max={h['racha_max']}",
                      flush=True)

                E_ultimo = E_actual
                s_ultimo = s_actual[:]

        except KeyboardInterrupt:
            print(f"\n[recolector] detenido. {n_huellas} huellas guardadas en {SALIDA}")
            break
        except Exception as e:
            print(f"[recolector] error: {e}", flush=True)

        time.sleep(INTERVALO)


if __name__ == "__main__":
    main()
