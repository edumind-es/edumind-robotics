/*
 * Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
 * Author: Luis Vilela Acuña
 *
 * Cliente de Vibe Coding: el alumno describe una idea y la IA escribe el
 * programa.
 *
 * Va contra /api/chat/generate-code/stream, que añade la referencia de la API
 * real de la placa y las reglas de Vibe Coding. No comparte conversación con
 * el chat del Laboratorio: cada idea empieza de cero.
 */

import { nivelExplicacion, idiomaActual } from '../hooks/usePreferencias'

const API_BASE = import.meta.env.VITE_API_BASE ?? '/api'

/* Cada fragmento llega como JSON para no romper el formato SSE con saltos de
   línea; si alguno no viniera codificado, se usa tal cual. */
function decodificar(dato: string): string {
  try {
    const valor = JSON.parse(dato)
    return typeof valor === 'string' ? valor : dato
  } catch {
    return dato
  }
}

export interface OpcionesGeneracion {
  objetivo: string
  /* Plataforma tal como la espera el backend: 'micro:bit', 'nezha'... */
  plataforma: string
  signal?: AbortSignal
  /* Se llama con el texto acumulado cada vez que llega un fragmento. */
  onChunk: (textoAcumulado: string) => void
}

export async function generarCodigo({
  objetivo,
  plataforma,
  signal,
  onChunk,
}: OpcionesGeneracion): Promise<void> {
  const respuesta = await fetch(`${API_BASE}/chat/generate-code/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    signal,
    body: JSON.stringify({
      objective: objetivo,
      platform: plataforma,
      language: 'micropython',
      difficulty: 'beginner',
      nivel: nivelExplicacion(),
      idioma: idiomaActual(),
    }),
  })

  if (!respuesta.ok || !respuesta.body) {
    throw new Error(`La IA no respondió (${respuesta.status})`)
  }

  const lector = respuesta.body.getReader()
  const decodificador = new TextDecoder()
  let acumulado = ''
  let resto = ''

  for (;;) {
    const { done, value } = await lector.read()
    if (done) break

    /* Un fragmento de red puede cortar una línea SSE por la mitad: se guarda
       el resto y se une al siguiente trozo. */
    resto += decodificador.decode(value, { stream: true })
    const lineas = resto.split('\n')
    resto = lineas.pop() ?? ''

    for (const linea of lineas) {
      if (!linea.startsWith('data: ')) continue
      const dato = linea.slice(6)
      if (dato === '[DONE]') continue
      acumulado += decodificar(dato)
      onChunk(acumulado)
    }
  }
}
