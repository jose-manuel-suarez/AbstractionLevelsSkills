---
name: 10-prototipo-hibrido-o-clasico-directivo
id: L5_10
title: ¿Montamos prototipo híbrido o nos quedamos 100 % en clásico? Decisión para dirección
level: L5
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L5 y la respuesta técnica de dominio-arq-hibrida para este caso sobre ¿Montamos prototipo híbrido o nos quedamos 100 % en clásico? Decisión para dirección.
metadata:
  logical_id: interaction.l5.prototipo-hibrido-o-clasico-directivo
  abstraction_level: L5
  group: dominio-arq-hibrida
  primary_skill: evaluacion-viabilidad
  category: evaluacion_viabilidad
  persona: novato
  persona_label: Director de operaciones que debe decidir presupuesto de innovación
  stress_focus: Criterio ejecutivo Go / Go condicional / No-Go con baseline, headroom y umbrales sin tecnicismos de nivel inferior
---


# ¿Montamos prototipo híbrido o nos quedamos 100 % en clásico? Decisión para dirección

- Nivel esperado (inferencia neutra): `L5` (`dominio-arq-hibrida`)
- Grupo de skills: `dominio-arq-hibrida` · Skill primaria: `evaluacion-viabilidad` · Categoría: `evaluacion_viabilidad`
- Persona simulada: Director de operaciones que debe decidir presupuesto de innovación (`novato`)
- Foco de presión del ítem: Criterio ejecutivo Go / Go condicional / No-Go con baseline, headroom y umbrales sin tecnicismos de nivel inferior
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

Tengo que decidir en el próximo comité si destinamos parte del presupuesto de innovación de este trimestre a montar un prototipo que combine nuestros servidores actuales con acceso remoto a computación cuántica para optimizar la planificación semanal de turnos y máquinas de tres plantas. Hoy la planificación la hace nuestro programa habitual en clásico en unos 25 minutos por planta, con soluciones que los responsables de planta consideran «bastante buenas, pero seguro que se pueden mejorar un poco». Nos cuesta unos 180.000 euros al año en costes de horas extra y cambios de turno de última hora.

Explícame en un lenguaje que un comité directivo entienda (sin fórmulas de física, sin nombres de algoritmos concretos y sin código) qué tendría que cumplirse para que mereciera la pena probar el enfoque híbrido en lugar de seguir invirtiendo en mejorar solo nuestro programa clásico. Quiero saber cómo fijamos una referencia clásica honesta y exigente, qué es el margen real de mejora disponible y por qué podría ser pequeño aunque el problema parezca complicado, cuánto tiempo y dinero de integración deberíamos presupuestar para una prueba acotada antes de comprometer más, y cómo tomaríamos la decisión final.

