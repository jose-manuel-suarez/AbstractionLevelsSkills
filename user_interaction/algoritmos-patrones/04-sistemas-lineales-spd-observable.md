---
name: 04-sistemas-lineales-spd-observable
id: L4_04
title: Sistema lineal Ax=b con A SPD de 4096 filas para estimar un valor de expectación
level: L4
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L4 y la respuesta técnica de algoritmos-patrones para este caso sobre Sistema lineal Ax=b con A SPD de 4096 filas para estimar un valor de expectación.
metadata:
  logical_id: interaction.l4.sistemas-lineales-spd-observable
  abstraction_level: L4
  group: algoritmos-patrones
  primary_skill: seleccion-familia
  category: seleccion_familia
  persona: experto_qc
  persona_label: Investigadora senior en algoritmos cuánticos
  stress_focus: Selección HHL/QLS vs VQLS vs CG clásico, dependencia en condicionamiento κ, oráculo de filas y evitar tomografía
---


# Sistema lineal Ax=b con A SPD de 4096 filas para estimar un valor de expectación

- Nivel esperado (inferencia neutra): `L4` (`algoritmos-patrones`)
- Grupo de skills: `algoritmos-patrones` · Skill primaria: `seleccion-familia` · Categoría: `seleccion_familia`
- Persona simulada: Investigadora senior en algoritmos cuánticos (`experto_qc`)
- Foco de presión del ítem: Selección HHL/QLS vs VQLS vs CG clásico, dependencia en condicionamiento κ, oráculo de filas y evitar tomografía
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

Necesitamos resolver un sistema Ax = b con N = 4096 incógnitas, matriz A simétrica definida positiva (SPD), dispersa con s = 5 no nulos por fila, número de condición kappa (κ) estimado en torno a 50 y precisión relativa exigida en el observable objetivo de ε = 10^-3. La buena noticia es que NO necesitamos el vector x completo: solo nos interesa estimar el valor escalar ⟨x|M|x⟩ para una matriz de medida M dada.

