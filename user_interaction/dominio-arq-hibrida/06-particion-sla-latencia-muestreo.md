---
name: 06-particion-sla-latencia-muestreo
id: L5_06
title: Partición híbrida bajo SLA online de 2 s p95 con latencia variable y resultados muestreados
level: L5
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L5 y la respuesta técnica de dominio-arq-hibrida para este caso sobre Partición híbrida bajo SLA online de 2 s p95 con latencia variable y resultados muestreados.
metadata:
  logical_id: interaction.l5.particion-sla-latencia-muestreo
  abstraction_level: L5
  group: dominio-arq-hibrida
  primary_skill: descomposicion-hibrida
  category: descomposicion_hibrida
  persona: ingeniero_sw
  persona_label: Ingeniero backend de servicios de latencia crítica
  stress_focus: Presupuesto de latencia, varianza de muestreo, parada por presupuesto y degradación controlada
---


# Partición híbrida bajo SLA online de 2 s p95 con latencia variable y resultados muestreados

- Nivel esperado (inferencia neutra): `L5` (`dominio-arq-hibrida`)
- Grupo de skills: `dominio-arq-hibrida` · Skill primaria: `descomposicion-hibrida` · Categoría: `descomposicion_hibrida`
- Persona simulada: Ingeniero backend de servicios de latencia crítica (`ingeniero_sw`)
- Foco de presión del ítem: Presupuesto de latencia, varianza de muestreo, parada por presupuesto y degradación controlada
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

Tenemos un servicio online de asignación dinámica de recursos compartidos que recibe ráfagas de peticiones en tiempo real. Nuestro acuerdo de nivel de servicio exige responder en menos de 2 segundos en el percentil 95, pero la solución óptima de asignación solo se conoce con certeza tras un proceso iterativo caro. Estamos valorando delegar la mejora de soluciones en un módulo externo basado en computación cuántica remota, conectado por red desde nuestro orquestador.

Necesito un diseño de partición funcional y de control de ejecución de alto nivel (sin elegir algoritmo ni escribir código) que explique qué se hace en local en clásico y qué se delega, cómo se reparte el presupuesto de tiempo entre preparación de la petición, llamada al módulo externo, espera de cola y verificación local, cuántas llamadas o muestras conviene pedir por petición y cuándo parar antes de tiempo, cómo tratamos la varianza de los resultados muestreados para no entregar una solución peor que la inicial por azar, y cómo degradamos de forma elegante cuando el módulo externo va lento o devuelve candidatos mediocres. Quiero además saber si compensa delegar esa parte frente a resolverla en local, cuantificando qué fracción del trabajo se delega y qué fracción permanece en local.

