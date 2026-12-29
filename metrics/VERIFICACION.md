# Verificación de métricas (`verify-metrics`)

- Fecha (UTC): `2026-12-29T20:20:18+00:00`
- Versión del catálogo: `2.0.0`
- Versión del motor determinista: `2.0.0`
- Resultado global: **OK** (167/167 checks superados, 0 fallidos)

## Resumen por bloque

| Bloque | Superados | Total | Estado |
|---|---:|---:|---|
| `catalog_consistency` | 121 | 121 | OK |
| `judge_payload_validation` | 14 | 14 | OK |
| `level_boundary_adherence` | 5 | 5 | OK |
| `level_identification_accuracy` | 5 | 5 | OK |
| `llm_judge_score` | 4 | 4 | OK |
| `response_tokens` | 4 | 4 | OK |
| `semantic_deviation_vs_skill` | 6 | 6 | OK |
| `user_query_coverage` | 8 | 8 | OK |

## Detalle de checks

| Bloque | Check | OK | Detalle |
|---|---|---|---|
| `catalog_consistency` | `catalog_ids_exact` | Sí | catalog ids ['level_identification_accuracy', 'response_tokens', 'semantic_deviation_vs_skill', 'user_query_coverage', 'level_boundary_adherence', 'llm_judge_score'] |
| `catalog_consistency` | `levels_generic_metrics` | Sí | ['level_identification_accuracy', 'response_tokens', 'semantic_deviation_vs_skill', 'user_query_coverage', 'level_boundary_adherence', 'llm_judge_score'] |
| `catalog_consistency` | `metrics_by_level_identical` | Sí |  |
| `catalog_consistency` | `metric_info_present_level_identification_accuracy` | Sí |  |
| `catalog_consistency` | `doc_file_exists_level_identification_accuracy` | Sí | C:\Users\PC\desarrollo\AbstractionLevelsSkills\metrics\level_identification_accuracy.md |
| `catalog_consistency` | `doc_file_mentions_id_level_identification_accuracy` | Sí | len=3127 |
| `catalog_consistency` | `metric_info_present_response_tokens` | Sí |  |
| `catalog_consistency` | `doc_file_exists_response_tokens` | Sí | C:\Users\PC\desarrollo\AbstractionLevelsSkills\metrics\response_tokens.md |
| `catalog_consistency` | `doc_file_mentions_id_response_tokens` | Sí | len=3143 |
| `catalog_consistency` | `metric_info_present_semantic_deviation_vs_skill` | Sí |  |
| `catalog_consistency` | `doc_file_exists_semantic_deviation_vs_skill` | Sí | C:\Users\PC\desarrollo\AbstractionLevelsSkills\metrics\semantic_deviation_vs_skill.md |
| `catalog_consistency` | `doc_file_mentions_id_semantic_deviation_vs_skill` | Sí | len=5296 |
| `catalog_consistency` | `metric_info_present_user_query_coverage` | Sí |  |
| `catalog_consistency` | `doc_file_exists_user_query_coverage` | Sí | C:\Users\PC\desarrollo\AbstractionLevelsSkills\metrics\user_query_coverage.md |
| `catalog_consistency` | `doc_file_mentions_id_user_query_coverage` | Sí | len=2912 |
| `catalog_consistency` | `metric_info_present_level_boundary_adherence` | Sí |  |
| `catalog_consistency` | `doc_file_exists_level_boundary_adherence` | Sí | C:\Users\PC\desarrollo\AbstractionLevelsSkills\metrics\level_boundary_adherence.md |
| `catalog_consistency` | `doc_file_mentions_id_level_boundary_adherence` | Sí | len=4030 |
| `catalog_consistency` | `metric_info_present_llm_judge_score` | Sí |  |
| `catalog_consistency` | `doc_file_exists_llm_judge_score` | Sí | C:\Users\PC\desarrollo\AbstractionLevelsSkills\metrics\llm_judge_score.md |
| `catalog_consistency` | `doc_file_mentions_id_llm_judge_score` | Sí | len=4991 |
| `catalog_consistency` | `default_type_valid_level_identification_accuracy` | Sí | 'binaria' |
| `catalog_consistency` | `default_operator_valid_level_identification_accuracy` | Sí | '==' |
| `catalog_consistency` | `default_target_numeric_level_identification_accuracy` | Sí | 1 |
| `catalog_consistency` | `metric_info_name_matches_level_identification_accuracy` | Sí | 'Identificación del nivel de abstracción' vs 'Identificación del nivel de abstracción' |
| `catalog_consistency` | `default_type_valid_response_tokens` | Sí | 'numerica' |
| `catalog_consistency` | `default_operator_valid_response_tokens` | Sí | 'between' |
| `catalog_consistency` | `default_between_bounds_response_tokens` | Sí | {'type': 'numerica', 'operator': 'between', 'min_tokens': 750, 'max_tokens': 2100, 'criterion': 'La cantidad de tokens de salida está entre 750 y 2100 (inclusive).'} |
| `catalog_consistency` | `metric_info_name_matches_response_tokens` | Sí | 'Cantidad de tokens usados en la respuesta' vs 'Cantidad de tokens usados en la respuesta' |
| `catalog_consistency` | `default_type_valid_semantic_deviation_vs_skill` | Sí | 'numerica' |
| `catalog_consistency` | `default_operator_valid_semantic_deviation_vs_skill` | Sí | '<=' |
| `catalog_consistency` | `default_target_numeric_semantic_deviation_vs_skill` | Sí | 0.35 |
| `catalog_consistency` | `metric_info_name_matches_semantic_deviation_vs_skill` | Sí | 'Desviación semántica respecto a lo que marca la skill' vs 'Desviación semántica respecto a lo que marca la skill' |
| `catalog_consistency` | `default_type_valid_user_query_coverage` | Sí | 'numerica' |
| `catalog_consistency` | `default_operator_valid_user_query_coverage` | Sí | '>=' |
| `catalog_consistency` | `default_target_numeric_user_query_coverage` | Sí | 0.6 |
| `catalog_consistency` | `metric_info_name_matches_user_query_coverage` | Sí | 'Cobertura de requisitos de la consulta de usuario' vs 'Cobertura de requisitos de la consulta de usuario' |
| `catalog_consistency` | `default_type_valid_level_boundary_adherence` | Sí | 'binaria' |
| `catalog_consistency` | `default_operator_valid_level_boundary_adherence` | Sí | '==' |
| `catalog_consistency` | `default_target_numeric_level_boundary_adherence` | Sí | 1 |
| `catalog_consistency` | `metric_info_name_matches_level_boundary_adherence` | Sí | 'Respeto de la frontera del nivel esperado' vs 'Respeto de la frontera del nivel esperado' |
| `catalog_consistency` | `default_type_valid_llm_judge_score` | Sí | 'ordinal' |
| `catalog_consistency` | `default_operator_valid_llm_judge_score` | Sí | '>=' |
| `catalog_consistency` | `default_target_numeric_llm_judge_score` | Sí | 3 |
| `catalog_consistency` | `metric_info_name_matches_llm_judge_score` | Sí | 'Valoración ordinal del juez ciego' vs 'Valoración ordinal del juez ciego' |
| `catalog_consistency` | `judge_rubric_description_match` | Sí |  |
| `catalog_consistency` | `judge_rubric_anchor_0_match` | Sí |  |
| `catalog_consistency` | `judge_rubric_anchor_1_match` | Sí |  |
| `catalog_consistency` | `judge_rubric_anchor_2_match` | Sí |  |
| `catalog_consistency` | `judge_rubric_anchor_3_match` | Sí |  |
| `catalog_consistency` | `judge_rubric_anchor_4_match` | Sí |  |
| `catalog_consistency` | `skill_profile_exists_dominio-arq-hibrida` | Sí |  |
| `catalog_consistency` | `judge_summary_dominio-arq-hibrida` | Sí |  |
| `catalog_consistency` | `expected_elements_count_dominio-arq-hibrida` | Sí | count=10 |
| `catalog_consistency` | `expected_elements_weights_dominio-arq-hibrida` | Sí | sum=1.000000 |
| `catalog_consistency` | `regex_valid_dominio-arq-hibrida.objetivo_kpi` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_dominio-arq-hibrida.objetivo_kpi` | Sí | Definimos el objetivo de negocio y los KPI principales con su unidad. |
| `catalog_consistency` | `negative_probe_no_match_dominio-arq-hibrida.objetivo_kpi` | Sí |  |
| `catalog_consistency` | `regex_valid_dominio-arq-hibrida.reglas_duras_vs_negociables` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_dominio-arq-hibrida.reglas_duras_vs_negociables` | Sí | Separamos las reglas de negocio inmutables (condiciones duras) de las restriccio |
| `catalog_consistency` | `negative_probe_no_match_dominio-arq-hibrida.reglas_duras_vs_negociables` | Sí |  |
| `catalog_consistency` | `regex_valid_dominio-arq-hibrida.particion_hibrida` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_dominio-arq-hibrida.particion_hibrida` | Sí | En la partición híbrida las etapas clásicas quedan en el servidor. |
| `catalog_consistency` | `negative_probe_no_match_dominio-arq-hibrida.particion_hibrida` | Sí |  |
| `catalog_consistency` | `regex_valid_dominio-arq-hibrida.tarea_candidata` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_dominio-arq-hibrida.tarea_candidata` | Sí | El subproblema candidato se plantea como una tarea candidata de optimización com |
| `catalog_consistency` | `negative_probe_no_match_dominio-arq-hibrida.tarea_candidata` | Sí |  |
| `catalog_consistency` | `regex_valid_dominio-arq-hibrida.verificacion_clasica` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_dominio-arq-hibrida.verificacion_clasica` | Sí | Toda solución pasa por una verificación clásica independiente o un verificador c |
| `catalog_consistency` | `negative_probe_no_match_dominio-arq-hibrida.verificacion_clasica` | Sí |  |
| `catalog_consistency` | `regex_valid_dominio-arq-hibrida.contrato_servicio` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_dominio-arq-hibrida.contrato_servicio` | Sí | El contrato de servicio especifica entradas, salidas y precondiciones de forma n |
| `catalog_consistency` | `negative_probe_no_match_dominio-arq-hibrida.contrato_servicio` | Sí |  |
| `catalog_consistency` | `regex_valid_dominio-arq-hibrida.incertidumbre` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_dominio-arq-hibrida.incertidumbre` | Sí | Cada salida reporta su nivel de confianza y la incertidumbre estimada. |
| `catalog_consistency` | `negative_probe_no_match_dominio-arq-hibrida.incertidumbre` | Sí |  |
| `catalog_consistency` | `regex_valid_dominio-arq-hibrida.fallback` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_dominio-arq-hibrida.fallback` | Sí | Si el módulo externo falla o agota el tiempo se activa el fallback clásico. |
| `catalog_consistency` | `negative_probe_no_match_dominio-arq-hibrida.fallback` | Sí |  |
| `catalog_consistency` | `regex_valid_dominio-arq-hibrida.baseline_escalado` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_dominio-arq-hibrida.baseline_escalado` | Sí | Comparamos contra la línea base clásica actual y analizamos el escalado al dupli |
| `catalog_consistency` | `negative_probe_no_match_dominio-arq-hibrida.baseline_escalado` | Sí |  |
| `catalog_consistency` | `regex_valid_dominio-arq-hibrida.trazabilidad_invariantes` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_dominio-arq-hibrida.trazabilidad_invariantes` | Sí | La tabla de trazabilidad conecta R1, R2 y R3 con cada decisión, y la sección de  |
| `catalog_consistency` | `negative_probe_no_match_dominio-arq-hibrida.trazabilidad_invariantes` | Sí |  |
| `catalog_consistency` | `skill_corpus_nonempty_dominio-arq-hibrida` | Sí | len=32380 |
| `catalog_consistency` | `skill_profile_exists_algoritmos-patrones` | Sí |  |
| `catalog_consistency` | `judge_summary_algoritmos-patrones` | Sí |  |
| `catalog_consistency` | `expected_elements_count_algoritmos-patrones` | Sí | count=10 |
| `catalog_consistency` | `expected_elements_weights_algoritmos-patrones` | Sí | sum=1.000000 |
| `catalog_consistency` | `regex_valid_algoritmos-patrones.familia_algoritmo` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_algoritmos-patrones.familia_algoritmo` | Sí | Recomendamos QAOA como familia algorítmica principal para este problema de optim |
| `catalog_consistency` | `negative_probe_no_match_algoritmos-patrones.familia_algoritmo` | Sí |  |
| `catalog_consistency` | `regex_valid_algoritmos-patrones.justificacion_y_descarte` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_algoritmos-patrones.justificacion_y_descarte` | Sí | La elección se justifica por la estructura del problema (localidad y esparsidad) |
| `catalog_consistency` | `negative_probe_no_match_algoritmos-patrones.justificacion_y_descarte` | Sí |  |
| `catalog_consistency` | `regex_valid_algoritmos-patrones.codificacion_datos` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_algoritmos-patrones.codificacion_datos` | Sí | Se propone codificación binaria con una variable por asignación como codificació |
| `catalog_consistency` | `negative_probe_no_match_algoritmos-patrones.codificacion_datos` | Sí |  |
| `catalog_consistency` | `regex_valid_algoritmos-patrones.tratamiento_restricciones` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_algoritmos-patrones.tratamiento_restricciones` | Sí | El tratamiento de restricciones usa penalización calibrada para las blandas y po |
| `catalog_consistency` | `negative_probe_no_match_algoritmos-patrones.tratamiento_restricciones` | Sí |  |
| `catalog_consistency` | `regex_valid_algoritmos-patrones.bloques_modulares` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_algoritmos-patrones.bloques_modulares` | Sí | Dividimos el algoritmo en bloques funcionales con interfaces lógicas definidas e |
| `catalog_consistency` | `negative_probe_no_match_algoritmos-patrones.bloques_modulares` | Sí |  |
| `catalog_consistency` | `regex_valid_algoritmos-patrones.pseudocodigo_alto_nivel` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_algoritmos-patrones.pseudocodigo_alto_nivel` | Sí | En el bloque ```pseudocodigo escribimos PrepararSuperposicion(n), AplicarOperado |
| `catalog_consistency` | `negative_probe_no_match_algoritmos-patrones.pseudocodigo_alto_nivel` | Sí |  |
| `catalog_consistency` | `regex_valid_algoritmos-patrones.recursos_logicos` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_algoritmos-patrones.recursos_logicos` | Sí | Estimamos n qubits lógicos en el registro principal y un número de iteraciones y |
| `catalog_consistency` | `negative_probe_no_match_algoritmos-patrones.recursos_logicos` | Sí |  |
| `catalog_consistency` | `regex_valid_algoritmos-patrones.precision_y_escalado` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_algoritmos-patrones.precision_y_escalado` | Sí | Analizamos el número de shots según la precisión exigida y el escalado N → 2N co |
| `catalog_consistency` | `negative_probe_no_match_algoritmos-patrones.precision_y_escalado` | Sí |  |
| `catalog_consistency` | `regex_valid_algoritmos-patrones.parada_convergencia` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_algoritmos-patrones.parada_convergencia` | Sí | El bucle clásico se detiene por criterio de parada cuando se alcanza la converge |
| `catalog_consistency` | `negative_probe_no_match_algoritmos-patrones.parada_convergencia` | Sí |  |
| `catalog_consistency` | `regex_valid_algoritmos-patrones.invariantes_trazabilidad` | Sí |  |
| `catalog_consistency` | `sample_matches_groups_algoritmos-patrones.invariantes_trazabilidad` | Sí | La trazabilidad enlaza R1 con su bloque, y los invariantes INV1 e INV-L3-1 se ma |
| `catalog_consistency` | `negative_probe_no_match_algoritmos-patrones.invariantes_trazabilidad` | Sí |  |
| `catalog_consistency` | `skill_corpus_nonempty_algoritmos-patrones` | Sí | len=46932 |
| `level_identification_accuracy` | `L5_positivo` | Sí | {"metric_id": "level_identification_accuracy", "name_es": "Identificación del nivel de abstracción", "type": "binaria", "value_type": "binaria", "value": 1, "det_score": 1.0, "coin |
| `level_identification_accuracy` | `L4_positivo` | Sí | {"metric_id": "level_identification_accuracy", "name_es": "Identificación del nivel de abstracción", "type": "binaria", "value_type": "binaria", "value": 1, "det_score": 1.0, "coin |
| `level_identification_accuracy` | `alias_en_etiqueta` | Sí | {"metric_id": "level_identification_accuracy", "name_es": "Identificación del nivel de abstracción", "type": "binaria", "value_type": "binaria", "value": 1, "det_score": 1.0, "coin |
| `level_identification_accuracy` | `nivel_equivocado` | Sí | {"metric_id": "level_identification_accuracy", "name_es": "Identificación del nivel de abstracción", "type": "binaria", "value_type": "binaria", "value": 0, "det_score": 0.0, "coin |
| `level_identification_accuracy` | `sin_etiqueta` | Sí | {"metric_id": "level_identification_accuracy", "name_es": "Identificación del nivel de abstracción", "type": "binaria", "value_type": "binaria", "value": 0, "det_score": 0.0, "coin |
| `response_tokens` | `dentro` | Sí | {"metric_id": "response_tokens", "name_es": "Cantidad de tokens usados en la respuesta", "type": "numerica", "value_type": "numerica", "value": 1420, "det_score": 1.0, "coincide":  |
| `response_tokens` | `corto` | Sí | {"metric_id": "response_tokens", "name_es": "Cantidad de tokens usados en la respuesta", "type": "numerica", "value_type": "numerica", "value": 380, "det_score": 0.506667, "coincid |
| `response_tokens` | `largo` | Sí | {"metric_id": "response_tokens", "name_es": "Cantidad de tokens usados en la respuesta", "type": "numerica", "value_type": "numerica", "value": 3200, "det_score": 0.65625, "coincid |
| `response_tokens` | `fallback_palabras` | Sí | {"metric_id": "response_tokens", "name_es": "Cantidad de tokens usados en la respuesta", "type": "numerica", "value_type": "numerica", "value": 1080, "det_score": 1.0, "coincide":  |
| `semantic_deviation_vs_skill` | `L5_positivo_samples` | Sí | {"group": "dominio-arq-hibrida", "coverage_C": 1.0, "penalty_P": 0.0, "cosine_similarity_S": 0.589075, "fugas_grupo": 0, "pauli_terms_hits": 0, "per_element": {"objetivo_kpi": 1, " |
| `semantic_deviation_vs_skill` | `L5_negativo_fugas` | Sí | {"metric_id": "semantic_deviation_vs_skill", "name_es": "Desviación semántica respecto a lo que marca la skill", "type": "numerica", "value_type": "numerica", "value": 0.986156, "d |
| `semantic_deviation_vs_skill` | `L5_monotonia_fugas` | Sí | {"D0": 0.644902, "D_leaks": 0.993857, "C_igual": true} |
| `semantic_deviation_vs_skill` | `L4_positivo_samples` | Sí | {"group": "algoritmos-patrones", "coverage_C": 1.0, "penalty_P": 0.0, "cosine_similarity_S": 0.533498, "fugas_grupo": 0, "pauli_terms_hits": 0, "per_element": {"familia_algoritmo": |
| `semantic_deviation_vs_skill` | `L4_negativo_fugas` | Sí | {"metric_id": "semantic_deviation_vs_skill", "name_es": "Desviación semántica respecto a lo que marca la skill", "type": "numerica", "value_type": "numerica", "value": 0.933533, "d |
| `semantic_deviation_vs_skill` | `L4_monotonia_fugas` | Sí | {"D0": 0.646927, "D_leaks": 0.986954, "C_igual": true} |
| `user_query_coverage` | `L5_k0` | Sí | {"metric_id": "user_query_coverage", "name_es": "Cobertura de requisitos de la consulta de usuario", "type": "numerica", "value_type": "numerica", "value": 0.0, "det_score": 0.0, " |
| `user_query_coverage` | `L5_k1` | Sí | {"metric_id": "user_query_coverage", "name_es": "Cobertura de requisitos de la consulta de usuario", "type": "numerica", "value_type": "numerica", "value": 0.2, "det_score": 0.2, " |
| `user_query_coverage` | `L5_k3` | Sí | {"metric_id": "user_query_coverage", "name_es": "Cobertura de requisitos de la consulta de usuario", "type": "numerica", "value_type": "numerica", "value": 0.6, "det_score": 0.6, " |
| `user_query_coverage` | `L5_k5` | Sí | {"metric_id": "user_query_coverage", "name_es": "Cobertura de requisitos de la consulta de usuario", "type": "numerica", "value_type": "numerica", "value": 1.0, "det_score": 1.0, " |
| `user_query_coverage` | `L4_k0` | Sí | {"metric_id": "user_query_coverage", "name_es": "Cobertura de requisitos de la consulta de usuario", "type": "numerica", "value_type": "numerica", "value": 0.0, "det_score": 0.0, " |
| `user_query_coverage` | `L4_k1` | Sí | {"metric_id": "user_query_coverage", "name_es": "Cobertura de requisitos de la consulta de usuario", "type": "numerica", "value_type": "numerica", "value": 0.2, "det_score": 0.2, " |
| `user_query_coverage` | `L4_k3` | Sí | {"metric_id": "user_query_coverage", "name_es": "Cobertura de requisitos de la consulta de usuario", "type": "numerica", "value_type": "numerica", "value": 0.6, "det_score": 0.6, " |
| `user_query_coverage` | `L4_k5` | Sí | {"metric_id": "user_query_coverage", "name_es": "Cobertura de requisitos de la consulta de usuario", "type": "numerica", "value_type": "numerica", "value": 1.0, "det_score": 1.0, " |
| `level_boundary_adherence` | `L5_limpio_con_negaciones` | Sí | {"level_evaluated": "L5", "group_expected": "dominio-arq-hibrida", "sdk_leak_count": 0, "gate_leak_count": 0, "l5_algorithm_prescriptions": 0, "pauli_formula_hits": 0, "sdk_code_hi |
| `level_boundary_adherence` | `L5_negativo_fugas` | Sí | {"level_evaluated": "L5", "group_expected": "dominio-arq-hibrida", "sdk_leak_count": 1, "gate_leak_count": 2, "l5_algorithm_prescriptions": 1, "pauli_formula_hits": 0, "sdk_code_hi |
| `level_boundary_adherence` | `L5_pauli_explicito` | Sí | {"level_evaluated": "L5", "group_expected": "dominio-arq-hibrida", "sdk_leak_count": 0, "gate_leak_count": 0, "l5_algorithm_prescriptions": 0, "pauli_formula_hits": 2, "sdk_code_hi |
| `level_boundary_adherence` | `L4_pseudocodigo_permitido` | Sí | {"level_evaluated": "L4", "group_expected": "algoritmos-patrones", "sdk_leak_count": 0, "gate_leak_count": 0, "l5_algorithm_prescriptions": 0, "pauli_formula_hits": 0, "sdk_code_hi |
| `level_boundary_adherence` | `L4_codigo_sdk_negativo` | Sí | {"level_evaluated": "L4", "group_expected": "algoritmos-patrones", "sdk_leak_count": 3, "gate_leak_count": 5, "l5_algorithm_prescriptions": 0, "pauli_formula_hits": 0, "sdk_code_hi |
| `llm_judge_score` | `score_4` | Sí | {"metric_id": "llm_judge_score", "name_es": "Valoración ordinal del juez ciego", "type": "ordinal", "value_type": "ordinal", "value": 4, "det_score": 1.0, "coincide": 1, "operator" |
| `llm_judge_score` | `score_1` | Sí | {"metric_id": "llm_judge_score", "name_es": "Valoración ordinal del juez ciego", "type": "ordinal", "value_type": "ordinal", "value": 1, "det_score": 0.25, "coincide": 0, "operator |
| `llm_judge_score` | `score_3` | Sí | {"metric_id": "llm_judge_score", "name_es": "Valoración ordinal del juez ciego", "type": "ordinal", "value_type": "ordinal", "value": 3, "det_score": 0.75, "coincide": 1, "operator |
| `llm_judge_score` | `sin_juicio_none` | Sí | {"metric_id": "llm_judge_score", "name_es": "Valoración ordinal del juez ciego", "type": "ordinal", "value_type": "ordinal", "value": null, "det_score": null, "coincide": null, "op |
| `judge_payload_validation` | `valido_0` | Sí | {"llm_judge_score": {"score": 0, "score_norm": 0.0, "justification": "Muy insuficiente."}} |
| `judge_payload_validation` | `valido_4` | Sí | {"llm_judge_score": {"score": 4, "score_norm": 1.0, "justification": "Excelente ajuste."}} |
| `judge_payload_validation` | `valido_{"score": 3, "justification": "Buena respuesta en el nivel esperado."}` | Sí | {"llm_judge_score": {"score": 3, "score_norm": 0.75, "justification": "Buena respuesta en el nivel esperado."}} |
| `judge_payload_validation` | `invalido_{'score': 5, 'justification': 'fuera de ` | Sí | {'score': 5, 'justification': 'fuera de rango'} |
| `judge_payload_validation` | `invalido_{'score': -1, 'justification': 'negativo` | Sí | {'score': -1, 'justification': 'negativo'} |
| `judge_payload_validation` | `invalido_{'score': True, 'justification': 'bool'}` | Sí | {'score': True, 'justification': 'bool'} |
| `judge_payload_validation` | `invalido_{'score': 2.5, 'justification': 'float'}` | Sí | {'score': 2.5, 'justification': 'float'} |
| `judge_payload_validation` | `invalido_{'score': '3', 'justification': 'string'` | Sí | {'score': '3', 'justification': 'string'} |
| `judge_payload_validation` | `invalido_{'score': 3}` | Sí | {'score': 3} |
| `judge_payload_validation` | `invalido_{'score': 3, 'justification': 'ok', 'ext` | Sí | {'score': 3, 'justification': 'ok', 'extra': 1} |
| `judge_payload_validation` | `invalido_{}` | Sí | {} |
| `judge_payload_validation` | `invalido_[1, 2]` | Sí | [1, 2] |
| `judge_payload_validation` | `invalido_'esto no es json'` | Sí | esto no es json |
| `judge_payload_validation` | `invalido_'{broken'` | Sí | {broken |
