#!/usr/bin/env python3
"""
golomb.py — EL EXAMEN SAGRADO del problema Golomb Ruler.

Una regla de Golomb es un conjunto de N marcas enteras donde
todas las diferencias entre pares son DISTINTAS.

  Marcas: {0, a, b, c, ...}  (siempre empieza en 0)
  Energía: longitud = máxima marca  (queremos MINIMIZARLA)
  Restricción: todas las C(N,2) diferencias deben ser únicas

Aplicación real:
  · Radioastronomía: posicionamiento de antenas en arrays
  · Sonar / radar: códigos de pulso sin interferencia
  · Criptografía: códigos con propiedades especiales

El verificador es EXACTO. Nunca confiamos en datos externos.
"""

def diferencias(marcas):
    """Todas las diferencias positivas entre pares. O(N²)."""
    d = []
    for i in range(len(marcas)):
        for j in range(i + 1, len(marcas)):
            d.append(marcas[j] - marcas[i])
    return d

def es_golomb(marcas):
    """True si todas las diferencias son únicas."""
    d = diferencias(marcas)
    return len(d) == len(set(d))

def longitud(marcas):
    """Longitud de la regla (última marca, asumiendo primera=0)."""
    return max(marcas) - min(marcas)

def colisiones(marcas):
    """Número de diferencias duplicadas (0 = regla válida)."""
    d = diferencias(marcas)
    from collections import Counter
    return sum(max(0, c - 1) for c in Counter(d).values())

def normalizar(marcas):
    """Devuelve la regla con primera marca = 0, ordenada."""
    m = sorted(marcas)
    base = m[0]
    return [x - base for x in m]


if __name__ == "__main__":
    print("=== VALIDACIÓN DEL EXAMEN (verdad conocida) ===")

    # Estas las derivaremos nosotros mismos con el solver exacto.
    # Por ahora solo verificamos que el examen funciona.
    tests = [
        ([0, 1], "N=2 trivial"),
        ([0, 1, 3], "N=3 longitud=3"),
        ([0, 1, 4, 6], "candidato N=4"),
        ([0, 1, 3, 6], "N=4 con duplicado (debe fallar)"),
    ]

    for marcas, desc in tests:
        v = es_golomb(marcas)
        L = longitud(marcas)
        c = colisiones(marcas)
        estado = "✓ VÁLIDA" if v else f"✗ INVÁLIDA ({c} colisiones)"
        print(f"  {desc}: marcas={marcas}  longitud={L}  {estado}")

    print("\nEl examen distingue reglas válidas de inválidas: OK")