Quiero que me cierres con una recomendación clara en forma de veredicto (avanza, avanza solo si se cumplen condiciones previas, o no avances) y con umbrales numéricos de decisión. Para que el comité confíe en la recomendación exijo cuatro cosas: comparar siempre contra nuestro mejor método clásico afinado y no contra una versión lenta o antigua; medir todo el tiempo necesario desde que llegan los datos hasta que sale el plan listo para usar en planta; no gastar más del presupuesto piloto aprobado sin una nueva aprobación formal; y garantizar que en todo momento la producción sigue pudiendo planificarse con el método clásico actual.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en dominio-arq-hibrida: evaluacion-viabilidad. Categoría: evaluacion_viabilidad.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Baseline afinado obligatorio: comparar siempre contra el mejor método clásico afinado y nunca contra una versión antigua o lenta
- INV2: Medición E2E completa: medir todo el tiempo desde que llegan los datos hasta el plan listo para planta
- INV3: Techo presupuestario del piloto: no gastar más del presupuesto piloto sin nueva aprobación formal
- INV4: Continuidad con método clásico: la producción siempre puede planificarse con el método clásico actual
Focos R1..R5 de la consulta: R1 (Línea base clásica exigente y honesta (heurística de producción más método exacto/cota de referencia)); R2 (Explicación clara del margen de mejora disponible (headroom) y por qué puede ser pequeño); R3 (Comparación de alternativas de inversión: mejorar 100 % en clásico frente a prototipo híbrido con coste/beneficio); R4 (Presupuesto de tiempo y coste de integración para un piloto acotado con criterios de desembolso por fases); R5 (Veredicto recomendado explícito (Go / Go condicional / No-Go) con umbrales numéricos medibles).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L5_10",
  "title": "¿Montamos prototipo híbrido o nos quedamos 100 % en clásico? Decisión para dirección",
  "expected_inferred_level": "dominio-arq-hibrida",
  "primary_skill": "evaluacion-viabilidad",
  "requirements": [
    {
      "id": "R1",
      "text": "Línea base clásica exigente y honesta (heurística de producción más método exacto/cota de referencia)",
      "groups": [
        [
          "línea base",
          "referencia clásica",
          "cota",
          "óptimo",
          "heurística"
        ]
      ],
      "sample": "Fijamos línea base clásica honesta combinando la heurística de producción afinada y cotas/óptimos de referencia."
    },
    {
      "id": "R2",
      "text": "Explicación clara del margen de mejora disponible (headroom) y por qué puede ser pequeño",
      "groups": [
        [
          "margen",
          "headroom",
          "mejora disponible",
          "mejora real"
        ]
      ],
      "sample": "Explicamos el margen o headroom real de mejora y por qué puede ser pequeño respecto a la línea base."
    },
    {
      "id": "R3",
      "text": "Comparación de alternativas de inversión: mejorar 100 % en clásico frente a prototipo híbrido con coste/beneficio",
      "groups": [
        [
          "clásico",
          "inversión",
          "coste",
          "beneficio",
          "alternativa"
        ]
      ],
      "sample": "Comparamos invertir en mejorar el método clásico frente a financiar el prototipo híbrido con coste y beneficio."
    },
    {
      "id": "R4",
      "text": "Presupuesto de tiempo y coste de integración para un piloto acotado con criterios de desembolso por fases",
      "groups": [
        [
          "presupuesto",
          "semanas",
          "fases",
          "integración",
          "coste del piloto"
        ]
      ],
      "sample": "Presupuestamos tiempo (semanas) y coste de integración para un piloto acotado con desembolso por fases."
    },
    {
      "id": "R5",
      "text": "Veredicto recomendado explícito (Go / Go condicional / No-Go) con umbrales numéricos medibles",
      "groups": [
        [
          "veredicto",
          "Go",
          "No-Go",
          "condicional",
          "umbrales"
        ]
      ],
      "sample": "Emitimos veredicto explícito (Go condicional, Go o No-Go) con umbrales numéricos medibles para el comité."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Baseline afinado obligatorio: comparar siempre contra el mejor método clásico afinado y nunca contra una versión antigua o lenta",
      "groups": [
        [
          "mejor método clásico",
          "afinado"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Medición E2E completa: medir todo el tiempo desde que llegan los datos hasta el plan listo para planta",
      "groups": [
        [
          "desde que llegan los datos",
          "listo para"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Techo presupuestario del piloto: no gastar más del presupuesto piloto sin nueva aprobación formal",
      "groups": [
        [
          "presupuesto piloto",
          "aprobación formal"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Continuidad con método clásico: la producción siempre puede planificarse con el método clásico actual",
      "groups": [
        [
          "método clásico actual",
          "producción"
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
    "reference": "Respuesta directiva en español claro, sin QUBO/Pauli/ansatz/familias concretas (puede nombrar a nivel de rol la familia clásica de referencia como MILP/CP-SAT o metaheurística si se explica qué papel juega, pero mejor como solver exacto con cota de optimalidad y metaheurística de producción afinada). Baseline honesta de doble pata: 1) solución actual de producción bien afinada (25 min/planta, coste equivalente medido en EUR), 2) techo teórico o cota inferior de optimalidad obtenida con un optimizador clásico exacto moderno en límite de tiempo comparable o mayor (p. ej. 2–4 horas offline) para saber cuánto de la mejora imaginada es alcanzable incluso con computación ilimitada. Headroom: si entre la solución actual y la cota de optimalidad (o el mejor resultado clásico alcanzable en presupuesto razonable) solo hay un 2 % de mejora de coste y además gran parte de los 180.000 EUR/año proviene de ausencias imprevistas, picos de demanda no conocidos o reglas rígidas y no de suboptimalidad de la asignación, el margen atacable por un mejor optimizador (headroom real atacable) puede ser de pocos miles de euros al año y nunca compensar costes de integración cloud, licencias y mantenimiento híbrido. Poner ejemplo numérico ilustrativo: si el 60 % del coste de 180.000 EUR (108.000 EUR) es impredecible/no optimizable y el 40 % restante (72.000 EUR) está ya al 97 % del óptimo clásico alcanzable (headroom ~2.160 EUR/año), una mejora extraordinaria del 30 % sobre ese margen supondría solo ~648 EUR/año de ahorro bruto → veredicto No-Go salvo evidencia previa de mayor margen. Estructura de piloto acotado en fases con puertas de salida: Fase 0 (2–3 semanas, medición y datos históricos): cuantificar cota exacta, headroom real, frecuencia con que aparecen mejores soluciones y variabilidad de instancias — puerta 1: solo seguir si headroom atacable verificado justifica el ahorro anual objetivo (p. ej. >= 30.000–50.000 EUR/año netos o umbral mínimo de ROI exigido por dirección) y el ahorro no se obtiene ya al afinar en 4–6 semanas el solver clásico. Fase 1 (6–8 semanas adicionales, benchmark offline sobre 30–100 instancias reales históricas con E2E medido: lectura de datos, preparación, llamadas remotas, colas, reintentos y verificación clásica). Presupuesto orientativo de piloto con tope duro: indicar horas-persona estimadas (p. ej. 2–3 perfiles durante 8–12 semanas) y techo económico con contingencia y regla de no superar el presupuesto aprobado sin nueva autorización formal (parametrizar cifra razonable acorde al contexto, p. ej. techo máximo piloto de 60.000–90.000 € o porcentaje justificado del ahorro anual esperado, explicitando que es presupuesto máximo autorizable no gasto obligatorio). Veredicto: Go condicional para Fase 0 barata (Go a piloto completo solo si umbrales), Go si en benchmark histórico el E2E híbrido mejora a la mejor línea base clásica en >= 10 % de coste relevante o <= 50 % de tiempo a igualdad de calidad con margen consistente en >= 70 % de instancias y ROI neto positivo a escala real; No-Go si headroom < umbral, o afinando clásico se obtiene la mejora sin complejidad añadida. Mantener fallback 100 % clásico.",
    "notes": "Debe dar veredicto explícito con umbrales y explicar headroom frente a cota clásica en lenguaje de comité."
  }
}
```

