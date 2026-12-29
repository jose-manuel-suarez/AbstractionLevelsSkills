---
name: 05-planificacion-seis-pasos-erp
id: L5_05
title: Planificación de 6 pasos conectada a ERP/CRM: qué parte, si acaso, va a un chip cuántico
level: L5
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L5 y la respuesta técnica de dominio-arq-hibrida para este caso sobre Planificación de 6 pasos conectada a ERP/CRM: qué parte, si acaso, va a un chip cuántico.
metadata:
  logical_id: interaction.l5.planificacion-seis-pasos-erp
  abstraction_level: L5
  group: dominio-arq-hibrida
  primary_skill: descomposicion-hibrida
  category: descomposicion_hibrida
  persona: novato
  persona_label: Analista de procesos industriales sin experiencia en arquitectura cuántica
  stress_focus: Partición funcional de un flujo de 6 pasos respondiendo si todo va al chip cuántico
---


# Planificación de 6 pasos conectada a ERP/CRM: qué parte, si acaso, va a un chip cuántico

- Nivel esperado (inferencia neutra): `L5` (`dominio-arq-hibrida`)
- Grupo de skills: `dominio-arq-hibrida` · Skill primaria: `descomposicion-hibrida` · Categoría: `descomposicion_hibrida`
- Persona simulada: Analista de procesos industriales sin experiencia en arquitectura cuántica (`novato`)
- Foco de presión del ítem: Partición funcional de un flujo de 6 pasos respondiendo si todo va al chip cuántico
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

En nuestra planta planificamos el mantenimiento y las rutas de servicio en un proceso de seis pasos que hoy hacemos con el ERP, el CRM y hojas de cálculo: 1) recoger las solicitudes de servicio y averías del día desde el CRM; 2) filtrar y limpiar datos erróneos o duplicados y cruzarlos con piezas disponibles del ERP; 3) decidir qué técnicos y vehículos cubren cada grupo de intervenciones en las próximas 72 horas; 4) ordenar las visitas de cada ruta para minimizar desplazamientos respetando prioridades; 5) revisar manualmente los casos conflictivos con los jefes de taller y publicar el plan definitivo en el ERP; y 6) durante el día reasignar sobre la marcha cuando surge una avería urgente o un técnico se pone enfermo.

Nuestro director me pregunta si podemos «meter todo ese proceso dentro del chip cuántico», y yo no sé responderle. ¿Puedes explicarme si tiene sentido meterlo todo o solo una parte, y exactamente qué parte y por qué? Necesito un mapa claro por etapas diciendo qué hace cada etapa, quién la ejecuta (sistema clásico existente, componente clásico nuevo, bloque candidato a cómputo cuántico o proceso híbrido iterativo coordinado desde clásico), qué tipo de tarea funcional es la candidata sin elegir todavía algoritmo concreto, qué información tendría que salir hacia fuera y volver a entrar, y cómo controlamos los errores.

