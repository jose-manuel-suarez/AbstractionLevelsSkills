---
name: 02-contrato-servicio-asignacion-neutral
id: L5_02
title: Contrato lógico de servicio neutral al proveedor para asignación de pedidos
level: L5
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L5 y la respuesta técnica de dominio-arq-hibrida para este caso sobre Contrato lógico de servicio neutral al proveedor para asignación de pedidos.
metadata:
  logical_id: interaction.l5.contrato-servicio-asignacion-neutral
  abstraction_level: L5
  group: dominio-arq-hibrida
  primary_skill: contrato-hibrido
  category: contrato_hibrido
  persona: ingeniero_sw
  persona_label: Arquitecta de software de plataforma logística
  stress_focus: Contrato lógico neutral al proveedor, errores, reintentos, fallback, versionado y puertos/adaptadores
---


# Contrato lógico de servicio neutral al proveedor para asignación de pedidos

- Nivel esperado (inferencia neutra): `L5` (`dominio-arq-hibrida`)
- Grupo de skills: `dominio-arq-hibrida` · Skill primaria: `contrato-hibrido` · Categoría: `contrato_hibrido`
- Persona simulada: Arquitecta de software de plataforma logística (`ingeniero_sw`)
- Foco de presión del ítem: Contrato lógico neutral al proveedor, errores, reintentos, fallback, versionado y puertos/adaptadores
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

Estoy diseñando la plataforma de asignación de pedidos de una red de distribución y necesito exponer esa capacidad como un servicio interno reutilizable por otros equipos. Hoy la ejecutaría un motor clásico de optimización en nuestro servidor, pero dentro de un año podríamos querer probar un backend cuántico en la nube sin tener que reescribir la lógica de negocio de los clientes del servicio.

Quiero que me propongas el contrato lógico de servicio completo y neutral respecto al proveedor tecnológico, explicando con qué estructura de puertos y adaptadores se materializaría en software sin mencionar librerías ni proveedores concretos. Necesito que detalles las entradas y sus precondiciones, las salidas y postcondiciones (incluyendo si la solución es factible, su incertidumbre y el estado de terminación), cómo se clasifican los errores no reintentables frente a los transitorios, qué política de timeouts y reintentos conviene, cómo funciona un fallback en cascada que devuelva exactamente el mismo esquema de respuesta, y cómo gestionamos versionado, idempotencia y trazabilidad de cada petición.

