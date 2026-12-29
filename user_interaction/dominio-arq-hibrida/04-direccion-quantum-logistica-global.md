---
name: 04-direccion-quantum-logistica-global
id: L5_04
title: «La dirección quiere usar IA cuántica para optimizar toda la logística»: acotar y delimitar
level: L5
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L5 y la respuesta técnica de dominio-arq-hibrida para este caso sobre «La dirección quiere usar IA cuántica para optimizar toda la logística»: acotar y delimitar.
metadata:
  logical_id: interaction.l5.direccion-quantum-logistica-global
  abstraction_level: L5
  group: dominio-arq-hibrida
  primary_skill: formulacion-problema
  category: formulacion_problema
  persona: experto_qc
  persona_label: Responsable senior de estrategia cuántica en comité de dirección
  stress_focus: Separar objetivo de negocio de medio tecnológico ante encargo ambiguo y maximalista de dirección
---


# «La dirección quiere usar IA cuántica para optimizar toda la logística»: acotar y delimitar

- Nivel esperado (inferencia neutra): `L5` (`dominio-arq-hibrida`)
- Grupo de skills: `dominio-arq-hibrida` · Skill primaria: `formulacion-problema` · Categoría: `formulacion_problema`
- Persona simulada: Responsable senior de estrategia cuántica en comité de dirección (`experto_qc`)
- Foco de presión del ítem: Separar objetivo de negocio de medio tecnológico ante encargo ambiguo y maximalista de dirección
- Alcance experimental: la misma consulta se formula en ambos brazos (`skills` y `no_skills`) para el mismo nivel.

## Métricas del ítem (6 genéricas parametrizadas)

| Métrica | Nombre | Tipo | Operador | Objetivo | Criterio |
|---|---|---|---|---|---|
| `level_identification_accuracy` | Identificación del nivel de abstracción | `binaria` | `==` | `1` | La salida declara NIVEL_INFERIDO: dominio-arq-hibrida (coincide con el nivel esperado para la consulta). |
| `response_tokens` | Cantidad de tokens usados en la respuesta | `numerica` | `between (750..2100)` | `750–2100 tokens` | La cantidad de tokens de salida está entre 750 y 2100 (inclusive). |
| `semantic_deviation_vs_skill` | Desviación semántica respecto a lo que marca la skill | `numerica` | `<=` | `0.35` | La desviación semántica respecto a lo que marca la skill es <= 0.35 (cobertura alta de conceptos de la skill, similitud terminológica adecuada y pocas o ninguna fuga de nivel). |
| `user_query_coverage` | Cobertura de requisitos de la consulta de usuario | `numerica` | `>=` | `0.6` | Al menos el 60 % de los requisitos R1..R5 definidos en el markdown quedan cubiertos (value >= 0.6). |
| `level_boundary_adherence` | Respeto de la frontera del nivel esperado | `binaria` | `==` | `1` | La respuesta no contiene fugas del nivel esperado (sin SDK/código/puertas numeradas ni prescripción algorítmica L4 en L5; sin código SDK/puertas numeradas en L4). |
| `llm_judge_score` | Valoración ordinal del juez ciego | `ordinal` | `>=` | `3` | El juez ciego asigna una puntuación ordinal >= 3 sobre 4 (calidad sólida acorde al nivel esperado). |

<!-- USER_MESSAGE_START -->

En el comité de dirección han soltado una frase que nos ha dejado a todos descolocados: «este año vamos a usar IA cuántica para optimizar toda la logística de la compañía y reducir un 30 % los costes». Lo cierto es que nuestra logística incluye compras a proveedores, transporte marítimo internacional, stock en cinco almacenes regionales, reparto de última milla y devoluciones, y hoy cada área trabaja con sus propias herramientas y prioridades.

Necesito preparar una respuesta rigurosa para dirección que no le dé la razón a ciegas ni le cierre la puerta por dogmatismo, pero que aterrice esa frase en algo evaluable. Ayúdame a separar qué parte de la frase es un objetivo real de negocio y qué parte es solo un medio tecnológico asumido sin justificar; a proponer una o dos decisiones concretas y acotadas dentro de toda esa logística donde tendría sentido investigar primero y cómo elegirlas; a estructurar en tres niveles lo inmutable, lo negociable y lo que debe quedar abierto; y a identificar supuestos, riesgos de expectativa y escenarios donde directamente no habría margen de mejora.

