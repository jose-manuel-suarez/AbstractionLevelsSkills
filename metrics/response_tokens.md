# `response_tokens` — Cantidad de tokens usados en la respuesta

## Qué mide
El coste en tokens de salida consumido por el modelo para generar su respuesta a la interacción de usuario. Permite comprobar si usar skills reduce o aumenta la longitud/coste de salida y si la respuesta se mantiene dentro del presupuesto de extensión definido en cada interacción.

## Tipo, unidad y dirección
- **Tipo de `value`**: `numerica` (valor entero expresado en la métrica numérica).
- **Unidad**: tokens de salida.
- **`higher_is_better`**: `false` (a calidad comparable, menos tokens es más eficiente). Por eso la métrica usa criterio de **presupuesto** (`between`) para `coincide` en vez de «cuantos más tokens mejor».
- **Motor**: determinista (lee los eventos reales de OpenCode).

## Cálculo de `value`
1. Fuente primaria: suma de `part.tokens.output` de los eventos `step_finish` del JSONL de OpenCode (`ans["tokens"]["output"]` en `answers/<task_id>.json`), que incluye los tokens de salida de los pasos del agente (incluidas las llamadas a herramientas `skill` si el proveedor las contabiliza como salida).
2. Fallback documentado: si `ans["tokens"]["output"]` no está disponible o es `<= 0` (por ejemplo en una respuesta sin telemetría de tokens), `value = round(len(cuerpo_sin_linea_NIVEL_INFERIDO.split()) * 1.35)` (excluyendo la línea de etiqueta `NIVEL_INFERIDO: ...`) y `tokens_estimated = true`.
3. `det_score` orientado a presupuesto en `[0, 1]`:
   - `1.0` si `min_tokens <= value <= max_tokens`;
   - `value / min_tokens` si `value < min_tokens` (`0.0` si `value == 0`);
   - `max_tokens / value` si `value > max_tokens`.

En `components` se guardan `tokens_output_raw`, `tokens_input`, `tokens_reasoning`, `tokens_total`, `tokens_estimated`, `word_count` y `[min_tokens, max_tokens]` para total transparencia.

## Parámetros en el markdown del ítem (`spec.metrics.response_tokens`)
- `type`: `"numerica"`
- `operator`: `"between"`
- `min_tokens`: entero positivo (por defecto `750`)
- `max_tokens`: entero mayor o igual que `min_tokens` (por defecto `2100`)
- `criterion`: texto legible con el presupuesto

Estos límites son coherentes con la extensión orientativa del prompt (`700–1100` palabras en español ≈ `950–1700` tokens de texto visible, con margen para tokens adicionales de pasos intermedios).

## Criterio de `coincide`
Con `operator = "between"`, `coincide = 1` si `min_tokens <= value <= max_tokens` (ambos inclusive); en caso contrario `coincide = 0`. Nunca es `null` cuando la iteración produjo respuesta válida.

## Ejemplos
- **Positivo**: `tokens.output = 1420` y presupuesto `[750, 2100]` → `value = 1420`, `det_score = 1.0`, `coincide = 1`.
- **Negativo (respuesta excesivamente corta)**: `tokens.output = 380` con presupuesto `[750, 2100]` → `value = 380`, `coincide = 0`.
- **Negativo (respuesta excesivamente larga)**: `tokens.output = 3200` con presupuesto `[750, 2100]` → `value = 3200`, `coincide = 0`.

## Verificación
`verify-metrics` comprueba un valor dentro del intervalo (`coincide = 1`), uno por debajo y otro por encima (`coincide = 0`), y que el fallback por palabras marca `tokens_estimated = true`.
