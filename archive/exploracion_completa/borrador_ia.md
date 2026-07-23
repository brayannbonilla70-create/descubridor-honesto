# Borrador para Análisis por IA — Proyecto LABS Distribuido
## Fecha: 2026-06-15

---

## Contexto del Proyecto

Este documento presenta datos empíricos originales sobre el problema
Low Autocorrelation Binary Sequences (LABS), recolectados mediante un
sistema de búsqueda distribuida desarrollado desde cero.

**Sistema utilizado:**
- Motor tabú en C con perturbaciones adaptativas
- Arquitectura distribuida: PC (2 núcleos) + tablet ARM (8 núcleos) + iPhone + Android
- Recolector estructural automático de huellas por cada récord
- Dashboard en tiempo real con coordinación via Flask/REST

**Hardware:**
- PC principal: Linux x86_64, 2 núcleos
- Tablet: Qualcomm APQ8076, 8 núcleos ARM, 2.8GB RAM
- Dispositivos adicionales: iPhone, Android, web browsers

---

## Datos Recolectados — Escalera N=70→80→90→100

### Descenso documentado por N

| N  | E_inicio | E_final | Huellas | Tiempo | Ratio |
|----|----------|---------|---------|--------|-------|
| 70 | 455      | 335     | 7       | 11min  | 1.36x |
| 80 | 584      | 452     | 9       | 36min  | 1.29x |
| 90 | 693      | 597*    | 8+      | cont.  | 1.16x |

*aún en progreso cuando se ejecutaron los experimentos

### Observación 1 — Saltos múltiplos de 4
Todos los saltos de energía observados son múltiplos de 4.
Esto es matemáticamente necesario por la estructura de LABS:
al flipear s[j], ΔE = Σ_k (C_k_nuevo² - C_k_viejo²) donde
cada término es divisible por 4 debido a la aritmética de correlaciones.

**Pregunta para la IA:** ¿Implica esto que el paisaje de energía tiene
estructura de retículo Z/4Z? ¿Qué consecuencias tiene para el diseño
de algoritmos de búsqueda?

---

## Experimento A — Transición de Fase Estructural

**Hipótesis:** Las correlaciones entre métricas estructurales y E
cambian de signo en algún N* entre 80 y 90.

**Evidencia previa:**
- N=70: r(racha_max, E) = +0.200 (positivo)
- N=80: r(racha_max, E) = +0.577 (positivo)  
- N=90: r(racha_max, E) = -0.591 (NEGATIVO)

Interpretación: Para N pequeño, secuencias con rachas largas tienden
a tener E MÁS alta. Para N grande, tienden a tener E MÁS baja.
Hay un punto de inversión.

**Datos del experimento (15 muestras por N):**

```
N     r_racha_max   r_densidad   r_E_k_corta
70          +0.010       +0.063        -0.140
75          +0.178       +0.095        +0.142
80          -0.224       +0.040        -0.249
82          +0.271       +0.109        +0.577
84          -0.118       -0.418        -0.132
86          +0.294       -0.264        +0.065
88          +0.074       +0.124        +0.225
90          +0.038       +0.156        +0.483
```

**N* detectado:** 86

**Pregunta para la IA:** ¿Tiene precedente esta transición en la literatura
de spin glasses o de problemas combinatorios? ¿Es N* función de alguna
propiedad algebraica de N (primos, potencias de 2, etc.)?

---

## Experimento B — Retículo de Energía

**Hipótesis:** Los saltos de energía entre récords sucesivos son
siempre múltiplos de 4, y ciertos múltiplos nunca ocurren ("saltos prohibidos").

**Datos observados en la escalera:**
- N=70: saltos = [8, 40, 40, 8, 8, 16] — todos ÷ 4 ✓
- N=80: saltos = [4, 24, 12, 4, 24, 40, 4, 20] — todos ÷ 4 ✓
- N=90: saltos = [16, 8, 8, 16, 16, 8, 24] — todos ÷ 4 ✓

**Datos del experimento sistemático:**

N=70: 15 saltos, 100.0% son múltiplos de 4
  Módulos mod 4: {0: 15}
  Saltos únicos observados: [8, 16, 24, 32, 40, 80]

N=80: 27 saltos, 100.0% son múltiplos de 4
  Módulos mod 4: {0: 27}
  Saltos únicos observados: [4, 8, 12, 16, 20, 24, 28, 32, 44, 48, 52, 60]

