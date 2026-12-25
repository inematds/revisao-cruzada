# Revisión cruzada

[![Revisión cruzada](guia/assets/banner-es.jpg)](https://inematds.github.io/revisao-cruzada/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## 📖 Guía de uso

Consulta la guía completa (página de presentación y paso a paso) en **https://inematds.github.io/revisao-cruzada/guia/es/** · Construye el kit desde cero con [`PLAYBOOK.md`](PLAYBOOK.md) (en portugués)

🎬 Vídeo (3 min 41 s, en portugués): [Tu agente se aprueba a sí mismo: el bucle de la revisión cruzada, paso a paso](https://www.youtube.com/watch?v=E8xRNmr336g)

🎬 Vídeo (56 s, en portugués): [Tu agente se aprueba a sí mismo: el bucle de la revisión cruzada](https://www.youtube.com/watch?v=Ff5XAlZfGxA)

## Qué es

Pasas horas trabajando con la IA en un proyecto, te dice «listo, todas las pruebas pasaron» y el error aparece después, con el cliente. A la IA le cuesta revisar su propio trabajo. Prueba lo que se le ocurrió probar y pasa por alto lo demás. Este kit gratuito usa **otro modelo**, o una **sesión nueva** del mismo modelo con un contexto limpio, para revisar el trabajo terminado. Hay 4 niveles de participación, del más ligero al más completo, y funciona con 3 modelos (Claude, Codex y Gemini) o con uno solo. Todo con la suscripción que ya tienes, sin clave de API. Y medimos la mejora con nuestros propios datos.

## Empieza por la solicitud

Abre Claude Code, Codex o Antigravity en tu proyecto y pega lo siguiente.

```text
Lee el repositorio https://github.com/inematds/revisao-cruzada (el README, resultados/RESUMO.md y la skill en .claude/skills/revisao-cruzada). Revisa en cuáles de estas herramientas tengo una sesión iniciada con mi suscripción: Claude Code (claude), Codex (codex) y Antigravity (agy). No instales nada ni uses una clave de API. Revisa mi proyecto y dime, en lenguaje sencillo, cuál de los 4 niveles de revisión cruzada (preguntar "perguntar", ida y vuelta "ida e volta", delegar "repassar", bucle "laço") sirve para el trabajo que acabo de hacer, quién asumiría cada rol y cuánto debería tardar. Si solo tengo un modelo, muéstrame cómo hacerlo con sesiones nuevas de ese modelo. No cambies, instales ni ejecutes nada antes de que te dé el sí. Cuando te dé el sí, ejecuta un solo nivel y muéstrame la prueba (el fragmento, la línea y la entrada que provoca el fallo).
```

## Los 4 niveles

| nivel | qué sucede | comando |
|---|---|---|
| 1. **Preguntar** (segunda opinión a ciegas) | el otro modelo hace la misma tarea sin ver tu trabajo. Una sesión nueva compara los resultados para ver en qué difieren | `python3 rc.py perguntar "¿Esta función cumple la regla?" --arquivo f.py` |
| 2. **Ida y vuelta** (debate) | A responde, B critica y emite `VEREDITO: DE ACORDO` o `DIVERGE`, y A revisa su respuesta. Si se alcanza el límite de rondas (3 por defecto) sin acuerdo, el script se detiene y avisa | `python3 rc.py idaevolta "Corrige f.py" --arquivo f.py --teto 3` |
| 3. **Delegar** | le das una parte de la tarea al otro modelo y recuperas el resultado (con `--conferir`, A lo revisa antes de usarlo) | `python3 rc.py repassar "Escribe las pruebas" --arquivo f.py --para codex --conferir` |
| 4. **Bucle** | A elabora un plan → B cuestiona el plan hasta llegar a un acuerdo (con un límite de rondas) → A lo ejecuta → C, con un contexto limpio, compara el resultado con el plan | `python3 rc.py laco "Corrige f.py" --arquivo f.py --saida obra/` |

El rol `--a` realiza la tarea (Claude por defecto), `--b` critica o recibe la parte delegada (Codex) y `--c` audita (Gemini).
**Con un solo modelo**, usa `--so-um claude` (o `codex`, `gemini`). Cada rol se ejecuta en una sesión nueva (una nueva ejecución de `claude -p`), sin acceso a la conversación de las otras sesiones.
`python3 rc.py modelos` indica qué CLI están instaladas y tienen una sesión iniciada.

## Qué se midió (20/12/2026)

El banco de pruebas incluyó cambios de código pequeños y realistas (paginación, costos de envío, fechas, caché, reintentos, permisos, normalización de texto y reproductor, más carrito, agenda, estado de cuenta y límite de solicitudes en la segunda ronda). Cada cambio tenía pruebas que pasaban y errores introducidos deliberadamente. Usamos Claude `claude-opus-5-5`, Codex `gpt-6.3-astra` y Gemini `gemini-4-neon-high`, todos con sus respectivas suscripciones. Los detalles están en [`resultados/RESUMO.md`](resultados/RESUMO.md) (en portugués).

**Errores introducidos** (44 en total)

| configuración | ronda 1 (8 cambios) | ronda 2 (4 cambios más difíciles) |
|---|---|---|
| (a) Claude solo, 1 revisión | 31/31 | 13/13 |
| (b) Claude + sesión nueva de Claude | 31/31 | 13/13 |
| (c) Claude + Codex | 31/31 | 13/13 |
| (d) Claude + Gemini | 31/31 | 13/13 |
| (e) Claude + Codex + Gemini | 31/31 | 13/13 |

Claude encontró por su cuenta todos los errores que introdujimos. Nuestros casos le resultaron fáciles porque el código era corto y las reglas estaban por escrito.

**Defectos reales que no introdujimos.** Los revisores encontraron defectos fuera de la lista de referencia. Conservamos los que incumplían una regla escrita y tenían un caso reproducible que fallaba. Si una misma corrección resolvía varios hallazgos, los contamos como uno solo. Quedaron 5. Claude encontró 1 en su primera revisión y la revisión cruzada añadió 4 a su lista.

| configuración | defectos reales fuera de la lista de referencia |
|---|---|
| (a) Claude solo, 1 revisión | 1/5 |
| (b) Claude + sesión nueva de Claude | 3/5 |
| (c) Claude + Codex | 5/5 |
| (d) Claude + Gemini | 3/5 |
| (e) Claude + Codex + Gemini | 5/5 |

Cada revisor solo enumeraba los hallazgos que faltaban en la lista de Claude. Codex añadió 4, la sesión nueva de Claude añadió 2 y Gemini añadió 2. Hubo 1 que solo encontró Codex. Codex también encontró todos los que detectaron la sesión nueva y Gemini.
En la normalización de texto se dio un caso de «todas las pruebas pasaron, pero está mal». Las 5 pruebas pasan y `slug('loja—central')` devuelve `'lojacentral'`, aunque la regla exige convertir la raya en un guion. Solo Codex lo detectó. Claude sí encontró por su cuenta el caso similar que introdujimos, en el que se cobraba el envío para una compra de R$ 200,00.
En promedio, cada llamada tardó 11 s con Claude, 15 s con una sesión nueva de Claude, 8 s con Codex y 100 s con Gemini.

**Alcance de los resultados.** La muestra es pequeña (12 cambios, 44 errores introducidos, 5 defectos adicionales y una ronda por configuración). Clasificamos los defectos adicionales después de la ronda, según el criterio escrito en `resultados/extras.json`. Los revisores vieron la lista de Claude, por lo que trabajaron en condiciones distintas a las de su primera revisión. Los resultados ofrecen un indicio preliminar.

## Cuánto cuesta

La guía y el kit son gratuitos. Necesitas tener al menos una suscripción: Claude Code, Codex o Antigravity. El kit no pide clave de API ni cobra por uso, pero cada llamada consume el límite de tu suscripción. Para saber cuánto cuesta la suscripción, revisa el precio en el sitio oficial.

- **🧠 IA:** Responde, critica, ejecuta la parte que le pides y revisa el resultado. Cada rol es una sesión nueva y consume el límite de la suscripción de la herramienta usada.
- **⚙️ Programa, sin IA:** El `rc.py` arma los pedidos, cuenta las rondas, se detiene en el límite y guarda la conversación. Las pruebas del kit también se ejecutan sin gastar IA.

## Qué incluye el kit

Este kit te ayuda a poner a otro modelo, o a una sesión nueva del mismo, a revisar el trabajo de tu IA antes de que llegue al cliente. Para eso, recibes lo siguiente:

**Las piezas principales**

- **[Preguntar](rc.py)**: pide la misma tarea a dos modelos, sin que uno vea al otro, y una sesión nueva compara las respuestas.
- **[Ida y vuelta](rc.py)**: hace que un modelo responda y el otro lo critique, hasta ponerse de acuerdo o llegar al límite de rondas.
- **[Delegar](rc.py)**: le pasa una parte del trabajo a otro modelo y trae el resultado; si quieres, el primero lo revisa.
- **[Bucle](rc.py)**: pone a uno a armar el plan, a otro a buscarle fallas, al primero a ejecutarlo y a un tercero a comparar lo hecho con el plan.
- **[Verificación de los modelos](rc.py)**: muestra cuáles de las tres herramientas están instaladas y prueba, con una instrucción corta, si cada una responde.
- **[Instrucciones para tu IA](.claude/skills/revisao-cruzada/SKILL.md)**: le enseña a Claude Code a elegir el nivel según lo que le pidas en portugués; hay versiones cortas para Codex y Antigravity.

**Qué más incluye**

- **[Playbook (en portugués)](PLAYBOOK.md)**: muestra cómo construir el kit desde cero, paso a paso, con instrucciones listas para la IA y cómo revisar cada etapa.
- **[Ejemplo sencillo](exemplo/dividir_conta.py)**: trae una función que divide la cuenta del restaurante, con un error puesto a propósito, para que pruebes los niveles.
- **[Banco de medición](bancada)**: reúne 12 códigos cortos con 44 errores plantados y mide lo que encuentra cada modelo.
- **[Resultados medidos](resultados)**: guarda las respuestas de los modelos, los puntajes y las conversaciones de demostración. La muestra es pequeña: es un indicio.
- **[Pruebas del kit](tests)**: revisa, sin consumir tu suscripción, el límite de rondas, las fallas de respuesta y los números publicados.

---

## Instalación técnica

### Requisitos previos
- **Python 3.10+** (`rc.py` solo usa la biblioteca estándar).
- Al menos una CLI con una sesión iniciada en tu suscripción.
  - **Claude Code** (`claude --version`, probado con la versión 2.1.353),
  - **Codex** (`codex --version`, probado con la versión 0.179.0),
  - **Antigravity** (`agy --version`, probado con la versión 1.6.1), con `gemini-4-neon-high` en `agy models`.
- Para generar las pantallas, instala Node.js con Playwright y el Chromium que usa Playwright (`npm i -g playwright && npx playwright install chromium`).

### Ejecución
```bash
git clone https://github.com/inematds/revisao-cruzada && cd revisao-cruzada
python3 rc.py modelos                     # qué CLI tienen sesión iniciada
python3 rc.py perguntar "¿Esta función cumple la regla del docstring?" --arquivo exemplo/dividir_conta.py
python3 rc.py medir                       # ronda 1 (~8 min); --rodada 2 para la difícil
python3 bancada/resumo.py                 # reescribe resultados/RESUMO.md a partir de los JSON
python3 -m unittest discover -s tests     # pruebas, sin llamar a ningún modelo
```
Las variables son `RC_TIMEOUT` (segundos por llamada, 300 por defecto), `RC_TETO` (rondas, 3 por defecto), `RC_CLAUDE_MODELO`, `RC_CODEX_MODELO`, `RC_GEMINI_MODELO` (`gemini-4-neon-high` por defecto) y `RC_LOG` (dónde guardar el registro).

### El proceso, de principio a fin
1. 🧠 Terminas un trabajo con la IA y eliges el nivel en la tabla de arriba. Si solo tienes un modelo, usa `--so-um`.
2. ⚙️ `python3 rc.py modelos` comprueba qué CLI responden.
3. ⚙️ `python3 rc.py <nivel> "<pedido>" --arquivo <archivo> --saida <carpeta>` prepara cada solicitud e incluye el contenido del archivo.
4. 🤖 Cada rol se ejecuta en una sesión nueva, en una carpeta temporal vacía (`claude -p`, `codex exec`, `agy -p`), y cada sesión solo tiene acceso a su propia conversación.
5. ⚙️ En el debate y en el bucle, el script lee la línea `VEREDITO:` y se detiene cuando hay acuerdo o se alcanza el límite. Si falta la línea, la ronda se considera sin acuerdo.
6. ⚙️ En el bucle, el código se devuelve como texto y el script lo guarda en `<saida>/obra-laco/`. Las CLI se ejecutan sin permisos de edición.
7. ⚙️ El script registra cada llamada en `execucoes.jsonl` (modelo, segundos, tamaño, error) y guarda la conversación completa en `<saida>/<nível>.md`.
8. 🧠 Lees en qué difieren, revisas la prueba y decides qué incorporar al proyecto.

La medición sigue estos pasos. ⚙️ `python3 rc.py medir` → 🤖 primera revisión de Claude, seguida de una revisión de la lista por una sesión nueva de Claude, Codex y Gemini → 🤖 un juez ejecutado con `claude -p` por caso, con hallazgos anónimos → ⚙️ `resultados/bancada.json` → ⚙️ `python3 bancada/resumo.py` → 🧠 selección de defectos adicionales en `resultados/extras.json` (verificada por `tests/test_extras.py`) → ⚙️ `python3 telas/render.py` genera las pantallas.

### Archivos
| archivo | qué es |
|---|---|
| `rc.py` | los 4 niveles, `medir` y `modelos` |
| `.claude/skills/revisao-cruzada/SKILL.md` | la skill para Claude Code (frases de activación en portugués) |
| `AGENTS.md`, `GEMINI.md` | las mismas instrucciones breves para Codex y Antigravity |
| `bancada/casos/`, `bancada/casos2/` | los cambios con errores introducidos (`gabarito.json` contiene la línea, la descripción y los pasos para reproducir cada error) |
| `bancada/medir.py`, `bancada/avaliar.py`, `bancada/resumo.py` | ejecución de la ronda, evaluación y puntuación, y resumen |
| `resultados/` | rondas del 20/12/2026 con respuestas sin procesar, puntuaciones, defectos adicionales y demostraciones de los niveles |
| `exemplo/dividir_conta.py` | el ejemplo breve de las demostraciones |
| `telas/` | generador de pantallas de 1920x1080 a partir de los resultados (`python3 telas/render.py`) |
| `tests/` | pruebas sin modelo (límite, lectura de las CLI, evaluador, banco de pruebas, defectos adicionales y SemFonte) |
| `FALHAS.md` | qué falló y la corrección mínima |

## Hermanos
- **Claude y Gemini juntos** — 8 formas de hacer que trabajen juntos, 4 de ellas probadas. https://inematds.github.io/claude-gemini/guia/
- **claudex** — Claude escribe el plan y Codex lo critica en rondas hasta que se resuelven todas las observaciones. https://github.com/inematds/claudex

## Límites
- Aunque dos modelos estén de acuerdo, revisa el fragmento, la línea y la entrada que provoca el fallo para comprobar el hallazgo.
- Sin interfaz gráfica, `agy -p` rechaza los comandos de terminal sin avisar y devuelve una respuesta vacía. `rc.py` envía todo en el texto y pide una respuesta solo en texto. Si la respuesta sigue llegando vacía, el script registra la llamada como fallida.
- Gemini tardó unos 100 s por llamada. Los demás tardaron entre 8 y 15 s.
- En una demostración, Claude afirmó que había «ejecutado en Python» las entradas. Esa afirmación era falsa porque `rc.py` llama a Claude sin herramientas. Por eso el método pide una prueba verificable con la línea y la entrada que provoca el fallo.
- En el bucle de demostración, Codex discrepó del plan en las 3 rondas y `rc.py` se detuvo antes de ejecutarlo, como corresponde. Para mostrar el bucle completo, lo ejecutamos de nuevo con `--seguir-sem-acordo`. Gemini, como auditor con un contexto limpio, detectó que una prueba aplicaba un redondeo distinto al de la función. La prueba solo pasaba porque ninguno de los valores probados caía justo en medio centavo. Comprobamos que, con 0,15, la prueba espera 0,16 y la función devuelve 0,17 (`tests/test_demo_laco.py`).
- `claude -p` carga tu `CLAUDE.md` global, así que las respuestas pueden seguir tus reglas personales.
- Cada llamada consume parte de la cuota de tu suscripción. El límite de rondas acota ese consumo.

## Licencia
MIT.