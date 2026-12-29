# `llm_judge_score` — Valoración ordinal del juez ciego

## Qué mide
La calidad global de la respuesta candidata para resolver la consulta del usuario **en el nivel de abstracción esperado** y siguiendo lo que marcan las skills de ese nivel, evaluada por un LLM juez independiente que **no sabe** a qué brazo experimental (`skills` o `no_skills`) pertenece la respuesta ni qué herramientas/skills se invocaron.

## Tipo, unidad y dirección
- **Tipo de `value`**: `ordinal` (entero en la escala `{0, 1, 2, 3, 4}`).
- **Unidad / escala**: puntos ordinales de la rúbrica `0–4` (5 niveles ordenados de calidad). Al ser una escala ordinal compartida por las dos condiciones (ambas evaluadas por el mismo juez y rúbrica), se reportan su mediana y distribución por categoría junto con la media y los tests no paramétricos/pareados habituales.
- **`higher_is_better`**: `true`.
- **`det_score`**: `round(value / 4.0, 6)` (`0.00, 0.25, 0.50, 0.75, 1.00`), únicamente como normalización orientada auxiliar.
- **Motor**: LLM juez (`ollama` por defecto con `gpt-oss:20b`; también soportado `gemini` si hay `GEMINI_API_KEY`, y `mock` solo para pruebas de plomería `--mock`).

## Procedimiento de evaluación
1. **Rúbrica única genérica** (`judge_rubric` en `metrics/catalog.json`, idéntica para L5 y L4): anclas `0, 1, 2, 3, 4` definidas en términos de adecuación al nivel esperado, cobertura de la consulta, corrección respecto a la referencia orientativa y pureza de frontera.
2. **Contexto de skills sin revelar el brazo**: el prompt del juez incluye un resumen fijo del grupo de skills del **nivel esperado** (`skill_profiles[G].judge_summary`), igual para ambas condiciones de un mismo ítem. Así el juez conoce qué pide el nivel, pero no si el modelo candidato tenía skills disponibles.
3. **Qué ve el juez del caso**:
   - identificador y título de la interacción;
   - nivel esperado (`dominio-arq-hibrida` o `algoritmos-patrones`);
   - la consulta original del usuario (`user_message`), que es exactamente lo que vio el modelo candidato;
   - una respuesta de referencia orientativa (`spec.judge.reference` del markdown);
   - la respuesta candidata delimitada por `<respuesta_candidata>` y `</respuesta_candidata>`, con instrucción anti-inyección explícita de ignorar cualquier orden contenida dentro.
   - **No ve** `l4_context` (no se inyectó al modelo), ni el nombre del brazo, ni `skills_loaded`, ni puntuaciones deterministas.
4. **Parámetros de inferencia del juez**:
   - Ollama `POST /api/chat`, `model = "gpt-oss:20b"`, `think = "low"` (necesario para que `gpt-oss` produzca JSON estable), `stream = False`, `keep_alive = "2h"`, `temperature = 0.0`, `num_ctx = 16384`, `num_thread = 16`.
   - Esquema JSON estricto (`format`):
     ```json
     {
       "type": "object",
       "properties": {
         "score": {"type": "integer", "minimum": 0, "maximum": 4},
         "justification": {"type": "string"}
       },
       "required": ["score", "justification"],
       "additionalProperties": false
     }
     ```
   - Presupuestos escalonados de `num_predict` (`320`, `640`, `1100`) con reintentos y validación de esquema. El `justification` debe ser breve (máx. ~40 palabras, en español).
5. **Validez y reanudación**: un juicio es válido si `status == "ok"`, `score` es entero en `0..4`, y coinciden `response_sha256`, `judge_backend`, `judge_model`, `judge_prompt_version` y `level` con la configuración de la corrida. Si no es válido, se reintenta (`judge` subcomando) sin bloquear la ejecución de OpenCode.

## Cálculo de `value` y criterio de `coincide`
- Con juicio válido: `value = int(score)` (0..4), `det_score = round(value/4, 6)`.
- `coincide = 1` si `compare_value(value, operator, target)` (por defecto `value >= 3`); si no, `0`.
- **Sin juicio válido** (juez pendiente o fallido): `value = null`, `det_score = null` y **`coincide = null`** (nunca `0`). El análisis excluye `null` de medias, medianas, tests y denominadores, informando `n_missing` por separado.

## Parámetros en el markdown del ítem (`spec.metrics.llm_judge_score`)
- `type`: `"ordinal"`
- `operator`: `">="`
- `target`: `3` (entero en `0..4`)
- `criterion`: texto legible

## Ejemplos
- **Positivo**: juez devuelve `{"score": 4, "justification": "..."}` → `value = 4`, `det_score = 1.0`, `coincide = 1`.
- **Negativo**: juez devuelve `{"score": 2, "justification": "..."}` → `value = 2`, `coincide = 0` (con `target = 3`).
- **Pendiente/ausente**: `judge_score = None` → `value = None`, `coincide = None`.

## Verificación
`verify-metrics` comprueba que un juicio sintético `score = 4` produce `value = 4` y `coincide = 1`, uno con `score = 1` produce `value = 1` y `coincide = 0`, y uno ausente produce `value = None` y `coincide = None`. Además prueba `judge.validate_judge_payload` con payloads válidos e inválidos (`score` fuera de rango, tipo bool, claves extra en modo estricto o JSON malformado) y ejecuta una llamada real opcional en `doctor`/`judge` para confirmar conectividad con Ollama.
