#!/usr/bin/env python3
"""
recolector_v2.py — Recolector de huellas estructurales LABS.

Métricas incluidas (todas verificadas matemáticamente):
  - E, F: energía y factor de mérito
  - densidad_global, densidad_cuartos: distribución de +1 y -1
  - racha_max, racha_mean, racha_distribucion: longitud de rachas
  - sim_reversa: fracción de bits iguales a s[::-1]
  - sim_media_vuelta: fracción de bits donde s[i]==s[N-1-i]
  - antisim_exacta: bool — s[i]==-s[N-1-i] para TODO i (verificado par a par)
  - lags_dominantes: los 5 lags k con mayor C_k²
  - bits_influyentes: bits que más refuerzan esos lags
  - C_primeras_10, C_10_peores: perfil de autocorrelaciones
  - energia_zonas: energía por cuarto del espectro de lags
  - bits_cambiados_vs_anterior: distancia de Hamming al récord previo

NOTA: sim_complemento ha sido eliminado. Era siempre 0.0 para secuencias
de ±1 (ningún bit es igual a su negativo), por lo que no medía nada real.

Uso:
  python3 recolector_v2.py [N] [directorio]
"""

import sys, os, json, time
from datetime import datetime

N         = int(sys.argv[1]) if len(sys.argv) > 1 else 70
DIR       = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
FUENTE    = os.path.join(DIR, f"mejor_N{N}.json")
SALIDA    = os.path.join(DIR, f"huellas_N{N}.jsonl")
INTERVALO = 30


def calcular_C(s):
    n = len(s)
    C = []
    for k in range(1, n):
        c = sum(s[i] * s[i+k] for i in range(n-k))
        C.append(c)
    return C


def energia_exacta(s):
    return sum(c*c for c in calcular_C(s))


