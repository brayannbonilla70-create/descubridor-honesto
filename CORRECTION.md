# Corrección — hipótesis de "fórmula universal" retirada

**Fecha:** 2026-07-23

## Qué estaba mal

Entre el 2026-06-01 y el 2026-06-17, este proyecto derivó de investigar el problema LABS (búsqueda combinatoria de secuencias binarias de baja autocorrelación) hacia una hipótesis mucho más ambiciosa: que una fórmula basada en la función totient de Euler, `F(N) = φ(N)/(N mod 4) + max_factor(N-1)`, predecía la dificultad de **50 problemas NP-hard distintos** con ~87% de precisión — presentada como lista para publicar en arXiv.

Esa afirmación no se sostiene.

## Cómo se detectó

Al revisar el código de validación (`validacion_completa_50.py`), la comprobación resultó ser circular: para 40 de los 50 "problemas", el código definía la respuesta correcta (`real`) como **idéntica** a la propia predicción del modelo (`real = es_dificil`), sin resolver ninguna instancia real de ningún problema. Para los otros 10, `real = True` estaba escrito a mano, sin verificación. El valor de `N` usado por "problema" era solo un índice de posición en una lista de nombres (`n = 10 + i * 2`), no una instancia real de TSP, SAT, Knapsack o cualquier otro problema. Con esa validación, cualquier fórmula arbitraria habría dado un resultado similar — no medía nada.

## Qué cambió

- La hipótesis de "fórmula universal" y todo el material que la acompañaba (oráculos, aplicaciones a dominios no relacionados, los 50 validadores, los borradores de paper) se movió a `archive/exploracion_completa/` — preservado por transparencia, **no presentado como resultado válido**.
- Lo que sí es real y quedó verificado de forma independiente (recalculando la energía desde la secuencia binaria cruda, no solo confiando en el número reportado): el motor de búsqueda tabú distribuido y los récords de secuencias LABS en `resultados/`.
- La observación empírica específica de LABS (patrón de salto mínimo de energía según `N mod 4`) se mantuvo, pero documentada con su alcance real: basada en corridas reales del motor de búsqueda, no en una demostración matemática, y sin extenderla a otros problemas.

## Por qué esto queda documentado así, en vez de solo borrado

Un proyecto de investigación pública debería mostrar sus propias correcciones, no esconderlas. Si escondo un error metodológico en algo que hago por curiosidad, no hay razón para confiar en que no esconda un bug en algo que alguien más me está pagando por construir.
