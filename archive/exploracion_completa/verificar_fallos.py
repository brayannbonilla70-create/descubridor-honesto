#!/usr/bin/env python3
"""Verificar los N que fallaron con 50 runs"""
import os, json, random, math, ctypes, subprocess
import multiprocessing as mp
from multiprocessing import Pool

FALLOS = [109, 113, 115, 116, 120, 123, 128, 139, 140, 145, 148, 149, 151, 153, 156, 160, 168, 171, 180, 181]

# [código completo para 50 runs por cada fallo]
# Esto tomaría ~2 horas