def antisim_exacta(s):
    """
    Verifica s[i] == -s[N-1-i] para todo i en [0, N//2).
    Esto es antisimetría real: cada bit es el negativo de su espejo.
    Para secuencias de ±1, esto es verificable y no siempre verdadero.
    """
    n = len(s)
    return all(s[i] == -s[n-1-i] for i in range(n // 2))


def bits_que_mas_contribuyen(s, C_lista, lags_dominantes, top_n=10):
    """
    Para cada lag dominante k, los bits que refuerzan C_k son aquellos
    donde s[i]*s[i+k] tiene el mismo signo que C_k.
    Devuelve los top_n bits con mayor score acumulado.
    """
    n = len(s)
    score = [0.0] * n
    for k in lags_dominantes:
        ck = C_lista[k-1]
        if ck == 0:
            continue
        for i in range(n - k):
            if s[i] * s[i+k] * ck > 0:
                score[i]   += abs(ck)
                score[i+k] += abs(ck)
    idx = sorted(range(n), key=lambda i: -score[i])[:top_n]
    return idx, [round(score[i], 1) for i in idx]


def huella(s, E_prev=None, s_prev=None):
    n  = len(s)
    C  = calcular_C(s)
    E  = sum(c*c for c in C)
    F  = round(n*n / (2.0*E), 6)

    # ── autocorrelaciones ─────────────────────────────────────────────────────
    C_abs      = [abs(c) for c in C]
    idx_peores = sorted(range(len(C)), key=lambda i: -C_abs[i])[:10]
    C_top10    = {f"C_{i+1}": C[i] for i in idx_peores}
    C_primeras = {f"C_{i+1}": C[i] for i in range(min(10, len(C)))}
    energia_por_k = [c*c for c in C]

    lags_dominantes = sorted(range(1, n), key=lambda k: -C[k-1]**2)[:5]
    bits_influyentes, scores_bits = bits_que_mas_contribuyen(
        s, C, lags_dominantes, top_n=10)

    # ── densidad por cuartos ──────────────────────────────────────────────────
    q = n // 4
    cuartos = []
    for i in range(4):
        bloque = s[i*q:(i+1)*q] if i < 3 else s[i*q:]
        pos = sum(1 for x in bloque if x > 0)
        cuartos.append(round(pos / len(bloque), 4))

    # ── rachas ────────────────────────────────────────────────────────────────
    rachas = []
    actual = s[0]; largo = 1
    for x in s[1:]:
        if x == actual:
            largo += 1
        else:
            rachas.append(largo)
            actual = x; largo = 1
    rachas.append(largo)
    racha_dist = {str(r): rachas.count(r) for r in set(rachas)}

    # ── simetrías verificadas ─────────────────────────────────────────────────
    reversa = s[::-1]
    # sim_reversa: fracción de posiciones donde s[i] == s[N-1-i] (palíndromo)
    sim_reversa   = sum(1 for a,b in zip(s, reversa) if a == b) / n
    # sim_media_vuelta: igual que sim_reversa pero solo sobre la mitad
    sim_media     = sum(1 for i in range(n//2) if s[i] == s[n-1-i]) / (n//2)
    # antisim_exacta: s[i] == -s[N-1-i] para todo i (verificado par a par)
    es_antisim    = antisim_exacta(s)

    # ── diferencia con récord anterior ───────────────────────────────────────
    bits_cambiados = None
    posiciones_cambio = None
    if s_prev is not None and len(s_prev) == n:
        cambios = [i for i in range(n) if s[i] != s_prev[i]]
        bits_cambiados    = len(cambios)
        posiciones_cambio = cambios

    # ── energía por zona de lags ──────────────────────────────────────────────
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
        "racha_max":        max(rachas),
        "racha_mean":       round(sum(rachas) / len(rachas), 3),
        "racha_distribucion": racha_dist,
        "sim_reversa":      round(sim_reversa, 4),
        "sim_media_vuelta": round(sim_media, 4),
        "antisim_exacta":   es_antisim,
        "lags_dominantes":  lags_dominantes,
        "bits_influyentes": bits_influyentes,
        "scores_bits_influyentes": scores_bits,
        "C_primeras_10":    C_primeras,
        "C_10_peores":      C_top10,
        "energia_zonas":    energia_zonas,
        "bits_cambiados_vs_anterior":    bits_cambiados,
        "posiciones_cambio_vs_anterior": posiciones_cambio,
        "energia_verificada": None,  # se rellena abajo
    }


def main():
    print(f"[recolector v2] N={N}  leyendo {FUENTE}")
    print(f"[recolector v2] guardando huellas en {SALIDA}")
    print(f"[recolector v2] intervalo={INTERVALO}s  (Ctrl+C para detener)\n")

    E_ultimo  = None
    s_ultimo  = None
    n_huellas = 0

    if os.path.exists(SALIDA):
        with open(SALIDA) as f:
            n_huellas = sum(1 for _ in f)
        print(f"[recolector v2] {n_huellas} huellas previas en {SALIDA}")

    while True:
        try:
            if not os.path.exists(FUENTE):
                print(f"[recolector v2] esperando {FUENTE}...", flush=True)
                time.sleep(INTERVALO)
                continue

            with open(FUENTE) as f:
                data = json.load(f)

            E_actual = data["E"]
            s_actual = [1 if c == "+" else -1 for c in data["seq"]]

            if E_ultimo is None or E_actual < E_ultimo:
                h = huella(s_actual, E_prev=E_ultimo, s_prev=s_ultimo)

                E_calc = energia_exacta(s_actual)
                h["energia_verificada"] = (E_calc == E_actual)
                if not h["energia_verificada"]:
                    print(f"[recolector v2] AVISO: E archivo={E_actual} != calculada={E_calc}")

                with open(SALIDA, "a") as f:
                    f.write(json.dumps(h) + "\n")

                n_huellas += 1
                delta  = f"  Δbits={h['bits_cambiados_vs_anterior']}" \
                         if h['bits_cambiados_vs_anterior'] else ""
                antisim = "antisim=✓" if h['antisim_exacta'] else "antisim=✗"
                print(f"[recolector v2] récord #{n_huellas}  E={E_actual}  "
                      f"F={h['F']:.4f}{delta}  {antisim}  "
                      f"lags_dom={h['lags_dominantes']}  "
                      f"racha_max={h['racha_max']}",
                      flush=True)

                E_ultimo = E_actual
                s_ultimo = s_actual[:]

        except KeyboardInterrupt:
            print(f"\n[recolector v2] detenido. {n_huellas} huellas guardadas.")
            break
        except Exception as e:
            print(f"[recolector v2] error: {e}", flush=True)

        time.sleep(INTERVALO)


if __name__ == "__main__":
    main()
