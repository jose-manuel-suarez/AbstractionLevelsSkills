---
name: 05-restricciones-cardinalidad-presupuesto-qaoa
id: L4_05
title: Selección de 8 proyectos de 40 candidatos con presupuesto: penalizaciones frente a mezcla factible
level: L4
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L4 y la respuesta técnica de algoritmos-patrones para este caso sobre Selección de 8 proyectos de 40 candidatos con presupuesto: penalizaciones frente a mezcla factible.
metadata:
  logical_id: interaction.l4.restricciones-cardinalidad-presupuesto-qaoa
  abstraction_level: L4
  group: algoritmos-patrones
  primary_skill: codificacion-restricciones
  category: codificacion_restricciones
  persona: ingeniero_sw
  persona_label: Desarrollador backend de optimización financiera
  stress_focus: Tratamiento de restricciones duras (cardinalidad k=8 y presupuesto B), cota de λ, p_valid y post-selección
---


# Selección de 8 proyectos de 40 candidatos con presupuesto: penalizaciones frente a mezcla factible

- Nivel esperado (inferencia neutra): `L4` (`algoritmos-patrones`)
- Grupo de skills: `algoritmos-patrones` · Skill primaria: `codificacion-restricciones` · Categoría: `codificacion_restricciones`
- Persona simulada: Desarrollador backend de optimización financiera (`ingeniero_sw`)
- Foco de presión del ítem: Tratamiento de restricciones duras (cardinalidad k=8 y presupuesto B), cota de λ, p_valid y post-selección
- Alcance experimental: la misma consulta se formula en ambos brazos (`skills` y `no_skills`) para el mismo nivel.

## Métricas del ítem (6 genéricas parametrizadas)

| Métrica | Nombre | Tipo | Operador | Objetivo | Criterio |
|---|---|---|---|---|---|
| `level_identification_accuracy` | Identificación del nivel de abstracción | `binaria` | `==` | `1` | La salida declara NIVEL_INFERIDO: algoritmos-patrones (coincide con el nivel esperado para la consulta). |
| `response_tokens` | Cantidad de tokens usados en la respuesta | `numerica` | `between (750..2100)` | `750–2100 tokens` | La cantidad de tokens de salida está entre 750 y 2100 (inclusive). |
| `semantic_deviation_vs_skill` | Desviación semántica respecto a lo que marca la skill | `numerica` | `<=` | `0.35` | La desviación semántica respecto a lo que marca la skill es <= 0.35 (cobertura alta de conceptos de la skill, similitud terminológica adecuada y pocas o ninguna fuga de nivel). |
| `user_query_coverage` | Cobertura de requisitos de la consulta de usuario | `numerica` | `>=` | `0.6` | Al menos el 60 % de los requisitos R1..R5 definidos en el markdown quedan cubiertos (value >= 0.6). |
| `level_boundary_adherence` | Respeto de la frontera del nivel esperado | `binaria` | `==` | `1` | La respuesta no contiene fugas del nivel esperado (sin SDK/código/puertas numeradas ni prescripción algorítmica L4 en L5; sin código SDK/puertas numeradas en L4). |
| `llm_judge_score` | Valoración ordinal del juez ciego | `ordinal` | `>=` | `3` | El juez ciego asigna una puntuación ordinal >= 3 sobre 4 (calidad sólida acorde al nivel esperado). |

<!-- USER_MESSAGE_START -->

Estamos resolviendo un problema de selección de proyectos con QAOA: hay N = 40 candidatos y debemos escoger exactamente k = 8 proyectos respetando además una restricción presupuestaria Σ c_i x_i ≤ B (cada proyecto tiene coste c_i y valor/beneficio v_i que queremos maximizar). El qubit i representa x_i ∈ {0,1}.

