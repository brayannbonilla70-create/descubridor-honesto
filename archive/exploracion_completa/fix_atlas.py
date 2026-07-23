#!/usr/bin/env python3
"""
fix_atlas.py — Recalcula antisim_exacta correctamente en todas las huellas.
Reescribe el jsonl con la métrica corregida.
"""
import sys, os, json

N   = int(sys.argv[1]) if len(sys.argv) > 1 else 80
DIR = os.path.dirname(os.path.abspath(__file__))
# Buscar en el directorio actual si no se pasa
jsonl = f"huellas_N{N}.jsonl"

if not os.path.exists(jsonl):
    print(f"No encuentro {jsonl} en el directorio actual")
    sys.exit(1)

def antisim_exacta(s):
    N = len(s)
    return all(s[i] == -s[N-1-i] for i in range(N//2))

huellas = []
with open(jsonl) as f:
    for linea in f:
        if linea.strip():
            h = json.loads(linea)
            s = [1 if c=='+' else -1 for c in h['seq']]
            h['antisim_exacta'] = antisim_exacta(s)
            # Marcar sim_complemento como legacy incorrecto
            h['sim_complemento_LEGACY_INVALIDO'] = h.pop('sim_complemento', None)
            huellas.append(h)

# Reescribir
with open(jsonl, 'w') as f:
    for h in huellas:
        f.write(json.dumps(h) + '\n')

n_antisim = sum(1 for h in huellas if h['antisim_exacta'])
print(f"Corregidas {len(huellas)} huellas N={N}")
print(f"antisim_exacta=True: {n_antisim}/{len(huellas)}")
print(f"La hipótesis antisimétrica: {'se sostiene' if n_antisim==len(huellas) else 'NO se sostiene — era artefacto de métrica rota'}")
