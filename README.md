# EDUmind Robotics

[![EDUmind Robotics. Programa un robot. Sin tener robot.](docs/capturas/portada.jpg)](https://robotics.edumind.es)

Tu alumnado escribe un programa y lo ve funcionar en una placa micro:bit simulada, en el navegador.
Es gratis y no hace falta crear cuentas ni comprar material para empezar.

**[Abrir Robotics](https://robotics.edumind.es)** · [Tus datos](#dónde-están-los-datos) · [Escribir a Luis](mailto:contacto@edumind.es)

## Cambia una palabra y mira los LED

![El programa enseña un corazón, se cambia por una cara contenta y después por una cara dibujada con números](docs/capturas/programar-los-led.gif)

Escribe, pulsa «Ejecutar código» y los LED cambian. En la última cara, cada número es una luz: 0 apagada, 9 encendida.
En la imagen va acelerado.

## Así es por dentro

| | |
|---|---|
| [![Una cara en los LED y, debajo, el programa que la dibuja](docs/capturas/laboratorio.png)](docs/capturas/laboratorio.png)<br>**La placa y el código, juntos**<br>Lo que se escribe abajo se ve arriba. | [![Un programa que pone cara triste cuando hay poca luz](docs/capturas/sensor-de-luz.png)](docs/capturas/sensor-de-luz.png)<br>**Programas que deciden**<br>Con poca luz, cara triste. Con mucha, contenta. |
| [![Mandos para cambiar la temperatura, la luz y el movimiento](docs/capturas/sensores.png)](docs/capturas/sensores.png)<br>**Sensores que mueves tú**<br>Cambia la luz o la temperatura y vuelve a ejecutar. | [![Biblioteca con ejemplos como Corazón parpadeante y Dado digital](docs/capturas/ejemplos.png)](docs/capturas/ejemplos.png)<br>**Quince ejemplos para empezar**<br>Un dado, un termómetro o un contador de pasos. |
| [![La app explica qué hace la línea 3 del programa](docs/capturas/explica-la-linea.png)](docs/capturas/explica-la-linea.png)<br>**«Explícame la línea»**<br>Una IA cuenta qué hace esa instrucción. | [![La IA propone un programa que dibuja una cara contenta y explica cómo funciona](docs/capturas/pedir-un-programa.png)](docs/capturas/pedir-un-programa.png)<br>**Pide un programa con tus palabras**<br>Primero se lee y después se decide si se usa. |

Los programas de las capturas son ejemplos. Las respuestas de la IA son reales, sin retocar.

## Qué más hace

- **Pasa el programa a una micro:bit de verdad,** por cable USB. Solo con Chrome o Edge.
- **Simula también Nezha, mBot y Makey Makey.** De Nezha y Makey Makey hay ejemplos hechos.
- **Descarga el programa** en un archivo de Python o en un ZIP con la guía de carga.
- **Se adapta a quien la usa,** con ajustes de accesibilidad y un modo para pantallas de tinta electrónica.

La exportación a MakeCode y a Scratch está en pruebas y puede fallar.

## Antes de usarlo en clase

**La IA se equivoca.** Puede dar un programa que no funciona o una explicación confusa. Pide al alumnado que lea el código y lo pruebe antes de darlo por bueno.

**Hace falta internet.** Los programas se ejecutan y la IA responde en el servidor de EDUmind.

Empieza sin la IA: abre el corazón, cambiad la imagen y ejecutad. Con eso ya hay clase.

## Dónde están los datos

- **Los proyectos guardados**, en el navegador de ese ordenador. En otro equipo no aparecen.
- **Lo que se escribe a la IA y el código que se ejecuta**, viaja al servidor de EDUmind para dar la respuesta. La app no lo guarda. La conexión pasa por la red de Cloudflare.

La app no pide nombre ni correo, no tiene cuentas de alumnado ni analítica. La IA funciona en el propio servidor de EDUmind, no en el de otra empresa.

El riesgo está en lo que se escribe. Una alumna puede poner su nombre en un programa o contarle algo personal a la IA. Avisa antes: ni nombres, ni datos de nadie. El detalle está en [Privacidad](PRIVACIDAD.md).

## ¿Qué necesitas?

| Tu caso | Ve aquí |
|---|---|
| Quiero probarlo ahora | [Abre Robotics](https://robotics.edumind.es) y ejecuta el programa que ya viene escrito |
| No tengo placas en el centro | Usa el simulador: no hacen falta |
| Tengo una micro:bit | Conéctala por USB y pulsa «Enviar al micro:bit», con Chrome o Edge |
| Algo falla o no se entiende | [Cuéntalo aquí](https://github.com/edumind-es/edumind-robotics/issues), sin datos del alumnado |

## ¿Puedo usarla en mi clase?

Sí. Es gratis y no tienes que pedir permiso. Úsala con tu alumnado y compártela con tu claustro y con quien quieras.

**¿Puedo adaptarla?** También. Si publicas tu versión, mantén la misma licencia libre y cita el original.

**¿Y el logo de EDUmind?** Déjalo tal cual. Puedes usar la app y compartirla gratis con su nombre y su logo, sin pedir permiso ni deber nada. Si la modificas y publicas tu versión, ponle [otro nombre y otro logo](TRADEMARKS.md), para que se sepa que es tuya. Si quieres vender algo con la marca EDUmind, escríbeme antes.

EDUmind Robotics es un proyecto personal, no un producto oficial de ninguna administración.

**EDUmind® · Luis Vilela Acuña**

<sub>[Software libre](LICENSE): AGPL-3.0 o posterior, o EUPL-1.2, a tu elección. EDUmind® es marca registrada; puedes compartir gratis la app original con su nombre y su logo.</sub>

<details>
<summary><b>Para quien programa</b></summary>

Versión 1.0.1 · [Cambios](CHANGELOG.md) · [Decisiones](DECISIONES.md) · [Privacidad](PRIVACIDAD.md) · [Material de terceros](CREDITS.md) · [Colaborar](CONTRIBUTING.md) · [Conducta](CODE_OF_CONDUCT.md) · [Seguridad](SECURITY.md)

FastAPI en el servidor, React en el navegador y un modelo de IA servido con Ollama en la misma máquina.

### Arrancar en local

Frontend:

```bash
cd frontend
npm ci
npm run build
```

Backend:

```bash
cd backend
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Copia `.env.example` a `.env` y rellénalo. Los valores del ejemplo son marcadores: genera secretos nuevos para cualquier despliegue real.

### Pruebas

```bash
cd backend && pytest             # 60 pruebas de API, simulador, guardarraíles de IA, .hex y SSO
cd frontend && npm run lint      # ESLint
cd frontend && npm run build     # compilación con TypeScript
cd frontend && npm run test:e2e  # 7 pruebas Playwright, en ordenador y en móvil
```

La integración continua (`.github/workflows/ci.yml`) pasa lint, build, pytest y Playwright en cada PR y no despliega nada.

### Cómo modificarlo

Todo está pensado para tocarse sin conocer el proyecto entero:

- **Añadir una plantilla de código**: `backend/app/services/code_generator.py`, diccionario `templates` (id, título, dificultad, plataforma, código y explicación). Las plantillas se ejecutan en el simulador en las pruebas (`backend/tests/test_templates_execute.py`), así que si la nueva falla, lo verás en `pytest`.
- **Añadir una lección**: `backend/app/services/lesson_engine.py`, diccionario `lessons`. La referencia de la API que se pasa al modelo está al final del mismo fichero.
- **Añadir o revisar un idioma**: textos de la interfaz en `frontend/src/i18n/textos.ts`; instrucciones del tutor por idioma en `backend/app/services/idiomas.py`.
- **Cambiar el modelo de IA**: `OLLAMA_MODEL` en `backend/.env` (si no se indica, `phi3:latest`; la instancia pública usa `qwen2.5:3b`). El backend rechaza cualquier `OLLAMA_BASE_URL` que no sea local: está hecho a propósito.
- **Desactivar el inicio de sesión (SSO)**: `AUTHENTIK_ENABLED=false` en `backend/.env`. Sin SSO la app es de acceso libre y no muestra ningún dato de usuario.
- **Añadir un simulador de hardware**: `backend/app/simulator/` (un fichero por placa: `microbit_sim.py`, `nezha_sim.py`, `mbot_sim.py`, `makey_makey_sim.py`) y su vista en `frontend/src/components/`.
- **Cambiar la apariencia**: los colores y tipografías son variables CSS del sistema Lámina (`frontend/public/vendor/lamina-v1.css`, `frontend/src/styles/edumind-theme.css`). Las tipografías se sirven desde `frontend/public/fuentes/`.
- **Compilar**: `cd frontend && npm ci && npm run build` deja el sitio en `frontend/dist/`; el backend arranca con `uvicorn app.main:app` desde `backend/`.

### Hecho con IA

Este recurso se ha desarrollado con *vibe coding* con asistencia de IA (Claude Code y ChatGPT), siguiendo la [política de IA de EDUmind](https://edumind.es/es/legal/ia). Lo que ha comprobado el autor:

- Las 60 pruebas automáticas del backend (API, simulador, guardarraíles del tutor, generación del .hex y SSO) y las 7 de extremo a extremo con Playwright pasan en la integración continua de cada PR.
- Las licencias del material ajeno (tipografías, firmware, bibliotecas) están revisadas y listadas en [CREDITS.md](CREDITS.md).
- Los textos que ve el alumnado (plantillas, explicaciones, instrucciones de carga en el hardware) están revisados; las exportaciones a MakeCode y Scratch siguen marcadas como experimentales porque no se han probado en esos editores.
- La versión compilada se ha abierto en Chromium (Playwright) para la auditoría automática de accesibilidad con axe-core (contraste y nombres accesibles). El envío por USB usa WebUSB y la propia app avisa de que necesita Chrome o Edge (`frontend/src/lib/microbit.ts`).

Además, en tiempo de ejecución la app usa un modelo de IA que corre en su mismo servidor (Ollama) como tutor: es la función central, y está descrita en la página «Pedagogía» de la propia app.

Este repositorio es una *release saneada* para revisión y auditoría: no incluye secretos, configuración de despliegue ni datos de aula. Ver [OPEN_SOURCE_RELEASE.md](OPEN_SOURCE_RELEASE.md).

</details>