Los cuatro compromisos que este contrato tiene que garantizar sí o sí son los siguientes: toda respuesta se verifica en clásico antes de devolverse como factible; un mismo identificador de petición nunca produce efectos duplicados ni asignaciones contradictorias; cuando se agota el presupuesto de tiempo el servicio responde con el mejor fallback disponible en lugar de quedarse colgado; y cambiar el motor subyacente no modifica el esquema del contrato público.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en dominio-arq-hibrida: contrato-hibrido. Categoría: contrato_hibrido.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Verificación clásica obligatoria: toda solución se verifica en clásico antes de marcarse como factible
- INV2: Idempotencia y unicidad de efectos: un mismo identificador de petición no produce efectos duplicados ni asignaciones contradictorias
- INV3: Cumplimiento de presupuesto de tiempo con respuesta: al agotarse el tiempo el servicio responde con el mejor fallback disponible en lugar de quedarse colgado
- INV4: Estabilidad del contrato público: cambiar el motor subyacente no modifica el esquema del contrato público
Focos R1..R5 de la consulta: R1 (Entradas del servicio y precondiciones); R2 (Salidas, postcondiciones, factibilidad, incertidumbre y estado de terminación); R3 (Clasificación de errores no reintentables frente a transitorios, timeouts y reintentos); R4 (Fallback en cascada devolviendo el mismo esquema de respuesta); R5 (Versionado del contrato, idempotencia y arquitectura de puertos y adaptadores).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L5_02",
  "title": "Contrato lógico de servicio neutral al proveedor para asignación de pedidos",
  "expected_inferred_level": "dominio-arq-hibrida",
  "primary_skill": "contrato-hibrido",
  "requirements": [
    {
      "id": "R1",
      "text": "Entradas del servicio y precondiciones",
      "groups": [
        [
          "precondici",
          "entradas",
          "parámetros de entrada"
        ]
      ],
      "sample": "Detallamos las entradas del contrato de servicio y sus precondiciones de validación previa."
    },
    {
      "id": "R2",
      "text": "Salidas, postcondiciones, factibilidad, incertidumbre y estado de terminación",
      "groups": [
        [
          "postcondici",
          "salidas",
          "incertidumbre",
          "estado de terminación",
          "es_factible"
        ]
      ],
      "sample": "Especificamos salidas y postcondiciones con indicador de factibilidad verificada, incertidumbre y estado de terminación."
    },
    {
      "id": "R3",
      "text": "Clasificación de errores no reintentables frente a transitorios, timeouts y reintentos",
      "groups": [
        [
          "no reintentable",
          "transitori",
          "timeout",
          "reintentos",
          "backoff"
        ]
      ],
      "sample": "Clasificamos errores no reintentables y transitorios y definimos timeouts, reintentos con backoff y presupuesto."
    },
    {
      "id": "R4",
      "text": "Fallback en cascada devolviendo el mismo esquema de respuesta",
      "groups": [
        [
          "fallback",
          "cascada",
          "degradación"
        ]
      ],
      "sample": "Definimos un fallback en cascada que conmuta a motores clásicos devolviendo exactamente el mismo esquema."
    },
    {
      "id": "R5",
      "text": "Versionado del contrato, idempotencia y arquitectura de puertos y adaptadores",
      "groups": [
        [
          "versionad",
          "versión",
          "idempoten",
          "puertos",
          "adaptadores"
        ]
      ],
      "sample": "Fijamos versionado v1.0 del contrato lógico, idempotencia por clave de petición y puertos y adaptadores intercambiables."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Verificación clásica obligatoria: toda solución se verifica en clásico antes de marcarse como factible",
      "groups": [
        [
          "verific",
          "clásico"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Idempotencia y unicidad de efectos: un mismo identificador de petición no produce efectos duplicados ni asignaciones contradictorias",
      "groups": [
        [
          "idempoten",
          "identificador de petición",
          "efectos duplicados"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Cumplimiento de presupuesto de tiempo con respuesta: al agotarse el tiempo el servicio responde con el mejor fallback disponible en lugar de quedarse colgado",
      "groups": [
        [
          "presupuesto de tiempo",
          "fallback",
          "quedarse colgado"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Estabilidad del contrato público: cambiar el motor subyacente no modifica el esquema del contrato público",
      "groups": [
        [
          "esquema del contrato",
          "cambiar el motor",
          "neutral"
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
    "reference": "Una respuesta sobresaliente especifica un contrato lógico de servicio independiente del proveedor. Entradas con tipos lógicos y unidades: pedidos con demanda, ventana y prioridad, recursos con capacidad, matriz o función de coste, presupuesto de tiempo máximo (timeout_ms), presupuesto de calidad o umbral mínimo, semilla lógica, nivel de esfuerzo, clave de idempotencia e identificador de correlación; precondiciones explícitas (capacidades positivas, costes finitos, catálogo no vacío, esquema válido, ventana temporal coherente). Salidas: estado_terminacion (OPTIMO_VERIFICADO, FACTIBLE_MEJORADO, FACTIBLE_BASELINE, NO_FACTIBLE_COMPROBADO, TIMEOUT_CON_FALLBACK, ERROR_TRANSITORIO_AGOTADO), es_factible bool verificado en clásico, solucion lógica, valor_objetivo en EUR con desglose, metricas_calidad, incertidumbre/confianza (dispersión o intervalo de confianza cuando hay muestreo), origen_ejecucion (motor logico generico, nunca nombre de proveedor en la interfaz), version_contrato, hash de entrada y huella de configuración. Errores no reintentables (precondición incumplida, datos inconsistentes, infactibilidad estructural probada → 4xx equivalente lógico, sin reintento automático) frente a transitorios (red, cola saturada, límite de ritmo, servicio no disponible → backoff exponencial con jitter, máximo de reintentos dentro del timeout total del presupuesto). Fallback en cascada (motor principal → heurístico clásico rápido → solución voraz/solución previa factible) siempre verificado con el mismo verificador clásico y devolviendo el mismo esquema. Puertos de dominio (PuertoMotorAsignacion, PuertoVerificador, PuertoAlmacenTrazas) y adaptadores por tecnología (adaptador clásico actual, adaptador backend cuántico remoto futuro, adaptador simulador) inyectados por configuración, versionado semántico v1 con compatibilidad hacia atrás y cabecera de versión. Nada de SDK ni algoritmo prescrito.",
    "notes": "Valorar precondiciones/postcondiciones completas, idempotencia real, presupuesto de timeout global y adaptadores sin SDK."
  }
}
```

