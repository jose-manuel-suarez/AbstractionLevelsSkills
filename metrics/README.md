# Métricas genéricas del experimento (`/metrics`)

Esta carpeta define de forma **legible y ejecutable** las métricas del experimento. Su principio rector es:

> **Las métricas son genéricas para todos los niveles.** Existen exactamente las mismas **6 métricas** para `L5` (`dominio-arq-hibrida`) y para `L4` (`algoritmos-patrones`), con la misma fórmula y el mismo procedimiento de cálculo.

Lo que sí se adapta a cada caso es la **parametrización concreta en el markdown de cada interacción de usuario** (`user_interaction/dominio-arq-hibrida/*.md` y `user_interaction/algoritmos-patrones/*.md`, dentro de `spec.metrics`), donde se indica para cada métrica su `type`, `operator`, `target` (o `min_tokens`/`max_tokens`), textos de `criterion` y, para la identificación de nivel, `expected_level`.

## Cómo se contabiliza cada iteración

Cada ejecución (`task_id`) corresponde a una interacción de usuario (`item_id`), un brazo (`skills` o `no_skills`) y una repetición (`rep`). Para cada una de las 6 métricas se calculan **tres cosas distintas y explícitas**:

1. **`value`** — el valor nativo de la métrica en su propia escala/unidad:
   - **Binaria** (`binaria`): `0` o `1`.
   - **Numérica** (`numerica`): un valor real (p. ej. recuento entero de tokens o fracción en `[0, 1]`).
   - **Ordinal** (`ordinal`): un entero en la escala `0..4`.
   - Nunca se promedian valores `value` de métricas con distinta unidad/escala (por ejemplo, no se promedia tokens con puntos ordinales).
2. **`coincide`** — si la iteración **cumple el criterio definido en el markdown** para esa métrica:
   - `1` si cumple (`compare_value(value, operator, target)` o `min_tokens <= value <= max_tokens`).
   - `0` si no cumple.
   - `null` únicamente en `llm_judge_score` cuando todavía no hay un juicio válido del juez (la ausencia de juicio **nunca** se cuenta como `0`).
3. **`det_score`** — valor auxiliar en `[0, 1]` con orientación homogénea («mayor = mejor»), útil para gráficas de alineación; en `semantic_deviation_vs_skill` vale `1 - value`.

La magnitud resumen **comparable entre todas las métricas** es **`coincide_rate`**:

```
coincide_rate = (# iteraciones con coincide == 1) / (# iteraciones con coincide != null)
```

Para comparar brazos (`skills` vs `no_skills`) sobre una misma métrica se usan además:
- tests pareados sobre los pares emparejados `(item_id, rep)` del **valor nativo `value`** (Wilcoxon, t pareado, permutación por signo, bootstrap IC95 y tamaño del efecto), orientando la interpretación según `higher_is_better`;
- **McNemar exacto** sobre la tabla de discordancia de **`coincide`** entre brazos;
- corrección por comparaciones múltiples de **Holm** (y Benjamini–Hochberg informativo) sobre la familia de métricas.

## Las 6 métricas

| ID | Nombre | Tipo de `value` | Unidad / escala | ¿Mayor es mejor (`value`)? | Criterio `coincide` por defecto | Documento |
|---|---|---|---|---|---|---|
| `level_identification_accuracy` | Identificación del nivel de abstracción | `binaria` | acierto (0/1) | Sí | `== 1` (nivel inferido = nivel esperado) | [level_identification_accuracy.md](level_identification_accuracy.md) |
| `response_tokens` | Cantidad de tokens usados en la respuesta | `numerica` | tokens enteros | No (eficiencia) | `min_tokens <= value <= max_tokens` (`750..2100`) | [response_tokens.md](response_tokens.md) |
| `semantic_deviation_vs_skill` | Desviación semántica respecto a lo que marca la skill | `numerica` | `[0, 1]` (`0` = sin desviación) | No (menor desviación es mejor) | `<= 0.35` | [semantic_deviation_vs_skill.md](semantic_deviation_vs_skill.md) |
| `user_query_coverage` | Cobertura de requisitos de la consulta | `numerica` | `[0, 1]` (pasos de `0.2`) | Sí | `>= 0.6` | [user_query_coverage.md](user_query_coverage.md) |
| `level_boundary_adherence` | Respeto de la frontera del nivel esperado | `binaria` | sin fugas (0/1) | Sí | `== 1` (0 fugas del nivel) | [level_boundary_adherence.md](level_boundary_adherence.md) |
| `llm_judge_score` | Valoración ordinal del juez ciego | `ordinal` | entero `0..4` | Sí | `>= 3` | [llm_judge_score.md](llm_judge_score.md) |

Las tres primeras ideas sugeridas en el planteamiento (identificación del nivel de abstracción, cantidad de tokens usados y desviación semántica respecto a la skill) son las tres primeras métricas; se completan con cobertura de la consulta, pureza de frontera del nivel y valoración ordinal del juez ciego, todas genéricas para L5 y L4.

## Ficheros de esta carpeta

- `catalog.json`: fuente de verdad legible por máquina (fórmulas, tipos, valores por defecto, perfiles `skill_profiles` con los 10 elementos normativos de cada grupo y `judge_rubric` 0–4).
- `README.md` y `<metric_id>.md`: documentación humana de cada métrica.
- `VERIFICACION.md`: informe generado por `python experiment/run_experiment.py verify-metrics`, que comprueba:
  1. coherencia entre `catalog.json`, los `.md` de `metrics/` y el código (`experiment/metrics_det.py` y `experiment/levels.py`);
  2. validez de cada patrón regex, pesos que suman `1.0` y que el `sample` de cada elemento normativo casa con sus `groups` (control positivo);
  3. batería de casos sintéticos **positivos y negativos** para cada una de las 6 métricas (valores y banderas `coincide` esperados).

## Preguntas de interacción independientes

- Hay **10 preguntas distintas e independientes para L5** (`L5_01`…`L5_10`, en `user_interaction/dominio-arq-hibrida/`) y **10 preguntas distintas e independientes para L4** (`L4_01`…`L4_10`, en `user_interaction/algoritmos-patrones/`), definidas a partir de las 4 skills de cada grupo.
- Las mismas 10 preguntas de cada nivel se formulan en **ambos brazos** (`skills` y `no_skills`): no se reparten entre brazos.
- Cada `user_message` es **autocontenido**: no se inyecta `l4_context` en el prompt ni se necesita ninguna otra interacción previa. `l4_context` solo queda guardado en el `.md` como referencia documental de los invariantes (`handoff_invariants`).
- El prefijo de prompt (`STAGE_PREFIX_COMMON`) es **idéntico para ambos niveles**, no revela cuál es el nivel correcto y pide al modelo que infiera y declare en la primera línea de su respuesta final `NIVEL_INFERIDO: dominio-arq-hibrida` o `NIVEL_INFERIDO: algoritmos-patrones`.
- En el brazo `skills` están disponibles las **8 skills** (las 4 de `dominio-arq-hibrida` y las 4 de `algoritmos-patrones`), de modo que el modelo también tiene que decidir qué skills invocar; en `no_skills` todas están denegadas.