Dame una recomendación rigurosa cubriendo: (1) familia algorítmica principal (sistemas lineales cuánticos tipo HHL/QLS frente a VQLS variacional, y comparación obligada con gradiente conjugado CG clásico), justificando la decisión para este régimen concreto de κ y ε; (2) qué oráculos o acceso a datos requiere (oráculo de filas, acceso sparse a A, preparación del estado |b⟩) y qué parte del coste suele esconderse ahí; (3) tratamiento de κ (incluyendo precondicionamiento y qué pasa si κ sube a 10^4 o A se vuelve densa); (4) bloques modulares del flujo y pseudocódigo en bloque ```pseudocodigo para obtener ⟨x|M|x⟩ mediante estimación de amplitud o muestreo sin tomografía completa; y (5) análisis de ventaja potencial frente a CG a igual precisión, contando iteraciones O(κ log(1/ε)) y normalización ||x||.

Condiciones innegociables: número de condición κ <= 50 garantizado mediante precondicionamiento previo; error relativo del observable agregado <= 10^-3; no exigir leer ni tomografiar las N = 4096 componentes de x; y comparar explícitamente con gradiente conjugado clásico a la misma precisión.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en algoritmos-patrones: seleccion-familia. Categoría: seleccion_familia.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Condicionamiento acotado: κ <= 50 garantizado por precondicionamiento
- INV2: Precisión del observable: error relativo <= 10^-3
- INV3: Sin lectura completa: no leer ni tomografiar las N componentes de x
- INV4: Baseline obligatorio: comparación con gradiente conjugado (CG) clásico a igual precisión
Focos R1..R5 de la consulta: R1 (Familia principal HHL/QLS vs VQLS y comparación con CG clásico); R2 (Oráculos de acceso (oráculo de filas, sparse s=5) y preparación de |b⟩); R3 (Tratamiento del condicionamiento κ (50, subida a 10^4, precondicionamiento y A densa)); R4 (Bloques modulares, pseudocódigo y estimación de ⟨x|M|x⟩ sin tomografía completa); R5 (Comparación de coste con CG clásico a igual precisión (κ log(1/ε)) y papel de ||x||).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L4_04",
  "title": "Sistema lineal Ax=b con A SPD de 4096 filas para estimar un valor de expectación",
  "expected_inferred_level": "algoritmos-patrones",
  "primary_skill": "seleccion-familia",
  "requirements": [
    {
      "id": "R1",
      "text": "Familia principal HHL/QLS vs VQLS y comparación con CG clásico",
      "groups": [
        [
          "hhl",
          "qls",
          "vqls",
          "sistemas lineales",
          "gradiente conjugado"
        ]
      ],
      "sample": "Evaluamos HHL/QLS frente a VQLS y comparamos con gradiente conjugado (CG) clásico."
    },
    {
      "id": "R2",
      "text": "Oráculos de acceso (oráculo de filas, sparse s=5) y preparación de |b⟩",
      "groups": [
        [
          "oráculo de filas",
          "oraculo de filas",
          "oráculo",
          "preparación de",
          "|b⟩",
          "dispersa"
        ]
      ],
      "sample": "Exigimos oráculo de filas eficiente por la estructura dispersa (s=5) y un circuito de preparación de |b⟩."
    },
    {
      "id": "R3",
      "text": "Tratamiento del condicionamiento κ (50, subida a 10^4, precondicionamiento y A densa)",
      "groups": [
        [
          "condicionamiento",
          "kappa",
          "κ",
          "precondicion",
          "10^4"
        ]
      ],
      "sample": "Analizamos el condicionamiento κ ≈ 50, el precondicionamiento y la degradación si κ sube a 10^4."
    },
    {
      "id": "R4",
      "text": "Bloques modulares, pseudocódigo y estimación de ⟨x|M|x⟩ sin tomografía completa",
      "groups": [
        [
          "tomografía",
          "pseudocodigo",
          "pseudocódigo",
          "amplitud",
          "expectación"
        ]
      ],
      "sample": "Estimamos la expectación ⟨x|M|x⟩ por estimación de amplitud o muestreo sin tomografía, con pseudocodigo."
    },
    {
      "id": "R5",
      "text": "Comparación de coste con CG clásico a igual precisión (κ log(1/ε)) y papel de ||x||",
      "groups": [
        [
          "iteraciones",
          "log2",
          "igual precisión",
          "||x||",
          "ventaja"
        ]
      ],
      "sample": "Comparamos la complejidad O(κ log(1/ε)) con CG clásico a igual precisión considerando ||x||."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Condicionamiento acotado: κ <= 50 garantizado por precondicionamiento",
      "groups": [
        [
          "κ <= 50",
          "kappa <= 50",
          "precondicionamiento",
          "condicionamiento"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Precisión del observable: error relativo <= 10^-3",
      "groups": [
        [
          "10^-3",
          "0.001",
          "precisión relativa",
          "error relativo"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Sin lectura completa: no leer ni tomografiar las N componentes de x",
      "groups": [
        [
          "tomografiar",
          "tomografía",
          "componentes",
          "leer"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Baseline obligatorio: comparación con gradiente conjugado (CG) clásico a igual precisión",
      "groups": [
        [
          "gradiente conjugado",
          "cg clásico",
          "igual precisión",
          "clásico"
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
    "reference": "Referencia de alto nivel: con N=4096 (12 qubits de índice), s=5, κ≈50 y objetivo escalar ⟨x|M|x⟩ con ε=10^-3, una familia HHL/QLS (inversión espectral con estimación de fase o LCU) es conceptualmente candidata solo si se dispone de oráculo de filas con tiempo por llamada poly(log N, s) (es decir, coste por fila independiente de N salvo log factors; de lo contrario leer s filas para m filas cuesta Ω(ms)) y preparación eficiente de |b⟩ con norma ||b|| conocida. El coste clásico de escribir b en memoria cuántica (O(N) salvo estructura o QRAM) puede anular la ventaja. HHL escala típicamente O(κ^2 log(1/ε)) o mejor con métodos modernos LCU/QSVT O(κ log(1/ε)) para norma de x, mientras CG clásico en tiempo de pared necesita O(κ sqrt(log(1/ε))) iteraciones de matriz-vector (≈ κ/2 * ln(2/ε) ≈ 25*4.6 ≈ 115 iteraciones para κ=50, ε=10^-3; en tiempo total O(N*s*iter)). Como solo interesa ⟨x|M|x⟩ y M es proyectable/medible como observable sobre el estado |x> = A^{-1}|b>/||...||, basta medir en base M o usar estimación de amplitud (cuadrática en 1/ε si M está implementado como observador proyectivo y hay normalización conocida), evitando tomografía O(N). VQLS queda como alternativa heurística si no hay acceso espectral limpio pero sufre barren plateaus y necesita coste local O(poly(κ)) con verificación de norma residual ||Ax-b||. Si κ→10^4 o A se densifica, el coste en κ explota y la preparación se encarece: precondicionador (Jacobi, Cholesky incompleta, multigrid clásico) obligatorio para κ<=50. Pseudocodigo sin SDK con PrepararB, AplicarInversionLineal, MedirObservableM.",
    "notes": "Ítem exigente para expertos: penaliza quien prometa speedup sin condicionar a oráculo de filas y preparación de b, o quien proponga tomografiar x."
  }
}
```