Los jefes de taller me han marcado cuatro límites que no se tocan: el plan publicado en el ERP siempre lo valida un sistema clásico propio; una intervención urgente de seguridad tiene prioridad absoluta sobre cualquier optimización de coste; ningún técnico puede estar asignado a dos visitas a la misma hora; y si el servicio externo tarda o falla, el plan del día se publica igualmente con la solución clásica habitual.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en dominio-arq-hibrida: descomposicion-hibrida. Categoría: descomposicion_hibrida.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Validación previa a publicación en ERP: el plan publicado siempre lo valida un sistema clásico propio
- INV2: Prioridad absoluta de seguridad: una intervención urgente de seguridad prima sobre cualquier ahorro de coste
- INV3: No solape de técnicos: ningún técnico queda asignado a dos visitas en la misma franja horaria
- INV4: Publicación garantizada con fallback: si el servicio externo tarda o falla, el plan del día se publica con la solución clásica habitual
Focos R1..R5 de la consulta: R1 (Respuesta explícita a si todo el proceso va al chip o solo una parte y justificación); R2 (Descomposición por etapas F# con propietario tecnológico lógico (clásica, candidata o híbrida)); R3 (Identificación de la tarea candidata descrita por tipo funcional abstracto sin algoritmo fijado); R4 (Intercambio de datos que cruzan la frontera clásico-cuántica y pre/postproceso); R5 (Verificación clásica, prioridad de urgencias y fallback operativo ante fallo o latencia).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L5_05",
  "title": "Planificación de 6 pasos conectada a ERP/CRM: qué parte, si acaso, va a un chip cuántico",
  "expected_inferred_level": "dominio-arq-hibrida",
  "primary_skill": "descomposicion-hibrida",
  "requirements": [
    {
      "id": "R1",
      "text": "Respuesta explícita a si todo el proceso va al chip o solo una parte y justificación",
      "groups": [
        [
          "todo",
          "solo una parte",
          "no todo",
          "parte",
          "chip"
        ]
      ],
      "sample": "Aclaramos que no todo el proceso va al chip: solo una parte funcional acotada es tarea candidata."
    },
    {
      "id": "R2",
      "text": "Descomposición por etapas F# con propietario tecnológico lógico (clásica, candidata o híbrida)",
      "groups": [
        [
          "etapa",
          "F1",
          "F2",
          "propietario",
          "clásica"
        ]
      ],
      "sample": "Descomponemos en etapas F1..F6 con propietario lógico clásico, híbrido o candidato en cada etapa."
    },
    {
      "id": "R3",
      "text": "Identificación de la tarea candidata descrita por tipo funcional abstracto sin algoritmo fijado",
      "groups": [
        [
          "tarea candidata",
          "tipo funcional",
          "tipo de tarea",
          "combinatoria",
          "secuenciación",
          "asignación"
        ]
      ],
      "sample": "Caracterizamos la tarea candidata por su tipo funcional abstracto (asignación/secuenciación combinatoria) sin algoritmo."
    },
    {
      "id": "R4",
      "text": "Intercambio de datos que cruzan la frontera clásico-cuántica y pre/postproceso",
      "groups": [
        [
          "frontera",
          "entra",
          "sale",
          "preproceso",
          "postproceso",
          "interfaz"
        ]
      ],
      "sample": "Detallamos qué datos cruzan la frontera (preproceso y entrada compacta, postproceso y salida estructurada)."
    },
    {
      "id": "R5",
      "text": "Verificación clásica, prioridad de urgencias y fallback operativo ante fallo o latencia",
      "groups": [
        [
          "verificación clásica",
          "fallback",
          "urgencia",
          "prioridad",
          "degradación"
        ]
      ],
      "sample": "Integramos verificación clásica independiente, prioridad de urgencias y fallback operativo ante fallo."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Validación previa a publicación en ERP: el plan publicado siempre lo valida un sistema clásico propio",
      "groups": [
        [
          "sistema clásico",
          "ERP"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Prioridad absoluta de seguridad: una intervención urgente de seguridad prima sobre cualquier ahorro de coste",
      "groups": [
        [
          "urgente",
          "seguridad",
          "prioridad"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "No solape de técnicos: ningún técnico queda asignado a dos visitas en la misma franja horaria",
      "groups": [
        [
          "dos visitas",
          "misma hora",
          "solap",
          "superpuesta"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Publicación garantizada con fallback: si el servicio externo tarda o falla, el plan del día se publica con la solución clásica habitual",
      "groups": [
        [
          "plan del día",
          "solución clásica",
          "se publica",
          "falla"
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
    "reference": "Debe responder sin ambigüedad que NO conviene meter todo el proceso en un chip cuántico: la mayor parte del valor está en gestión de datos, reglas de negocio, integración ERP/CRM, validación de factibilidad y reacción a eventos, que ya están y deben permanecer en clásico. Solo un núcleo combinatorio acotado (principalmente el paso 3 de asignación técnico-vehículo-intervención en horizonte de 72 h y, acoplado o separado, el paso 4 de secuenciación de rutas por técnico, como problema de asignación con capacidad temporal y secuenciación con restricciones de ventanas) se postula como tarea candidata de optimización combinatoria, descrita por tipo funcional sin elegir QAOA/annealing/otros ni QUBO/Pauli. Descomposición en etapas F1..F6 con propietario lógico: F1 Ingesta CRM → propietario Clásica; F2 Limpieza, deduplicación y cruce de stock/piezas → Clásica; F3 Asignación de técnicos/vehículos a intervenciones → Híbrida iterativa (orquestador clásico construye instancia acotada, llama a módulo candidato, verifica y repara); F4 Secuenciación de visitas dentro de ruta → Clásica o candidata secundaria acotada según tamaño (dejar como decisión abierta justificada); F5 Revisión humana y publicación → Clásica (sistema clásico propio valida y publica en ERP); F6 Replanificación dinámica ante urgencias → Clásica orientada a eventos con prioridad absoluta de seguridad y reopt parcial solo si queda presupuesto de tiempo. Frontera de datos: qué cruza (instancia reducida y parametrizada: índices de tareas/técnicos, duraciones, capacidades, prioridades, costes estimados, límites horarios; sale solo asignación propuesta o secuencia de índices más métricas y flags de factibilidad/incertidumbre, nunca el ERP entero), preproceso y postproceso/reparación en clásico. Bucle externo clásico, presupuesto de llamadas/tiempo, fallback a la heurística habitual garantizada y trazabilidad.",
    "notes": "Clave: no meter ERP/CRM/hojas de cálculo ni el bucle completo en el chip; solo núcleo funcional acotado."
  }
}
```

