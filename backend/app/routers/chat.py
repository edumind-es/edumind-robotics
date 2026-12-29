#
# Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
# Author: Luis Vilela Acuña
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#

"""
Router para endpoints de chat con IA educativa.
Soporta streaming de respuestas para mejor UX.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from typing import List
import json
import logging

from ..models.schemas import (
    ChatRequest,
    ChatResponse,
    CodeGenerationRequest,
    CodeExplanationRequest,
    MessageRole
)
from ..services import ollama_service, lesson_engine
from ..services.idiomas import instruccion_idioma, modelo_para, endpoint_para
from ..services.ai_guardian import (
    assess_prompt,
    build_guarded_system_prompt,
    refusal_message,
    sanitize_history,
    sanitize_text,
)

router = APIRouter(prefix="/api/chat", tags=["Chat"])
logger = logging.getLogger(__name__)

# Vibe Coding: el alumno describe una idea y recibe un programa que pueda
# ejecutar, leer y modificar. Aquí sí se escribe el programa entero (a
# diferencia del tutor), así que se pide que sea corto y que funcione.
REGLAS_VIBE_CODING = """MODO VIBE CODING (estas reglas mandan sobre las anteriores):
- Responde SIEMPRE con UN bloque ```python con el programa completo, y después la explicación.
- El programa debe ejecutarse tal cual: si defines una función, llámala.
- Programa corto: menos de 25 líneas. Prefiere `Image.HEART` y similares a dibujar imágenes a mano.
- Para mostrar un número usa `display.show(numero)`; no dibujes números ni caras de dado con `set_pixel`.
- Si hace falta azar, usa `import random` y `random.randint(a, b)`.
- Para que algo se repita o responda a los botones, usa `while True:` con `sleep(...)` dentro.
- Comentarios breves en el código.
- Después del código, explica en 2-3 frases sencillas qué hace, para alumnado de 7 a 12 años."""

# Tope de tokens para Vibe Coding: un programa completo con explicación no
# cabe en los 400 del tutor (el dado salía cortado). A ~13 tokens/s son
# unos 50 s como máximo.
VIBE_NUM_PREDICT = 700


def sse_data(payload: str) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


@router.post("/message/stream")
async def chat_message_stream(request: ChatRequest):
    """
    Chat con la IA con respuestas en streaming.

    Returns:
        StreamingResponse con texto de la IA en tiempo real
    """
    try:
        guardrail = assess_prompt(request.message)
        if not guardrail.allowed:
            async def blocked_generate():
                yield sse_data(refusal_message(guardrail))
                yield "data: [DONE]\n\n"

            return StreamingResponse(
                blocked_generate(),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            )

        # Detectar si es una solicitud DIRECTA de código (desde Vibe Coding)
        is_direct_code_request = request.message.startswith("GENERA CÓDIGO")

        # Preparar historial de mensajes para Ollama
        messages = sanitize_history(
            {"role": msg.role.value, "content": msg.content}
            for msg in request.conversation_history
        )

        # Añadir mensaje actual del usuario
        messages.append({
            "role": "user",
            "content": sanitize_text(request.message)
        })

        # Elegir contexto según el tipo de solicitud
        if is_direct_code_request:
            # Para Vibe Coding: prompt directo sin contexto educativo complejo
            system_prompt = """Eres un generador de código MicroPython para micro:bit.
Tu ÚNICA tarea es generar código funcional siguiendo EXACTAMENTE las instrucciones del usuario.
SIEMPRE escribe el código dentro de bloques ```python
NO añadas explicaciones largas ANTES del código.
El código DEBE ser completo y ejecutable."""
        else:
            # Para chat educativo: contexto completo con markdown
            system_prompt = lesson_engine.build_educational_context(
                objective=request.message,
                platform=request.platform,
                language=request.language,
                difficulty=request.difficulty,
                nivel=request.nivel.value,
            )
        system_prompt = build_guarded_system_prompt(system_prompt)
        system_prompt = f"{system_prompt}\n\n{instruccion_idioma(request.idioma.value)}"

        # Streaming de respuesta
        async def generate():
            try:
                async for chunk in ollama_service.chat_stream(
                    messages=messages,
                    system_prompt=system_prompt,
                    temperature=0.3 if is_direct_code_request else 0.7,
                    model=modelo_para(request.idioma.value, ollama_service.default_model),
                    base_url=endpoint_para(request.idioma.value),
                    # El idioma ya va en system_prompt (instruccion_idioma);
                    # chat_stream no acepta el argumento «idioma».
                ):
                    # Enviar chunk como Server-Sent Event
                    yield sse_data(chunk)

                # Señal de fin
                yield "data: [DONE]\n\n"

            except Exception as e:
                logger.error(f"Error in streaming: {e}")
                yield sse_data(f"⚠️ Error: {str(e)}")
                yield "data: [DONE]\n\n"

        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",  # Disable nginx buffering
            }
        )

    except Exception as e:
        logger.error(f"Error in chat_message_stream: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/message", response_model=ChatResponse)
async def chat_message(request: ChatRequest):
    """
    Chat con la IA (sin streaming - para compatibilidad).

    Returns:
        Respuesta completa de la IA
    """
    try:
        guardrail = assess_prompt(request.message)
        if not guardrail.allowed:
            return ChatResponse(
                response=refusal_message(guardrail),
                suggested_code=None,
                explanation=guardrail.reason
            )

        # Construir contexto educativo
        educational_context = lesson_engine.build_educational_context(
            objective=request.message,
            platform=request.platform,
            language=request.language,
            difficulty=request.difficulty,
            nivel=request.nivel.value,
        )
        educational_context = build_guarded_system_prompt(educational_context)
        educational_context = (
            f"{educational_context}\n\n{instruccion_idioma(request.idioma.value)}"
        )

        # Preparar mensajes
        messages = sanitize_history(
            {"role": msg.role.value, "content": msg.content}
            for msg in request.conversation_history
        )
        messages.append({
            "role": "user",
            "content": sanitize_text(request.message)
        })

        # Recopilar respuesta completa
        full_response = ""
        async for chunk in ollama_service.chat_stream(
            messages=messages,
            system_prompt=educational_context,
            temperature=0.7
        ):
            full_response += chunk

        return ChatResponse(
            response=full_response,
            suggested_code=None,
            explanation=None
        )

    except Exception as e:
        logger.error(f"Error in chat_message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-code/stream")
async def generate_code_stream(request: CodeGenerationRequest):
    """
    Genera código basado en objetivo del alumno (streaming).

    Returns:
        StreamingResponse con código generado
    """
    try:
        guardrail = assess_prompt(request.objective)
        if not guardrail.allowed:
            async def blocked_generate():
                yield sse_data(refusal_message(guardrail))
                yield "data: [DONE]\n\n"

            return StreamingResponse(
                blocked_generate(),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            )

        # Misma referencia de API real que usa el tutor (sin ella los modelos
        # pequeños inventan funciones), más las reglas propias de Vibe Coding.
        system_prompt = lesson_engine.build_educational_context(
            objective=request.objective,
            platform=request.platform,
            language=request.language,
            difficulty=request.difficulty,
            nivel=request.nivel.value,
        )
        system_prompt = f"{system_prompt}\n\n{REGLAS_VIBE_CODING}"
        system_prompt = build_guarded_system_prompt(system_prompt)
        system_prompt = f"{system_prompt}\n\n{instruccion_idioma(request.idioma.value)}"

        messages = [{
            "role": "user",
            "content": sanitize_text(
                f"Escribe el programa para esto: {request.objective}"
            ),
        }]

        async def generate():
            try:
                async for chunk in ollama_service.chat_stream(
                    messages=messages,
                    system_prompt=system_prompt,
                    temperature=0.3,
                    model=modelo_para(request.idioma.value, ollama_service.default_model),
                    base_url=endpoint_para(request.idioma.value),
                    num_predict=VIBE_NUM_PREDICT,
                ):
                    yield sse_data(chunk)

                yield "data: [DONE]\n\n"

            except Exception as e:
                logger.error(f"Error in code generation: {e}")
                yield sse_data(f"⚠️ Error: {str(e)}")
                yield "data: [DONE]\n\n"

        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            }
        )

    except Exception as e:
        logger.error(f"Error in generate_code_stream: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/explain-code/stream")
async def explain_code_stream(request: CodeExplanationRequest):
    """
    Explica código paso a paso (streaming).

    Returns:
        StreamingResponse con explicación educativa
    """
    try:
        guardrail = assess_prompt(request.code)
        if not guardrail.allowed:
            async def blocked_generate():
                yield sse_data(refusal_message(guardrail))
                yield "data: [DONE]\n\n"

            return StreamingResponse(
                blocked_generate(),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            )

        async def generate():
            try:
                async for chunk in ollama_service.generate_code_explanation(
                    code=request.code,
                    language=request.language.value,
                    context=request.platform.value,
                    focus_line=request.focus_line,
                    nivel=request.nivel.value,
                    model=modelo_para(request.idioma.value, ollama_service.default_model),
                    base_url=endpoint_para(request.idioma.value),
                    idioma=request.idioma.value,
                ):
                    yield sse_data(chunk)

                yield "data: [DONE]\n\n"

            except Exception as e:
                logger.error(f"Error in code explanation: {e}")
                yield sse_data(f"⚠️ Error: {str(e)}")
                yield "data: [DONE]\n\n"

        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            }
        )

    except Exception as e:
        logger.error(f"Error in explain_code_stream: {e}")
        raise HTTPException(status_code=500, detail=str(e))
