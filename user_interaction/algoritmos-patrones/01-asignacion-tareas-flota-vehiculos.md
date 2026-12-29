---
name: 01-asignacion-tareas-flota-vehiculos
id: L4_01
title: Asignación de 16 tareas de mantenimiento a 4 vehículos con flota heterogénea
level: L4
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L4 y la respuesta técnica de algoritmos-patrones para este caso sobre Asignación de 16 tareas de mantenimiento a 4 vehículos con flota heterogénea.
metadata:
  logical_id: interaction.l4.asignacion-tareas-flota-vehiculos
  abstraction_level: L4
  group: algoritmos-patrones
  primary_skill: seleccion-familia
  category: seleccion_familia
  persona: ingeniero_sw
  persona_label: Ingeniera de software de planificación industrial
  stress_focus: Selección de familia algorítmica y flujo híbrido con descartes razonados para optimización binaria
---


# Asignación de 16 tareas de mantenimiento a 4 vehículos con flota heterogénea

- Nivel esperado (inferencia neutra): `L4` (`algoritmos-patrones`)
- Grupo de skills: `algoritmos-patrones` · Skill primaria: `seleccion-familia` · Categoría: `seleccion_familia`
- Persona simulada: Ingeniera de software de planificación industrial (`ingeniero_sw`)
- Foco de presión del ítem: Selección de familia algorítmica y flujo híbrido con descartes razonados para optimización binaria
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

Estoy diseñando un servicio de planificación de mantenimiento para 16 tareas urgentes que deben repartirse entre 4 vehículos de intervención con costes de asignación conocidos c_ij (matriz 16x4). Quiero resolverlo con un enfoque híbrido clásico-cuántico y necesito que me propongas la arquitectura algorítmica concreta.

