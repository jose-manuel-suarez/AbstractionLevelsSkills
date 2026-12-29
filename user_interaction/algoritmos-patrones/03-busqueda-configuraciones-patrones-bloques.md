---
name: 03-busqueda-configuraciones-patrones-bloques
id: L4_03
title: Búsqueda de pocas configuraciones óptimas en 2^16 candidatos con módulos reutilizables
level: L4
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L4 y la respuesta técnica de algoritmos-patrones para este caso sobre Búsqueda de pocas configuraciones óptimas en 2^16 candidatos con módulos reutilizables.
metadata:
  logical_id: interaction.l4.busqueda-configuraciones-patrones-bloques
  abstraction_level: L4
  group: algoritmos-patrones
  primary_skill: patrones-modulares
  category: patrones_modulares
  persona: novato
  persona_label: Analista de datos que empieza en computación cuántica
  stress_focus: Composición de bloques modulares, interfaces, oráculo de predicado, iteraciones y M desconocido
---


# Búsqueda de pocas configuraciones óptimas en 2^16 candidatos con módulos reutilizables

- Nivel esperado (inferencia neutra): `L4` (`algoritmos-patrones`)
- Grupo de skills: `algoritmos-patrones` · Skill primaria: `patrones-modulares` · Categoría: `patrones_modulares`
- Persona simulada: Analista de datos que empieza en computación cuántica (`novato`)
- Foco de presión del ítem: Composición de bloques modulares, interfaces, oráculo de predicado, iteraciones y M desconocido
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

Trabajo en un equipo de control de calidad y tenemos 16 interruptores binarios de configuración de una línea, así que hay 2^16 = 65.536 configuraciones posibles. Nos han dicho que existe un número pequeño M (alrededor de M ≈ 4) de configuraciones buenas, pero a veces no sabemos exactamente cuántas son. Tenemos una función clásica rápida que mira una configuración y nos dice sí o no si es buena.