N=90: 19 saltos, 100.0% son múltiplos de 4
  Módulos mod 4: {0: 19}
  Saltos únicos observados: [8, 16, 40, 48, 56, 64, 80]


**Pregunta para la IA:** ¿Existe una demostración formal de que
todos los saltos son múltiplos de 4? ¿Hay saltos que son imposibles
(múltiplos de 4 que nunca ocurren) y por qué?

---

## Experimento C — Mapa de Cuencas de Atracción

**Hipótesis:** El paisaje de LABS para N=70 tiene múltiples cuencas
de atracción bien separadas. El número de cuencas crece con N.

**Datos del experimento (30 búsquedas independientes por N):**

**N=70:**
- Búsquedas: 30
- Cuencas distintas encontradas: 9
- Rango E: [383, 479]
- E más frecuente (moda): 447
- Distribución: [(383, 1), (415, 2), (431, 4), (439, 4), (447, 6), (455, 5), (463, 3), (471, 2)]
  E=455: 5 secuencias, 5 distintas
  E=479: 3 secuencias, 3 distintas
  E=463: 3 secuencias, 3 distintas
  E=431: 4 secuencias, 4 distintas
  E=439: 4 secuencias, 4 distintas

**N=90:**
- Búsquedas: 30
- Cuencas distintas encontradas: 15
- Rango E: [677, 821]
- E más frecuente (moda): 805
- Distribución: [(677, 1), (693, 1), (717, 3), (725, 1), (741, 2), (749, 2), (757, 3), (765, 1)]
  E=781: 1 secuencias, 1 distintas
  E=813: 3 secuencias, 3 distintas
  E=717: 3 secuencias, 3 distintas
  E=805: 4 secuencias, 4 distintas
  E=757: 3 secuencias, 3 distintas


**Pregunta para la IA:** ¿La distribución de cuencas es consistente
con la teoría de spin glasses (distribución de Parisi)? ¿Cuántas
cuencas debería haber teóricamente para N=70?

---

## Correlaciones Cruzadas entre N

Una de las observaciones más intrigantes es que algunas correlaciones
son consistentes entre N y otras no:

| Métrica          | N=70  | N=80  | N=90  | Consistente |
|------------------|-------|-------|-------|-------------|
| r(racha_max, E)  | +0.20 | +0.58 | -0.59 | ✗ CAMBIA    |
| r(densidad, E)   | +0.61 | +0.64 | -0.86 | ✗ CAMBIA    |
| r(E_k_corta, E)  | +0.69 |  N/A  | +0.87 | ✓ ESTABLE   |
| r(E_k_media, E)  | +0.21 | +0.56 |  N/A  | ✓ ESTABLE   |

Las métricas de distribución de energía por zona son estables.
Las métricas de distribución de bits (racha, densidad) cambian de signo.

**Interpretación tentativa:** La zona de lags cortos siempre predice
E total (r positivo consistente). Pero la relación entre estructura
de bits y E depende del tamaño del problema de forma no monotónica.

---

## Preguntas Abiertas para la IA

1. **Transición de fase:** ¿Es el cambio de signo en N* una transición
   de fase en el sentido termodinámico? ¿Hay precedentes en spin glasses?

2. **Retículo:** Si E ∈ 4Z (múltiplos de 4), ¿el problema LABS
   es equivalente a un problema de optimización en Z/4Z?

3. **Cuencas:** ¿El número de cuencas distintas escala como O(2^N),
   O(N²), o alguna otra función? ¿Tiene implicaciones para la
   dificultad computacional del problema?

4. **Factor de mérito:** La brecha con el óptimo crece: 13.6% (N=70),
   18.9% (N=80), ~19% (N=90). ¿Es esta brecha una función conocida de N?

5. **Arquitectura distribuida:** ¿Existe evidencia de que búsquedas
   desde semillas distintas exploran cuencas estructuralmente diferentes,
   o simplemente el mismo paisaje desde puntos distintos?

---

## Metodología — Para Reproducibilidad

**Motor:** labs_motor.c — tabú incremental en C, O(N) por flip
**Recolector:** recolector_v2.py — huella estructural por récord
**Escalera:** escalera_completa.py — documentación automática N=70→100
**Servidor:** servidor_labs_v2.py — coordinación distribuida REST

Todo el código disponible en el directorio del proyecto.
Los datos crudos están en huellas_N*.jsonl y atlas_N*.json.

---

*Generado automáticamente por experimentos_avanzados.py*
*2026-06-15 20:01:42*
