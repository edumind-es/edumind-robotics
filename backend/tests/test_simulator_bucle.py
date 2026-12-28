#!/usr/bin/env python3

#
# Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
# Author: Luis Vilela Acuña
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#

"""
Un `while True` es lo normal en un micro:bit (parpadear, esperar botones).
Antes el simulador tardaba más de 3 minutos en cortarlo y bloqueaba el
servidor; ahora se detiene a los pocos segundos sin dar error.
"""

import time

from app.simulator.code_executor import TIEMPO_MAXIMO_S, create_executor


PARPADEO = """from microbit import *
while True:
    display.show(Image.HEART)
    sleep(500)
    display.clear()
    sleep(500)
"""


def test_bucle_infinito_se_detiene_sin_error():
    ejecutor = create_executor("test-bucle")

    inicio = time.monotonic()
    resultado = ejecutor.execute_code(PARPADEO)
    duracion = time.monotonic() - inicio

    assert resultado["success"] is True
    assert resultado["error"] is None
    assert duracion < TIEMPO_MAXIMO_S + 2
    assert any("se repite sin parar" in linea for linea in ejecutor.simulator.output_log)


def test_el_alumno_no_puede_capturar_la_parada():
    ejecutor = create_executor("test-bucle-try")
    codigo = """from microbit import *
while True:
    try:
        sleep(100)
    except Exception:
        pass
"""
    inicio = time.monotonic()
    resultado = ejecutor.execute_code(codigo)

    assert resultado["success"] is True
    assert time.monotonic() - inicio < TIEMPO_MAXIMO_S + 2
