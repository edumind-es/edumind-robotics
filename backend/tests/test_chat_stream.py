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
El chat en streaming es lo que usan el Laboratorio y Vibe Coding.

Entre agosto y diciembre de 2026 estuvo roto en producción: el router pasaba
un argumento («idioma») que OllamaService.chat_stream() no acepta, y ningún
test lo cubría. Estos tests sustituyen a Ollama por un falso que exige la
misma firma que el método real, así que cualquier argumento que no exista
vuelve a hacer fallar la suite.
"""

import inspect
import json

from fastapi.testclient import TestClient

from app.main import app
from app.routers import chat as chat_router
from app.services.ollama_service import OllamaService


client = TestClient(app)


def _falso_chat_stream(llamadas):
    firma = inspect.signature(OllamaService.chat_stream)

    async def chat_stream(*args, **kwargs):
        # Lanza TypeError igual que el método real si sobra o falta algo
        firma.bind(None, *args, **kwargs)
        llamadas.append(kwargs)
        for trozo in ["```python\n", "display.show(Image.HEART)\n", "```"]:
            yield trozo

    return chat_stream


def _leer_sse(texto):
    contenido = ""
    for linea in texto.split("\n"):
        if linea.startswith("data: ") and linea[6:] != "[DONE]":
            dato = linea[6:]
            try:
                contenido += json.loads(dato)
            except ValueError:
                contenido += dato
    return contenido


def test_chat_stream_devuelve_la_respuesta_del_modelo(monkeypatch):
    llamadas = []
    monkeypatch.setattr(
        chat_router.ollama_service, "chat_stream", _falso_chat_stream(llamadas)
    )

    respuesta = client.post(
        "/api/chat/message/stream",
        json={
            "message": "¿Cómo muestro un corazón?",
            "conversation_history": [],
            "platform": "micro:bit",
            "language": "micropython",
            "difficulty": "beginner",
            "idioma": "es",
        },
    )

    assert respuesta.status_code == 200
    contenido = _leer_sse(respuesta.text)
    assert "⚠️ Error" not in contenido
    assert "display.show(Image.HEART)" in contenido
    assert len(llamadas) == 1


def test_vibe_coding_llama_al_modelo_con_argumentos_validos(monkeypatch):
    llamadas = []
    monkeypatch.setattr(
        chat_router.ollama_service, "chat_stream", _falso_chat_stream(llamadas)
    )

    respuesta = client.post(
        "/api/chat/generate-code/stream",
        json={
            "objective": "Mostrar un corazón que parpadee",
            "platform": "micro:bit",
            "language": "micropython",
            "idioma": "es",
        },
    )

    assert respuesta.status_code == 200
    assert "display.show(Image.HEART)" in _leer_sse(respuesta.text)
    assert "⚠️ Error" not in _leer_sse(respuesta.text)
    assert llamadas[0]["num_predict"] == chat_router.VIBE_NUM_PREDICT


def test_chat_stream_funciona_en_otro_idioma(monkeypatch):
    llamadas = []
    monkeypatch.setattr(
        chat_router.ollama_service, "chat_stream", _falso_chat_stream(llamadas)
    )

    respuesta = client.post(
        "/api/chat/message/stream",
        json={"message": "Como amoso un corazón?", "idioma": "gl"},
    )

    assert respuesta.status_code == 200
    assert "⚠️ Error" not in _leer_sse(respuesta.text)
    assert len(llamadas) == 1
