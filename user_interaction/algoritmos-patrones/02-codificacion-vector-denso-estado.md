---
name: 02-codificacion-vector-denso-estado
id: L4_02
title: Codificación de un vector denso N=1024 en amplitudes frente a ángulos
level: L4
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L4 y la respuesta técnica de algoritmos-patrones para este caso sobre Codificación de un vector denso N=1024 en amplitudes frente a ángulos.
metadata:
  logical_id: interaction.l4.codificacion-vector-denso-estado
  abstraction_level: L4
  group: algoritmos-patrones
  primary_skill: codificacion-restricciones
  category: codificacion_restricciones
  persona: ingeniero_sw
  persona_label: Ingeniero de software de simulación numérica
  stress_focus: Codificación de datos en estados cuánticos, coste de preparación, normalización y endianness
---


# Codificación de un vector denso N=1024 en amplitudes frente a ángulos

- Nivel esperado (inferencia neutra): `L4` (`algoritmos-patrones`)
- Grupo de skills: `algoritmos-patrones` · Skill primaria: `codificacion-restricciones` · Categoría: `codificacion_restricciones`
- Persona simulada: Ingeniero de software de simulación numérica (`ingeniero_sw`)
- Foco de presión del ítem: Codificación de datos en estados cuánticos, coste de preparación, normalización y endianness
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

Tenemos que cargar un vector real denso x de dimensión N = 1024 en un estado cuántico para un cálculo posterior de expectaciones. Me llegan dudas entre codificación en amplitud (¿10 qubits basta con la normalización ||x||2 = 1?) y codificación en ángulos (¿hacen falta 1024 qubits y rotaciones por componente?), y cuánto cuesta preparar el estado cuando el vector es denso frente a cuando solo tiene s = 20 entradas no nulas.

