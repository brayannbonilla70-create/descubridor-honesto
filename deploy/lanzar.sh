#!/bin/bash
# lanzar.sh — arranca 4 workers en paralelo con buscar_tabu4.py
# Uso: bash lanzar.sh [N] [OPT]
# Ej:  bash lanzar.sh 70 308

N=${1:-70}
OPT=${2:-308}
TANDAS=300
DIR="$(cd "$(dirname "$0")" && pwd)"
MOTOR="$DIR/buscar_tabu4.py"

if [ ! -f "$MOTOR" ]; then
    echo "ERROR: no encuentro $MOTOR"
    exit 1
fi

echo "Matando procesos anteriores de buscar_tabu4..."
pkill -f "buscar_tabu4.py" 2>/dev/null
sleep 1

echo "Lanzando 4 workers  N=$N  OPT=$OPT  tandas=$TANDAS"
echo ""

nohup python3 "$MOTOR" $N $OPT $TANDAS 42   > "$DIR/escalera.out"      2>&1 &
echo "  Worker S42   PID=$!"

nohup python3 "$MOTOR" $N $OPT $TANDAS 500  > "$DIR/escalera_s500.out" 2>&1 &
echo "  Worker S500  PID=$!"

nohup python3 "$MOTOR" $N $OPT $TANDAS 777  > "$DIR/escalera_s777.out" 2>&1 &
echo "  Worker S777  PID=$!"

nohup python3 "$MOTOR" $N $OPT $TANDAS 1234 > "$DIR/escalera_s1234.out" 2>&1 &
echo "  Worker S1234 PID=$!"

echo ""
echo "Todos lanzados. Monitorea con:  watch -n5 bash progreso.sh"
echo "O en bucle:                     while true; do bash progreso.sh; sleep 10; done"