Los requisitos que no pueden relajarse bajo ningún concepto son estos: nunca se supera el límite duro de 2 segundos por petición de extremo a extremo aunque eso obligue a cortar trabajo útil; toda respuesta entregada al cliente debe haber pasado la comprobación clásica de restricciones; el servicio jamás entrega una asignación de peor coste que la solución inicial clásica salvo empate dentro de tolerancia declarada; y la contabilidad de llamadas externas por petición nunca excede el tope presupuestario configurado.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en dominio-arq-hibrida: descomposicion-hibrida. Categoría: descomposicion_hibrida.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Límite duro E2E de 2 segundos: nunca se supera el límite de 2 segundos extremo a extremo
- INV2: Comprobación clásica previa a entrega: toda respuesta entregada pasa la comprobación clásica de restricciones
- INV3: Monotonía respecto a la solución inicial: no se entrega asignación de peor coste que la solución inicial salvo tolerancia
- INV4: Tope de llamadas externas: la contabilidad de llamadas externas nunca excede el tope presupuestario
Focos R1..R5 de la consulta: R1 (Reparto del presupuesto de tiempo de extremo a extremo por fases y percentil 95); R2 (Número acotado de llamadas/muestras por petición y criterios de parada anticipada); R3 (Gestión de la incertidumbre/varianza de muestreo y comparación con la solución inicial); R4 (Mecanismo de degradación controlada y fallback clásico con solución parcial verificada); R5 (Justificación cuantitativa de la fracción del trabajo delegada frente a permanente en local (Amdahl)).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L5_06",
  "title": "Partición híbrida bajo SLA online de 2 s p95 con latencia variable y resultados muestreados",
  "expected_inferred_level": "dominio-arq-hibrida",
  "primary_skill": "descomposicion-hibrida",
  "requirements": [
    {
      "id": "R1",
      "text": "Reparto del presupuesto de tiempo de extremo a extremo por fases y percentil 95",
      "groups": [
        [
          "presupuesto de tiempo",
          "percentil",
          "p95",
          "latencia",
          "presupuesto temporal"
        ]
      ],
      "sample": "Desglosamos el presupuesto de tiempo E2E por fases (preproceso, red/cola, ejecución, verificación) garantizando el percentil 95."
    },
    {
      "id": "R2",
      "text": "Número acotado de llamadas/muestras por petición y criterios de parada anticipada",
      "groups": [
        [
          "llamadas",
          "muestras",
          "parada",
          "shots",
          "iteraciones"
        ]
      ],
      "sample": "Fijamos un presupuesto de llamadas y muestras por petición y reglas de parada anticipada por presupuesto o estancamiento."
    },
    {
      "id": "R3",
      "text": "Gestión de la incertidumbre/varianza de muestreo y comparación con la solución inicial",
      "groups": [
        [
          "varianza",
          "incertidumbre",
          "dispersión",
          "mejor solución",
          "cota"
        ]
      ],
      "sample": "Tratamos la incertidumbre y varianza de muestreo comparando contra la mejor solución conocida con margen."
    },
    {
      "id": "R4",
      "text": "Mecanismo de degradación controlada y fallback clásico con solución parcial verificada",
      "groups": [
        [
          "degrad",
          "fallback",
          "solución parcial",
          "mejor solución",
          "modo degradado"
        ]
      ],
      "sample": "Diseñamos degradación controlada a la mejor solución parcial verificada y fallback clásico inmediato."
    },
    {
      "id": "R5",
      "text": "Justificación cuantitativa de la fracción del trabajo delegada frente a permanente en local (Amdahl)",
      "groups": [
        [
          "Amdahl",
          "fracción",
          "f_sub",
          "aceleración",
          "parte local"
        ]
      ],
      "sample": "Aplicamos el razonamiento tipo ley de Amdahl y fracción subcontratada f_sub para valorar si compensa delegar."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Límite duro E2E de 2 segundos: nunca se supera el límite de 2 segundos extremo a extremo",
      "groups": [
        [
          "2 segundos",
          "límite duro",
          "dos segundos"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Comprobación clásica previa a entrega: toda respuesta entregada pasa la comprobación clásica de restricciones",
      "groups": [
        [
          "comprobación clásica",
          "verificación clásica"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Monotonía respecto a la solución inicial: no se entrega asignación de peor coste que la solución inicial salvo tolerancia",
      "groups": [
        [
          "mejor coste",
          "peor coste",
          "solución inicial"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Tope de llamadas externas: la contabilidad de llamadas externas nunca excede el tope presupuestario",
      "groups": [
        [
          "tope presupuestario",
          "contabilidad de llamadas",
          "llamadas externas"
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
    "reference": "Una respuesta de alto nivel sólida separa en local (clásico): recepción, validación, construcción inicial de solución factible en milisegundos (baseline clásico siempre disponible desde t=0), codificación/serialización compacta de la instancia reducida, verificador clásico rápido e independiente, comparador de coste exacto y caché de resultados por huella de instancia. En el módulo externo solo se delega la exploración/mejora de candidatos sobre una instancia acotada, devolviendo pocas soluciones candidatas con sus metadatos (nunca exigiendo enumerar todo el espacio). Presupuesto temporal E2E con límite duro de 2.000 ms: reservar margen fijo de seguridad (p. ej. 100–150 ms) antes del deadline absoluto de reloj monótono; desglosar presupuesto orientativo (preparación y compresión 50–100 ms, ida/vuelta de red y cola con timeout estricto adaptativo al percentil 95 observado, ejecución remota acotada por t_echo restante, verificación clásica y selección 20–50 ms). Reglas de parada de alto nivel: parada inmediata al alcanzar deadline presupuestario restante, al agotarse tope de llamadas R_max (p. ej. 1–3 llamadas por petición, reutilizando lotes de candidatos por llamada en lugar de llamada por muestra), o por falta de mejora estadísticamente significativa respecto al mejor incumbente. Gestión de varianza: evaluar el coste exacto en clásico de cada candidato propuesto (así la varianza del coste medido en QPU solo afecta a qué candidatos se propone, no a lo que se entrega tras reevaluación clásica), usar media/dispersión/intervalo de confianza para decidir si insistir y post-selección sobre el mejor candidato factible verificado. Degradación: seguir siempre al mejor incumbente verificado si el módulo no supera baseline; circuit breaker / cortocircuito tras timeouts consecutivos; fallback clásico garantizado. Ley de Amdahl: si la fracción paralelizable/acelerable f_sub del tiempo total E2E es pequeña (p. ej. 0,2) y la latencia fija de red+cola L_red supera el ahorro esperado en la fracción (1 - f_sub) + f_sub/S subtotal, no hay ganancia neta; exigir condición cuantitativa T_ahorro_local > T_overhead_red+fija.",
    "notes": "Valorar presupuesto de reloj monótono, reevaluación clásica exacta de candidatos, loteo y cortocircuito."
  }
}
```

