#!/bin/bash
# estado.sh — muestra el mejor resultado de cada explorador
echo "====== ESCALERA LABS — $(date '+%H:%M:%S') ======"
for f in escalera.out escalera_s7.out escalera_s99.out escalera_s314.out; do
    semilla=$(echo $f | grep -o 's[0-9]*' | head -1)
    [ -z "$semilla" ] && semilla="s42"
    mejor=$(grep "NUEVO mejor\|mejor hallado\|ÓPTIMO\|mejor global" $f 2>/dev/null | tail -1)
    peldano=$(grep "PELDAÑO N=" $f 2>/dev/null | tail -1 | grep -o 'N=[0-9]*')
    echo "  [$semilla] $peldano | $mejor"
done
echo ""
echo "Procesos activos: $(pgrep -c escalar.py 2>/dev/null || echo 0)"