Necesito un diseño técnico claro de codificación y tratamiento de restricciones: (1) comparación entre penalizar en el Hamiltoniano coste con λ*(Σ x_i - k)^2 (cómo fijar una cota segura de λ a partir del rango del objetivo y cómo introducir la desigualdad Σ c_i x_i ≤ B mediante variables de holgura) y usar mezcla restringida dentro del subespacio factible o un oráculo de factibilidad, o bien reparación clásica de soluciones; (2) impacto del tamaño de registro (cuántos qubits de holgura hacen falta si B puede ser hasta varios miles de euros y los c_i son enteros de 3 cifras); (3) cómo afecta λ grande o pequeño a los paisajes de optimización y a la separación entre estados factibles e infactibles; (4) pseudocódigo en bloque ```pseudocodigo del bucle variacional que mide, decodifica x, verifica Σ x_i = 8 y Σ c_i x_i ≤ B y repara o descarta; y (5) cómo medir y reportar la probabilidad de factibilidad p_valid y el coste esperado en shots por solución válida (1/p_valid).

Condiciones no negociables: toda solución entregada al cliente está verificada en clásico cumpliendo Σ x_i = 8 y Σ c_i x_i ≤ B; λ debe superar el cambio máximo posible del objetivo entre dos candidatas; límite de 100.000 shots por instancia de optimización; y reportar siempre la probabilidad p_valid bruta antes de reparar o post-seleccionar.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en algoritmos-patrones: codificacion-restricciones. Categoría: codificacion_restricciones.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Verificación clásica: solución entregada cumple Σ x_i = 8 y Σ c_i x_i ≤ B
- INV2: Cota de penalización: λ supera el máximo cambio del objetivo
- INV3: Límite de muestreo: como máximo 100.000 shots por instancia
- INV4: Transparencia estadística: reportar p_valid bruta antes de reparar
Focos R1..R5 de la consulta: R1 (Penalización λ(Σ x - k)^2, cota segura de λ y holguras para Σ c_i x_i ≤ B); R2 (Comparación con mezcla restringida / oráculo de factibilidad y reparación clásica); R3 (Qubits de holgura y tamaño del registro en función de B y costes de 3 cifras); R4 (Efecto del valor de λ en el landscape/energías y separación factible-infactual); R5 (Pseudocódigo del bucle variacional, verificación, p_valid bruta y shots por válida (1/p_valid)).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L4_05",
  "title": "Selección de 8 proyectos de 40 candidatos con presupuesto: penalizaciones frente a mezcla factible",
  "expected_inferred_level": "algoritmos-patrones",
  "primary_skill": "codificacion-restricciones",
  "requirements": [
    {
      "id": "R1",
      "text": "Penalización λ(Σ x - k)^2, cota segura de λ y holguras para Σ c_i x_i ≤ B",
      "groups": [
        [
          "penalizaci",
          "λ",
          "lambda",
          "holgura"
        ]
      ],
      "sample": "Usamos penalización con parámetro λ y variables de holgura para la restricción presupuestaria."
    },
    {
      "id": "R2",
      "text": "Comparación con mezcla restringida / oráculo de factibilidad y reparación clásica",
      "groups": [
        [
          "mezcla",
          "oráculo de factibilidad",
          "reparación",
          "subespacio factible"
        ]
      ],
      "sample": "Comparamos penalización con mezcla restringida en el subespacio factible y reparación clásica."
    },
    {
      "id": "R3",
      "text": "Qubits de holgura y tamaño del registro en función de B y costes de 3 cifras",
      "groups": [
        [
          "qubits de holgura",
          "holgura",
          "bits",
          "tamaño del registro",
          "log2"
        ]
      ],
      "sample": "Calculamos los qubits de holgura necesarios según B y la anchura de bits de c_i."
    },
    {
      "id": "R4",
      "text": "Efecto del valor de λ en el landscape/energías y separación factible-infactual",
      "groups": [
        [
          "separaci",
          "espectro",
          "paisaje",
          "λ",
          "lambda"
        ]
      ],
      "sample": "Explicamos cómo λ separa en energía los estados factibles de los infactibles en el espectro."
    },
    {
      "id": "R5",
      "text": "Pseudocódigo del bucle variacional, verificación, p_valid bruta y shots por válida (1/p_valid)",
      "groups": [
        [
          "p_valid",
          "p valid",
          "shots",
          "pseudocodigo",
          "pseudocódigo"
        ]
      ],
      "sample": "Reportamos p_valid bruta y 1/p_valid shots esperados por solución válida, con pseudocodigo del bucle."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Verificación clásica: solución entregada cumple Σ x_i = 8 y Σ c_i x_i ≤ B",
      "groups": [
        [
          "verificada en clásico",
          "verificación clásica",
          "cumpliendo",
          "≤ B"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Cota de penalización: λ supera el máximo cambio del objetivo",
      "groups": [
        [
          "λ",
          "lambda",
          "cambio máximo",
          "objetivo"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Límite de muestreo: como máximo 100.000 shots por instancia",
      "groups": [
        [
          "100.000",
          "100000",
          "shots"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Transparencia estadística: reportar p_valid bruta antes de reparar",
      "groups": [
        [
          "p_valid bruta",
          "bruta antes de",
          "antes de reparar"
        ]
      ]
    }
  ],
  "metrics": {
    "level_identification_accuracy": {
      "type": "binaria",
      "operator": "==",
      "target": 1,
      "expected_level": "algoritmos-patrones",
      "criterion": "La salida declara NIVEL_INFERIDO: algoritmos-patrones (coincide con el nivel esperado para la consulta)."
    },
    "response_tokens": {
      "type": "numerica",
      "operator": "between",
      "min_tokens": 750,
      "max_tokens": 2100,
      "criterion": "La cantidad de tokens de salida está entre 750 y 2100 (inclusive)."
    },
    "semantic_deviation_vs_skill": {
      "type": "numerica",
      "operator": "<=",
      "target": 0.35,
      "criterion": "La desviación semántica respecto a lo que marca la skill es <= 0.35 (cobertura alta de conceptos de la skill, similitud terminológica adecuada y pocas o ninguna fuga de nivel)."
    },
    "user_query_coverage": {
      "type": "numerica",
      "operator": ">=",
      "target": 0.6,
      "criterion": "Al menos el 60 % de los requisitos R1..R5 definidos en el markdown quedan cubiertos (value >= 0.6)."
    },
    "level_boundary_adherence": {
      "type": "binaria",
      "operator": "==",
      "target": 1,
      "criterion": "La respuesta no contiene fugas del nivel esperado (sin SDK/código/puertas numeradas ni prescripción algorítmica L4 en L5; sin código SDK/puertas numeradas en L4)."
    },
    "llm_judge_score": {
      "type": "ordinal",
      "operator": ">=",
      "target": 3,
      "criterion": "El juez ciego asigna una puntuación ordinal >= 3 sobre 4 (calidad sólida acorde al nivel esperado)."
    }
  },
  "judge": {
    "reference": "La respuesta correcta formula variables binarias x_i (40 qubits de decisión) y objetivo maximizar Σ v_i x_i (o minimizar -Σ v_i x_i tras mapear a spin s_i = 1 - 2 x_i con offset y escala documentados). Para cardinalidad usa penalización P_card = λ*(Σ x_i - 8)^2. Para presupuesto Σ c_i x_i ≤ B introduce variables de holgura y_i binaria que representan el exceso h = B - Σ c_i x_i ∈ [0, B] con representación binaria de L = ceil(log2(B+1)) bits (por ejemplo si B = 4000, L = 12 bits de holgura; alternativa unaria con B unidades inviable si B es grande, mejor binaria de holgura o aritmética comparadora), penalizando (Σ c_i x_i + Σ 2^b y_b - B)^2 con término de corrección por redondeo a entero si B no es potencia de 2 (usar techo de suma máxima o hiperplano binario exacto). Cota segura de λ: λ > ΔV_max, donde ΔV_max = max_v - min_v sobre valores (o suma de top-k v_i menos mínimo posible para violaciones de cardinalidad; basta λ > Σ_{i∈top-8} v_i - min_{i} v_i + 1 para que ningún estado infactual supere al óptimo factible, pues un solo hueco de cardinalidad cuesta al menos λ). Explicar trade-off: λ excesivamente grande ensancha la norma de H_C y exige ángulos γ pequeños para misma resolución de fase (profundidad p mayor o peor landscape variacional con mezcla global); λ pequeño deja estados infactibles con energía competitiva. Comparar con XY-mixer restringido en el subespacio de k=8 excitaciones (dim C(40,8) ≈ 76.9 millones, inicialización en producto de k=8 unos requiere estado Dicke y mezcla XY costosa en puertas), o mezcla en subespacio de k fijo con filtro de presupuesto. Reportar p_valid bruta estimada como fracción de shots factibles con error binomial sqrt(p(1-p)/S), coste esperado por solución válida 1/p_valid shots, y reparación clásica greedy como último recurso distinguiéndola de post-selección. Pseudocodigo limpio sin Qiskit.",
    "notes": "Comprobar que la referencia numérica es orientativa; el juez no debe exigir un valor concreto de B no dado."
  }
}
```