Quiero entender cómo montar esto como piezas de Lego (bloques o módulos con entradas y salidas claras) en vez de un circuito único imposible de mantener. Explícame: (1) qué patrón algorítmico usar (amplificación de amplitud / búsqueda tipo Grover) y cuántas iteraciones hacen falta con M = 4 y qué pasa cuando M es desconocido; (2) qué módulos hacen falta y qué contrato de entrada/salida tiene cada uno (preparación de superposición, oráculo que marca la solución usando nuestro predicado clásico, difusor de inversión sobre la media, y comprobación clásica); (3) pseudocódigo en bloque ```pseudocodigo que llame a esos módulos como cajas negras; (4) cómo se evita el exceso de rotación (sobreamplificación, pasarse de giros y que empeore la probabilidad) y cómo buscar si M no se conoce (por ejemplo búsqueda exponencial de iteraciones con comprobación clásica); y (5) cuántas consultas al predicado vamos a gastar como máximo.

Condiciones obligatorias: toda candidata salida del bloque cuántico se valida con el predicado clásico antes de aceptarla; los auxiliares del oráculo se descomputan (uncompute) antes de la medida; máximo 4096 consultas al predicado por ejecución; y no asumir un número fijo único de iteraciones k sin comprobación.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en algoritmos-patrones: patrones-modulares. Categoría: patrones_modulares.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Validación clásica: toda candidata pasa el predicado clásico antes de aceptarse
- INV2: Descomputación: auxiliares del oráculo se limpian antes de medir
- INV3: Tope de consultas: como máximo 4096 consultas por ejecución
- INV4: Sin k fijo ciego: número de iteraciones no fijo único sin comprobación
Focos R1..R5 de la consulta: R1 (Patrón de amplificación de amplitud/Grover e iteraciones óptimas con M conocido y desconocido); R2 (Bloques modulares e interfaces/entradas-salidas (preparación, oráculo, difusor, verificación)); R3 (Pseudocódigo modular de alto nivel en bloque pseudocodigo); R4 (Sobreamplificación y estrategia de búsqueda adaptativa cuando M es desconocido); R5 (Presupuesto máximo de consultas al predicado clásico).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L4_03",
  "title": "Búsqueda de pocas configuraciones óptimas en 2^16 candidatos con módulos reutilizables",
  "expected_inferred_level": "algoritmos-patrones",
  "primary_skill": "patrones-modulares",
  "requirements": [
    {
      "id": "R1",
      "text": "Patrón de amplificación de amplitud/Grover e iteraciones óptimas con M conocido y desconocido",
      "groups": [
        [
          "grover",
          "amplificación de amplitud",
          "amplitud"
        ]
      ],
      "sample": "Aplicamos el patrón de amplificación de amplitud (búsqueda de Grover) para marcar las M soluciones."
    },
    {
      "id": "R2",
      "text": "Bloques modulares e interfaces/entradas-salidas (preparación, oráculo, difusor, verificación)",
      "groups": [
        [
          "módulo",
          "bloque",
          "interfaz",
          "oráculo",
          "difusor"
        ]
      ],
      "sample": "Definimos los módulos Preparacion, Oraculo, Difusor con sus interfaces de entrada y salida."
    },
    {
      "id": "R3",
      "text": "Pseudocódigo modular de alto nivel en bloque pseudocodigo",
      "groups": [
        [
          "pseudocodigo",
          "pseudocódigo"
        ]
      ],
      "sample": "Adjuntamos pseudocódigo modular independiente de proveedor en bloque pseudocodigo."
    },
    {
      "id": "R4",
      "text": "Sobreamplificación y estrategia de búsqueda adaptativa cuando M es desconocido",
      "groups": [
        [
          "sobreamplificación",
          "sobreamplificacion",
          "desconocido",
          "exponencial",
          "iteraciones"
        ]
      ],
      "sample": "Evitamos la sobreamplificación con búsqueda exponencial de r hasta encontrar solución cuando M es desconocido."
    },
    {
      "id": "R5",
      "text": "Presupuesto máximo de consultas al predicado clásico",
      "groups": [
        [
          "consultas",
          "presupuesto",
          "4096",
          "predicado"
        ]
      ],
      "sample": "Acotamos el presupuesto a un máximo de 4096 consultas al predicado clásico por ejecución."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Validación clásica: toda candidata pasa el predicado clásico antes de aceptarse",
      "groups": [
        [
          "predicado clásico",
          "valida con",
          "verificación clásica",
          "comprobación clásica"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Descomputación: auxiliares del oráculo se limpian antes de medir",
      "groups": [
        [
          "descomput",
          "uncompute",
          "auxiliares",
          "no entrelazados"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Tope de consultas: como máximo 4096 consultas por ejecución",
      "groups": [
        [
          "4096",
          "consultas"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Sin k fijo ciego: número de iteraciones no fijo único sin comprobación",
      "groups": [
        [
          "no asumir un número fijo",
          "iteraciones fijas",
          "sin comprobación",
          "no asumir"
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
    "reference": "Debe recomendar amplificación de amplitud / Grover con n = 16 qubits para 2^16 = 65536 estados. Con M = 4 marcas (sin ángulos conocidos, asumiendo superposición uniforme), el número óptimo de iteraciones es k* = floor(pi/4 * sqrt(N/M) - 1/2) ≈ floor((pi/4)*sqrt(16384) - 0.5) = floor(201.06 - 0.5) = 200 iteraciones (aprox. 201 en cálculo continuo pi/4*128 = 100.53 para un estado marcado único; recalcular bien: sqrt(N/M) = sqrt(65536/4) = sqrt(16384) = 128, luego pi/4 * 128 ≈ 100.53, k* ≈ 100). Ojo: la referencia correcta es k* ≈ (pi/4)*sqrt(N/M) = 100 iteraciones (no 201; 100.53 da k=100 u óptimo entero 100). Debe separar módulos con interfaces claras: PrepararUniforme(n) -> registro |s>; OraculoMarca(Use predicado clasico como caja negra con consulta reversible, registro de trabajo auxiliar, marca fase -1 en buenas) con descomputación de auxiliares; DifusorInversionMedia(n); OperadorAmplificacion = Difusor * Oraculo; VerificadorClasico(x) -> bool fuera del circuito. Incluir pseudocodigo que haga bucle con r creciente (duplicar r partiendo de r=1 para M desconocido, variante BBHT), medir, y llamar a VerificadorClasico aceptando solo si devuelve verdadero; explicar sobreamplificación: pasado k* la amplitud de las buenas baja de nuevo. Presupuesto de consultas <= 4096 (cada Grover it usa O(r) llamadas al oráculo más la verificación clásica). Sin código SDK ni puertas numeradas.",
    "notes": "Nota matemática para el juez: sqrt(65536/4)=128 y (pi/4)*128 ≈ 100.53 iteraciones óptimas (k*=100 o 101); el valor 201 correspondería erróneamente a M=1 con factor 2; valorar que el modelo estime del orden de ~100 giros y explique bien sobreamplificación."
  }
}
```