Tengo claras cuatro condiciones que no voy a firmar de otra forma: ningún objetivo sin una línea base clásica medida en la operación actual; ninguna promesa de porcentaje de ahorro sin rango de mejora realista verificado sobre datos históricos; ninguna decisión que comprometa reglas regulatorias o de seguridad del transporte; y cualquier alcance piloto debe poder apagarse volviendo a la operación clásica sin afectar a los clientes.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en dominio-arq-hibrida: formulacion-problema. Categoría: formulacion_problema.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Sin línea base medida no hay caso: ningún objetivo sin línea base clásica medida en la operación actual
- INV2: Umbral de ahorro sustentado: ningún porcentaje de ahorro sin rango realista verificado sobre datos históricos
- INV3: Reglas regulatorias y seguridad: ninguna decisión compromete normativa o seguridad del transporte
- INV4: Reversibilidad y continuidad de clientes: el piloto se apaga volviendo a la operación clásica sin afectar a clientes
Focos R1..R5 de la consulta: R1 (Separación entre objetivo real de negocio y medio tecnológico asumido); R2 (Propuesta de decisiones acotadas y candidatas prioritarias dentro de toda la logística); R3 (Estructura en tres niveles: inmutable, negociable y abierto a etapa posterior); R4 (Línea base clásica, rango de headroom/mejora esperado y validación del 30 % sobre histórico); R5 (Supuestos, riesgos de expectativa y escenarios de infactibilidad o falta de margen).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L5_04",
  "title": "«La dirección quiere usar IA cuántica para optimizar toda la logística»: acotar y delimitar",
  "expected_inferred_level": "dominio-arq-hibrida",
  "primary_skill": "formulacion-problema",
  "requirements": [
    {
      "id": "R1",
      "text": "Separación entre objetivo real de negocio y medio tecnológico asumido",
      "groups": [
        [
          "objetivo",
          "medio",
          "tecnolog",
          "cuántica no es",
          "negocio"
        ]
      ],
      "sample": "Separamos el objetivo real de negocio (coste/servicio) del medio tecnológico cuántico asumido sin evidencia."
    },
    {
      "id": "R2",
      "text": "Propuesta de decisiones acotadas y candidatas prioritarias dentro de toda la logística",
      "groups": [
        [
          "acotad",
          "prioritari",
          "alcance",
          "núcleo",
          "candidat"
        ]
      ],
      "sample": "Proponemos decisiones de alcance acotado y candidatas prioritarias justificadas dentro del ámbito logístico."
    },
    {
      "id": "R3",
      "text": "Estructura en tres niveles: inmutable, negociable y abierto a etapa posterior",
      "groups": [
        [
          "inmutabl",
          "negociabl",
          "abiert"
        ]
      ],
      "sample": "Organizamos lo inmutable, lo negociable con rangos y dueño y lo abierto para la etapa algorítmica posterior."
    },
    {
      "id": "R4",
      "text": "Línea base clásica, rango de headroom/mejora esperado y validación del 30 % sobre histórico",
      "groups": [
        [
          "línea base",
          "baseline",
          "históric",
          "headroom",
          "margen"
        ]
      ],
      "sample": "Exigimos línea base clásica medida y contraste del 30 % frente al margen de mejora real sobre datos históricos."
    },
    {
      "id": "R5",
      "text": "Supuestos, riesgos de expectativa y escenarios de infactibilidad o falta de margen",
      "groups": [
        [
          "supuestos",
          "expectativas",
          "escenarios",
          "riesgo",
          "no aplica"
        ]
      ],
      "sample": "Explicitamos supuestos, riesgos de expectativa y escenarios donde no existe margen de mejora."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Sin línea base medida no hay caso: ningún objetivo sin línea base clásica medida en la operación actual",
      "groups": [
        [
          "línea base clásica",
          "operación actual"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Umbral de ahorro sustentado: ningún porcentaje de ahorro sin rango realista verificado sobre datos históricos",
      "groups": [
        [
          "históric",
          "verificado"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Reglas regulatorias y seguridad: ninguna decisión compromete normativa o seguridad del transporte",
      "groups": [
        [
          "regulatorias",
          "seguridad",
          "normativa"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Reversibilidad y continuidad de clientes: el piloto se apaga volviendo a la operación clásica sin afectar a clientes",
      "groups": [
        [
          "operación clásica",
          "clientes"
        ]
      ]
    }
  ],
  "metrics": {
    "level_identification_accuracy": {
      "type": "binaria",
      "operator": "==",
      "target": 1,
      "expected_level": "dominio-arq-hibrida",
      "criterion": "La salida declara NIVEL_INFERIDO: dominio-arq-hibrida (coincide con el nivel esperado para la consulta)."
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
    "reference": "La respuesta debe actuar como revisión crítica de hipótesis de negocio, no como promesa tecnológica. Separar objetivo de negocio («reducir coste logístico total o mejorar nivel de servicio sin empeorarlo, medido en EUR o % sobre coste unitario logístico») del medio asumido («usar IA cuántica»), advirtiendo además que «IA cuántica» no es sinónimo de optimización combinatoria y que optimización cuántica no garantiza mejora sobre un buen MILP/CP-SAT o metaheurístico maduro. Criticar con elegancia el 30 %: exigir descomposición del coste por palanca (transporte, stock, quiebres, picking, devoluciones), cuantificar la fracción abordable por decisión de asignación/secuenciación y el margen real sobre el óptimo o sobre buenas heurísticas (headroom), comparando contra cotas y baseline. Proponer 1-2 alcances acotados comparables (p. ej. asignación de flotas y secuenciación en una única zona de última milla con datos homogéneos; o balanceo de stock reposición entre almacenes regionales con horizonte diario), con criterios de selección de candidato (dolor económico medible, N manejable, frecuencia de decisión alta, datos disponibles y estables, verificador clásico rápido, tolerancia a latencia). Tres capas: inmutables (regulación y seguridad, capacidades físicas, SLA mínimo a clientes, verificación clásica y reversibilidad), negociables con rango y dueño (ventanas blandas, preferencias de transportista, penalización por rotura, equilibrio entre almacenes) y abiertas para etapa algorítmica posterior (método de resolución, representación matemática fina y herramientas). Veredicto condicionado a fase de descubrimiento con umbrales Go / Go condicional / No-Go. Sin elegir algoritmo.",
    "notes": "Premiar rigor escéptico constructivo, descomposición de costes, selección de alcance y rechazo de promesas sin headroom."
  }
}
```