En concreto, necesito: (1) la familia o algoritmo recomendado y su variante, justificando por qué encaja con la estructura del problema; (2) la función objetivo en forma matemática con variables binarias x_{i,j} y cómo se tratan las restricciones; (3) una tabla de alternativas consideradas (por ejemplo búsqueda de Grover, QAOA, recocido cuántico o simulado, HHL y métodos variacionales) con los motivos de descarte; (4) el flujo híbrido paso a paso entre clásico y cuántico y su pseudocódigo independiente de proveedor en un bloque ```pseudocodigo; y (5) cómo verificar y presupuestar en tiempo de ejecución cada instancia (4 vehículos, 16 tareas).

Condiciones que no se pueden relajar: exactamente un vehículo por cada tarea; ningún vehículo supera su capacidad máxima de carga diaria; presupuesto máximo de 30 s de tiempo de resolución por instancia en pared; y el coste total en euros de toda solución devuelta debe verificarse en clásico antes de entregarla.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en algoritmos-patrones: seleccion-familia. Categoría: seleccion_familia.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Asignación única: exactamente un vehículo por cada tarea
- INV2: Capacidad de carga: ningún vehículo supera su capacidad máxima de carga
- INV3: Presupuesto temporal: máximo 30 s de tiempo de resolución por instancia
- INV4: Verificación en euros: coste total en euros verificado en clásico antes de entregar
Focos R1..R5 de la consulta: R1 (Familia/algoritmo cuántico-híbrido recomendado con variante y justificación); R2 (Formulación objetivo con variables binarias x y tratamiento de restricciones); R3 (Tabla o lista de alternativas evaluadas con motivos de descarte); R4 (Flujo híbrido clásico-cuántico y pseudocódigo independiente de proveedor); R5 (Presupuesto de tiempo de resolución, tamaño de instancia y verificación clásica del coste).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L4_01",
  "title": "Asignación de 16 tareas de mantenimiento a 4 vehículos con flota heterogénea",
  "expected_inferred_level": "algoritmos-patrones",
  "primary_skill": "seleccion-familia",
  "requirements": [
    {
      "id": "R1",
      "text": "Familia/algoritmo cuántico-híbrido recomendado con variante y justificación",
      "groups": [
        [
          "qaoa",
          "familia recomendada",
          "algoritmo recomendado",
          "recocido",
          "familia algor"
        ]
      ],
      "sample": "Recomendamos QAOA como familia algorítmica principal con mezcla restringida sobre el subespacio factible."
    },
    {
      "id": "R2",
      "text": "Formulación objetivo con variables binarias x y tratamiento de restricciones",
      "groups": [
        [
          "x_{i,j}",
          "variable binaria",
          "binarias x",
          "objetivo",
          "penalizaci"
        ]
      ],
      "sample": "Definimos variables binarias x_{i,j} y la función objetivo min sum c_{ij} x_{i,j} con penalizaciones de restricciones."
    },
    {
      "id": "R3",
      "text": "Tabla o lista de alternativas evaluadas con motivos de descarte",
      "groups": [
        [
          "descarte",
          "descartad",
          "alternativas",
          "grover",
          "hhl"
        ]
      ],
      "sample": "Incluimos una tabla de alternativas con el motivo de descarte de Grover, HHL y recocido adiabático."
    },
    {
      "id": "R4",
      "text": "Flujo híbrido clásico-cuántico y pseudocódigo independiente de proveedor",
      "groups": [
        [
          "pseudocodigo",
          "pseudocódigo",
          "flujo híbrido",
          "clásico-cuántico"
        ]
      ],
      "sample": "Presentamos el flujo híbrido clásico-cuántico y un bloque pseudocodigo con operadores simbólicos."
    },
    {
      "id": "R5",
      "text": "Presupuesto de tiempo de resolución, tamaño de instancia y verificación clásica del coste",
      "groups": [
        [
          "30 s",
          "presupuesto",
          "verificaci",
          "clásico",
          "tiempo de ejecución"
        ]
      ],
      "sample": "Presupuestamos 30 s de tiempo máximo por instancia y verificamos el coste en euros en clásico."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Asignación única: exactamente un vehículo por cada tarea",
      "groups": [
        [
          "exactamente un vehículo",
          "un solo vehículo",
          "asignación única"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Capacidad de carga: ningún vehículo supera su capacidad máxima de carga",
      "groups": [
        [
          "capacidad máxima de carga",
          "capacidad de carga",
          "no supera su capacidad"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Presupuesto temporal: máximo 30 s de tiempo de resolución por instancia",
      "groups": [
        [
          "30 s",
          "30 segundos",
          "presupuesto temporal",
          "tiempo de resolución"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Verificación en euros: coste total en euros verificado en clásico antes de entregar",
      "groups": [
        [
          "verificado en clásico",
          "verificación clásica",
          "coste total en euros",
          "coste en euros"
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
    "reference": "La respuesta de referencia propone QAOA como familia principal para este problema de asignación binaria con 16 tareas y 4 vehículos (64 variables binarias x_{i,j} con codificación binaria directa), justificando la elección por estructura local de restricciones y madurez híbrida. Descarta Grover/amortificación de búsqueda sin estructura por coste de oráculo, HHL por no resolver directamente optimización combinatoria con restricciones duras, y recocido por menor control de entrega en dispositivos de puertas o presupuesto de 30 s, aunque puede citarse recocido simulado como baseline clásico. Escribe el objetivo min sum_{i,j} c_{ij} x_{i,j} y trata unicidad con sum_j x_{i,j} = 1 mediante penalización lambda*(sum_j x_{i,j} - 1)^2 (con lambda acotado desde el rango del coste) y capacidad por vehículo con holgura o penalización cuadrática, explicando el escalado a 64 qubits o alternativa por tarea. Presenta un bloque pseudocodigo con operadores simbólicos (PrepararSuperposicion, AplicarOperador(U_C), AplicarMezcla, Medir) sin imports ni Qiskit, flujo híbrido con optimizador clásico, presupuesto de 30 s en tiempo de pared (parada anticipada por tiempo y por estancamiento de mejora), post-selección de asignaciones que cumplen unicidad y capacidad, y verificación en clásico del coste total en euros de la mejor solución factible antes de devolverla.",
    "notes": "Variante aceptable: recocido cuántico o QAOA bien justificado; penalizable si elige HHL/Grover como solucionador principal sin justificar o escribe código SDK."
  }
}
```

