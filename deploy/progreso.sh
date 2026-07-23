#!/bin/bash
# progreso.sh — dashboard para buscar_tabu4.py
# Uso: bash progreso.sh
#      watch -n5 bash progreso.sh
#      while true; do bash progreso.sh; sleep 10; done

INICIO=543; OPT=308; RANGO=$((INICIO - OPT))
DIR="$(cd "$(dirname "$0")" && pwd)"

clear
echo "╔══════════════════════════════════════════════════════╗"
echo "║    ESCALERA LABS v4 — N=70  (objetivo E=308)        ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

mostrar() {
    local nombre=$1
    local archivo=$2
    local semilla=$3

    [ ! -f "$archivo" ] && echo "  $nombre │ sin datos aún" && return

    local E=$(grep "NUEVO mejor\|mejor global" "$archivo" 2>/dev/null \
              | grep -oP 'E=\K[0-9]+' | tail -1)
    local tanda=$(grep -oP 'tanda \K[0-9]+' "$archivo" 2>/dev/null | tail -1)
    [ -z "$E" ] && E=$INICIO
    [ -z "$tanda" ] && tanda=0

    local avance=$(( RANGO - (E - OPT) ))
    [ $avance -lt 0 ] && avance=0
    local pct=$(( avance * 100 / RANGO ))
    local bloques=$(( pct * 35 / 100 ))
    local vacios=$(( 35 - bloques ))
    local barra=""
    for i in $(seq 1 $bloques); do barra="${barra}█"; done
    for i in $(seq 1 $vacios);  do barra="${barra}░"; done

    # Detectar PID por semilla
    local pid=$(pgrep -f "buscar_tabu4.py 70 308 300 ${semilla}$" | head -1)
    local cpu="✗"
    if [ -n "$pid" ]; then
        cpu=$(ps -p "$pid" -o %cpu= 2>/dev/null | awk '{printf "%.0f", $1}')
        [ -z "$cpu" ] && cpu="✗"
    fi

    local mins=$(( ($(date +%s) - $(stat -c %Y "$archivo" 2>/dev/null || echo $(date +%s))) / 60 ))
    local opt_flag=$(grep "ÓPTIMO ALCANZADO" "$archivo" 2>/dev/null)

    if [ -n "$opt_flag" ]; then
        echo "  $nombre │$barra│ ✓ ÓPTIMO!  CPU:${cpu}%"
    else
        echo "  $nombre │$barra│ ${pct}%  E=$E  t=$tanda  CPU:${cpu}%  (hace ${mins}min)"
    fi
}

mostrar " S42  " "$DIR/escalera.out"       42
mostrar " S500 " "$DIR/escalera_s500.out"  500
mostrar " S777 " "$DIR/escalera_s777.out"  777
mostrar " S1234" "$DIR/escalera_s1234.out" 1234

echo ""
echo "  Inicio E=$INICIO → Objetivo E=$OPT"
ACTIVOS=$(pgrep -c -f 'buscar_tabu4.py' 2>/dev/null || echo 0)
echo "  Activos: $ACTIVOS  │  $(date '+%H:%M:%S')"
