# `user_query_coverage` — Cobertura de requisitos de la consulta de usuario

## Qué mide
En qué proporción la respuesta trata los **5 focos concretos de la pregunta del usuario** (`R1`…`R5`) tal como están definidos en el markdown de esa interacción (`spec.requirements`). Como las preguntas de L5 y L4 son distintas y autocontenidas, cada markdown fija sus propios 5 requisitos `R1..R5` (con su descripción legible y sus patrones CNF), pero la **métrica y su fórmula son exactamente las mismas** en todos los niveles.

## Tipo, unidad y dirección
- **Tipo de `value`**: `numerica`.
- **Unidad / escala**: fracción de requisitos cubiertos en `[0, 1]` (`0.0, 0.2, 0.4, 0.6, 0.8, 1.0` cuando hay 5 requisitos).
- **`higher_is_better`**: `true`.
- **`det_score`**: igual a `value`.
- **Motor**: determinista (`util.groups_match`).

## Cálculo de `value`
1. Se toman `spec.requirements` del markdown, que deben ser exactamente 5 entradas con `id` `R1, R2, R3, R4, R5`.
2. Para cada requisito `r`, `hit_r = 1` si `util.groups_match(response_text, r["groups"])` es `True` y `0` en caso contrario. La función `groups_match` interpreta `groups` como **CNF**: lista de grupos que deben cumplirse todos (AND); dentro de cada grupo basta con que case una de las expresiones regulares alternativas (OR), aplicadas sobre texto en minúsculas y sin tildes.
3. `value = round((sum(hit_r) / len(requirements)), 6)` (con 5 requisitos equivale a `hits / 5`). `det_score = value`.
4. En `components` se guarda `per_requirement` (`{"R1": 0|1, ..., "R5": 0|1}`) y `hits` (`0..5`) para trazabilidad en el informe por iteración.

## Parámetros en el markdown del ítem (`spec.metrics.user_query_coverage`)
- `type`: `"numerica"`
- `operator`: `">="` (por defecto)
- `target`: `0.6` (fracción mínima en `[0, 1]`)
- `criterion`: texto legible (indica cuántos de los 5 focos deben estar cubiertos)
- Además, los 5 requisitos en sí viven en `spec.requirements` del mismo markdown (`id`, `text`, `groups`, `sample`).

## Criterio de `coincide`
`coincide = 1` si `compare_value(value, operator, target)` es verdadero (por defecto `value >= 0.6`, es decir, **al menos 3 de los 5** focos cubiertos); `0` en caso contrario. Nunca es `null`.

## Ejemplos
- **Positivo**: una respuesta cubre `R1, R2, R3, R5` (`hits = 4`, `value = 0.8`) con `target = 0.6` → `coincide = 1`.
- **Negativo**: una respuesta solo cubre `R1` (`hits = 1`, `value = 0.2`) con `target = 0.6` → `coincide = 0`.

## Verificación
`verify-metrics` construye textos que contienen exactamente `k` `sample` de `R1..Rk` (para `k = 0, 1, 3, 5`) y verifica que `value == k/5` y que `coincide` cambia exactamente en el umbral del markdown. Además `validate_items` exige que cada `sample` de requisito case con sus `groups` y que cada grupo OR aparezca en el `user_message` del ítem (para garantizar que los requisitos son realmente focos de la pregunta del usuario y no texto ajeno).
