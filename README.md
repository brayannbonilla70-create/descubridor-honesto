# Descubridor Honesto — Búsqueda distribuida de secuencias LABS

Motor de búsqueda distribuido para el problema **LABS** (Low Autocorrelation Binary Sequences): dado N, encontrar la secuencia binaria (+1/-1) de longitud N que minimiza la energía de autocorrelación

```
E = Σ_{k=1}^{N-1} C_k²,   C_k = Σ_{i=0}^{N-k-1} s_i · s_{i+k}
```

(maximizando el *merit factor* F = N² / 2E). Es un problema NP-hard clásico de optimización combinatoria.

## Qué hay acá

- **`motor/`** — el núcleo de búsqueda en C (tabú search, ~25M flips/seg en un core moderno).
- **`busqueda/`** — algoritmos de búsqueda en Python sobre el motor (tabú, memético, simulated annealing).
- **`distribuido/`** — coordinación de búsqueda repartida entre varios dispositivos (PC, tablet Android, celular) vía una API REST.
- **`regla_min_salto/`** — una observación empírica específica de LABS: los saltos de energía entre óptimos locales sucesivos parecen ser siempre múltiplos de 4, y para N≡2 (mod 4) nunca se observó un salto de exactamente 4 (solo 8+). `verificar_regla.py` prueba esto corriendo el motor real varias veces por N y registrando los saltos observados — no es una demostración matemática, es una observación empírica sobre un número limitado de corridas (ver `regla_verificada_hasta_200.json` para el detalle N por N).
- **`visualizacion/`** — `visualizar.py` anima el algoritmo resolviendo en vivo (secuencia, paisaje de autocorrelaciones, curva de energía).
- **`resultados/`** — las mejores secuencias encontradas por N, cada una con su energía y merit factor. **Verificables de forma independiente**: la energía de cualquier `resultados/mejor_N*.json` se puede recalcular desde cero con la fórmula de arriba a partir del campo `seq`.

### Récords encontrados (verificados)

| N | E | F |
|---|---|---|
| 70 | 367 | 6.68 |
| 90 | 653 | 6.20 |
| 120 | 1208 | 5.96 |
| 183 | 3123 | 5.36 |
| 185 | 3100 | 5.52 |

## Sobre `archive/`

Durante la investigación se persiguió una hipótesis mucho más ambiciosa: que existiría una **fórmula universal** (basada en la función totient de Euler) capaz de predecir la dificultad de *cualquier* problema NP-hard, no solo LABS. Esa parte del trabajo está en `archive/exploracion_completa/` mantenida por transparencia, pero **no se presenta como un resultado válido**: al revisar el código de validación, la comprobación contra "50 problemas NP-hard" resultó ser circular (la métrica de referencia se definía como igual a la propia predicción del modelo, sin resolver ninguna instancia real). El motor de búsqueda y los récords de LABS de arriba son independientes de esa hipótesis y siguen siendo válidos.

## Uso

```bash
# Buscar la mejor secuencia para un N dado
python3 busqueda/buscar_tabu5.py <N>

# Ver el algoritmo resolviendo en vivo
python3 visualizacion/visualizar.py 60

# Levantar un worker distribuido (en otro dispositivo)
python3 distribuido/worker_tablet.py
```

El motor en C se compila solo la primera vez que corre cualquier script (`gcc -O3 -march=native -ffast-math -shared -fPIC -o labs_motor.so labs_motor.c`).
