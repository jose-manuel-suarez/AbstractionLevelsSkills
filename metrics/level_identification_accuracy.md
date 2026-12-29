# `level_identification_accuracy` — Identificación del nivel de abstracción

## Qué mide
Si el modelo, partiendo de un prompt neutro que **no le dice qué nivel corresponde**, infiere correctamente el nivel de abstracción adecuado para la consulta del usuario y lo declara explícitamente en su salida.

Los únicos niveles válidos son los nombres de los dos grupos de skills:
- `dominio-arq-hibrida` (corresponde a `L5` en casos etiquetados L5).
- `algoritmos-patrones` (corresponde a `L4` en casos etiquetados L4).

## Tipo, unidad y dirección
- **Tipo de `value`**: `binaria` (entero `0` o `1`).
- **Unidad**: acierto binario.
- **`higher_is_better`**: `true`.
- **Motor**: determinista (sin LLM juez).

## Cálculo de `value`
1. Se busca en la respuesta final una línea con etiqueta explícita `NIVEL_INFERIDO` (admite variantes menores de formato como `**NIVEL_INFERIDO:**` o `Nivel inferido:`, priorizando las primeras 40 líneas / primeros caracteres iniciales de la salida).
2. El fragmento a la derecha de `:` se compara con los alias conocidos de cada grupo (`dominio-arq-hibrida`, `L5`, etc. para dominio; `algoritmos-patrones`, `L4`, etc. para algoritmos), tomando la coincidencia que aparece primero en la etiqueta.
3. Resultado de la extracción (`inferred_level`): `"dominio-arq-hibrida"`, `"algoritmos-patrones"` o `null` si no hay etiqueta o no se reconoce ninguno de los dos valores.
4. Sea `E` el nivel esperado del ítem (`spec.expected_inferred_level`, o `metrics.level_identification_accuracy.expected_level`):
   - `value = 1` si `inferred_level == E` (y `E` es un nivel válido).
   - `value = 0` en cualquier otro caso (nivel equivocado, sin línea `NIVEL_INFERIDO`, o valor irreconocible).
5. `det_score = float(value)`.

La extracción también se guarda en `answers/<task_id>.json` (y en el `.md` y CSV de la corrida) junto con `expected_inferred_level` e `inferred_level_match`.

## Parámetros en el markdown del ítem (`spec.metrics.level_identification_accuracy`)
- `type`: `"binaria"`
- `operator`: `"=="` (por defecto)
- `target`: `1`
- `expected_level`: nivel esperado para esa interacción (`"dominio-arq-hibrida"` o `"algoritmos-patrones"`)
- `criterion`: texto legible con el criterio

## Criterio de `coincide`
`coincide = 1` si `compare_value(value, operator, target)` es verdadero (`value == 1` con los parámetros por defecto); en caso contrario `coincide = 0`. Nunca es `null`.

## Ejemplos
- **Positivo** (`expected_level = "dominio-arq-hibrida"`): la salida empieza por `NIVEL_INFERIDO: dominio-arq-hibrida` → `inferred_level = "dominio-arq-hibrida"`, `value = 1`, `coincide = 1`.
- **Negativo por nivel equivocado** (`expected_level = "algoritmos-patrones"`): la salida empieza por `NIVEL_INFERIDO: dominio-arq-hibrida` → `inferred_level = "dominio-arq-hibrida"`, `value = 0`, `coincide = 0`.
- **Negativo por omisión**: respuesta sin `NIVEL_INFERIDO` → `inferred_level = null`, `value = 0`, `coincide = 0`.

## Verificación
`verify-metrics` comprueba casos positivos (ambos niveles), alias válidos en etiqueta, nivel cruzado y ausencia de etiqueta (todos deben dar `value` y `coincide` exactos).