Por favor desarrolla: (1) comparación técnica entre codificación en amplitud y codificación angular (número de qubits, normalización y coste de preparación del estado inicial); (2) tratamiento de escala global, signos y normalización del vector x, indicando qué pasa si x no está normalizado o tiene entradas negativas; (3) efecto del esparseo (s = 20 no nulos) y cómo cambian qubits y datos cuando N pasa a 2N = 2048 (de 10 a 11 qubits en amplitud); (4) convención de índice del vector a qubit (endianness, bit menos significativo frente a más significativo) y cómo evitar permutar mal el vector; y (5) cómo estimar el error de aproximación al preparar el estado y pseudocódigo de preparación en bloque ```pseudocodigo.

Restricciones no negociables: error relativo de preparación del estado acotado por 0.001 (<= 1e-3); no reordenar las componentes del vector salvo mediante un mapeo índice-qubit explícito y documentado; usar como máximo 12 qubits de datos; y dejar registrada la convención bit-qubit por escrito antes de preparar el estado.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en algoritmos-patrones: codificacion-restricciones. Categoría: codificacion_restricciones.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Precisión de preparación: error relativo máximo 0.001 (1e-3)
- INV2: Integridad del orden: sin reordenar componentes sin mapeo documentado
- INV3: Límite de qubits de datos: como máximo 12 qubits de datos
- INV4: Registro de convención: bit-qubit documentado antes de preparar
Focos R1..R5 de la consulta: R1 (Comparación amplitud vs angular (qubits, normalización, coste)); R2 (Escala global, signos, normalización ||x||2=1 y entradas negativas); R3 (Efecto del esparseo s=20 y escalado N->2N (10 a 11 qubits)); R4 (Convención endianness, LSB/MSB e índice del vector a qubit); R5 (Estimación del error de preparación y pseudocódigo de preparación).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L4_02",
  "title": "Codificación de un vector denso N=1024 en amplitudes frente a ángulos",
  "expected_inferred_level": "algoritmos-patrones",
  "primary_skill": "codificacion-restricciones",
  "requirements": [
    {
      "id": "R1",
      "text": "Comparación amplitud vs angular (qubits, normalización, coste)",
      "groups": [
        [
          "amplitud",
          "angular",
          "ángulo",
          "angle encoding",
          "amplitude encoding"
        ]
      ],
      "sample": "Comparamos codificación en amplitud (10 qubits) frente a codificación angular por ángulos (1024 qubits)."
    },
    {
      "id": "R2",
      "text": "Escala global, signos, normalización ||x||2=1 y entradas negativas",
      "groups": [
        [
          "normalizaci",
          "||x||",
          "escala",
          "signo",
          "negativas"
        ]
      ],
      "sample": "Explicamos la normalización ||x||2 = 1, la escala global y los signos de entradas negativas."
    },
    {
      "id": "R3",
      "text": "Efecto del esparseo s=20 y escalado N->2N (10 a 11 qubits)",
      "groups": [
        [
          "s = 20",
          "esparseo",
          "espars",
          "20 entradas",
          "no nulas",
          "no-nulas"
        ]
      ],
      "sample": "Analizamos el esparseo con s = 20 entradas no nulas y el paso de N a 2N de 10 a 11 qubits."
    },
    {
      "id": "R4",
      "text": "Convención endianness, LSB/MSB e índice del vector a qubit",
      "groups": [
        [
          "endian",
          "lsb",
          "msb",
          "bit menos significativo",
          "orden de bits",
          "índice"
        ]
      ],
      "sample": "Fijamos la convención endianness (LSB o MSB) y el mapeo explícito de índice a qubit."
    },
    {
      "id": "R5",
      "text": "Estimación del error de preparación y pseudocódigo de preparación",
      "groups": [
        [
          "error",
          "fidelidad",
          "pseudocodigo",
          "pseudocódigo"
        ]
      ],
      "sample": "Estimamos el error de preparación respecto a 0.001 e incluimos pseudocódigo en bloque pseudocodigo."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Precisión de preparación: error relativo máximo 0.001 (1e-3)",
      "groups": [
        [
          "0.001",
          "1e-3",
          "10^-3",
          "error relativo"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Integridad del orden: sin reordenar componentes sin mapeo documentado",
      "groups": [
        [
          "reordenar",
          "mapeo explícito",
          "mapeo índice-qubit",
          "permutar"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Límite de qubits de datos: como máximo 12 qubits de datos",
      "groups": [
        [
          "12 qubits",
          "máximo 12",
          "como máximo 12"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Registro de convención: bit-qubit documentado antes de preparar",
      "groups": [
        [
          "convención bit",
          "bit-qubit",
          "endianness",
          "antes de preparar"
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
    "reference": "La referencia explica que codificación en amplitud representa x normalizado ||x||2 = 1 en 10 qubits (log2(1024) = 10) con estados de magnitud y signo en amplitudes, mientras que codificación angular típica usa 1 qubit por componente (1024 qubits, ángulos via arcsin o 2*arctan) y no codifica amplitudes directamente sin normalización por bloques. Señala que la fase global y la escala ||x||2 no son observables del estado normalizado (hay que guardar la norma clásicamente y reescalar en postproceso), mientras que signos relativos sí requieren fases relativas controladas. Coste de preparación de estado denso: O(N) = O(2^n) puertas en caso genérico (aunque qubits n = 10 sean pocos); para s = 20 no nulos existen rutinas sparse de coste O(s*n) u O(s) con reindexación que reducen mucho la profundidad. Escalado N -> 2N = 2048 pasa de 10 a 11 qubits en amplitud (n+1) pero duplica datos y puede duplicar coste de preparación. Endianness: fijar índice i en binario con bit 0 como LSB asignado al qubit 0 o al MSB, fórmula q = floor(i / 2^k) mod 2, y verificar en simulador clásico pequeño. Error: infidelidad 1 - |<x_prep|x>|^2 o error relativo L2 <= 1e-3 implica presupuesto de discretización/simulación compatible con fidelidad >= 1 - 1e-6 en amplitudes. Pseudocódigo con PrepararSuperposicion(n) o PrepararEstadoSparse(lista_indices, amplitudes) sin SDK.",
    "notes": "L4 admite nombres de codificación (amplitude/angular) y matemática de normalización; no admite código Qiskit/PennyLane."
  }
}
```

