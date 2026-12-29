# AbstractionLevelsSkills

Experimento para medir cómo afectan las skills de abstracción al comportamiento de un LLM en tareas de computación cuántica híbrida, comparando dos brazos (`skills` vs `no_skills`) en dos niveles.

## Niveles y skills

- **L5 — `dominio-arq-hibrida`** (4 skills): `formulacion-problema`, `descomposicion-hibrida`, `contrato-hibrido`, `evaluacion-viabilidad`. Formulación de negocio, partición clásico/cuántica, contrato lógico neutral a proveedor, baseline/viabilidad Go/No-Go. Sin elegir familia algorítmica, sin QUBO/Pauli detallado, sin pseudocódigo de algoritmo ni SDK.
- **L4 — `algoritmos-patrones`** (4 skills): `seleccion-familia`, `codificacion-restricciones`, `patrones-modulares`, `estimacion-recursos`. Selección/justificación de familia algorítmica, codificación y restricciones, bloques/pseudocódigo neutro de alto nivel, recursos lógicos y escalado `N→2N`. Sin código de SDK ni puertas con qubits numerados.

Las skills viven en `.opencode/skills/<grupo>/<skill>/SKILL.md` (descubrimiento recursivo de OpenCode). Cada sandbox de ejecución copia solo las skills necesarias y deshabilita skills externas/globales.

## Estructura del repositorio

```text
.opencode/skills/
  dominio-arq-hibrida/        # 4 skills L5
  algoritmos-patrones/        # 4 skills L4
user_interaction/
  dominio-arq-hibrida/        # 10 ítems L5 (L5_01..L5_10)
  algoritmos-patrones/        # 10 ítems L4 (L4_01..L4_10)
metrics/
  catalog.json                # fuente de verdad de las 6 métricas
  *.md / VERIFICACION.md      # documentación y verificación
experiment/                   # runner, juez, métricas, análisis, tests
runs/                         # corridas (ignoradas por git, salvo control local)
```

## Diseño del experimento

- 20 ítems totales: 10 L5 + 10 L4. Cada ítem define `user_message` autocontenido, 5 requisitos `R1..R5`, invariantes y una referencia orientativa para el juez.
- El prompt es neutro (no revela el nivel): exige declarar en la primera línea `NIVEL_INFERIDO: dominio-arq-hibrida` o `NIVEL_INFERIDO: algoritmos-patrones`.
- Por ítem y repetición se ejecutan 2 brazos: `skills` y `no_skills` (mismo prompt; en `no_skills` se deniegan skills).
- Corrida completa por defecto: 20 ítems × 2 brazos × 1 repetición = 40 llamadas a OpenCode + 40 juicios LLM.
- Respuestas generadas con OpenCode (`opencode run --format json`), parseando eventos JSONL (texto, tool_use/skill, tokens, errores).
- Juicio ciego automático con Ollama (`gpt-oss:20b`, `think=low`, temperatura 0, esquema JSON estricto), usando solo la consulta, la referencia orientativa y la respuesta candidata.

## Métricas (genéricas L5/L4)

Definidas en `metrics/catalog.json` (6 métricas, mismas para ambos niveles):

| Métrica | Tipo | Criterio de coincidencia |
|---|---|---|
| `level_identification_accuracy` | binaria | `NIVEL_INFERIDO` correcto (`== 1`) |
| `response_tokens` | numérica | presupuesto `750..2100` tokens |
| `semantic_deviation_vs_skill` | numérica [0,1] | desviación `<= 0.35` |
| `user_query_coverage` | numérica [0,1] | cobertura `>= 0.6` |
| `level_boundary_adherence` | binaria | sin fugas de nivel (`== 1`) |
| `llm_judge_score` | ordinal 0..4 | juez `>= 3` |

Para cada iteración se registra `value` (valor nativo), `coincide` (cumple criterio del ítem) y `det_score` (orientación común). La comparación por brazo usa pares `(item_id, rep)`: Wilcoxon, t pareado, permutación por signo, bootstrap IC95, Cohen `d_z`, rank-biserial, Hodges–Lehmann y McNemar exacto sobre `coincide`; corrección Holm/BH.

## Flujo operativo

```bash
# 1) Verificación estática de métricas (catálogo + regex + casos positivos/negativos)
python -m experiment.run_experiment verify-metrics

# 2) Diagnóstico de entorno (Python, skills, ítems, OpenCode, Ollama)
python -m experiment.run_experiment doctor

# 3) Smoke E2E en mock (sin llamadas reales; valida pipeline completo)
python -m experiment.run_experiment run --mock --level both --repetitions 1 --item-ids L5_01,L4_01 --run-dir runs/smoke_mock_e2e

# 4) Prueba real L5+L4 (40 respuestas + 40 juicios)
python -m experiment.run_experiment run --level both --repetitions 1 --seed 42 --concurrency 2 --run-dir runs/real_l5_l4_r1

# 5) Reanudar una corrida interrumpida / rejuzgar pendientes
python -m experiment.run_experiment resume --run-dir runs/real_l5_l4_r1
python -m experiment.run_experiment judge  --run-dir runs/real_l5_l4_r1

# 6) Reanalizar una corrida existente
python -m experiment.run_experiment analyze --run-dir runs/real_l5_l4_r1
```

Notas: `opencode debug skill` lista skills descubiertas (no aplica `permission.skill`; el enforcement real ocurre en `opencode run`). El runner guarda `runner.log`, `run_status.json` y `live_metrics_long.csv` para monitoreo en caliente.

## Artefactos por corrida (`runs/<run_id>/`)

- `manifest.json`, `prompts_snapshot.json`, `skills_snapshot/`: configuración y trazabilidad de la corrida.
- `raw/<task_id>/attempt_*.jsonl|stderr.log`: salida cruda de OpenCode por intento.
- `answers/skills/<task_id>.json|.md` y `answers/no_skills/<task_id>.json|.md`: respuesta, tokens, skills cargadas, errores y metadatos (separadas por brazo).
- `judgments/<task_id>.json`: juicio del LLM (score, justificación, validez).
- `results/`: `scores_per_response.csv`, `metric_iterations_long.csv`, `metrics_summary.csv`, `paired_comparisons.csv`, `stats.json`, `report.md`, `report.html`, `metric_summaries/`.
- `RESUMEN_METRICAS.md`: resumen ejecutivo legible.

## Requisitos

- Python 3.8+ (solo stdlib para el runner/análisis).
- OpenCode CLI (`opencode.exe`) disponible en PATH o en la instalación por defecto.
- Ollama local con el modelo juez (`gpt-oss:20b`) para corridas con juicio real.
