---
name: 09-contrato-auditable-reproducible-intercambiable
id: L5_09
title: Contrato de servicio auditable, reproducible e intercambiable entre simulador, QPU y motor clásico
level: L5
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L5 y la respuesta técnica de dominio-arq-hibrida para este caso sobre Contrato de servicio auditable, reproducible e intercambiable entre simulador, QPU y motor clásico.
metadata:
  logical_id: interaction.l5.contrato-auditable-reproducible-intercambiable
  abstraction_level: L5
  group: dominio-arq-hibrida
  primary_skill: contrato-hibrido
  category: contrato_hibrido
  persona: ingeniero_sw
  persona_label: Ingeniero de plataforma y cumplimiento en sector regulado
  stress_focus: Auditabilidad, reproducibilidad de resultados probabilísticos, conmutación de motores y cancelación
---


# Contrato de servicio auditable, reproducible e intercambiable entre simulador, QPU y motor clásico

- Nivel esperado (inferencia neutra): `L5` (`dominio-arq-hibrida`)
- Grupo de skills: `dominio-arq-hibrida` · Skill primaria: `contrato-hibrido` · Categoría: `contrato_hibrido`
- Persona simulada: Ingeniero de plataforma y cumplimiento en sector regulado (`ingeniero_sw`)
- Foco de presión del ítem: Auditabilidad, reproducibilidad de resultados probabilísticos, conmutación de motores y cancelación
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

Nuestro banco quiere pilotear un servicio de optimización de carteras con un esquema híbrido, pero el departamento de auditoría interna ha puesto una condición: cualquier decisión que llegue a comité tiene que poder reconstruirse y justificarse meses después, aunque el cálculo se haya repartido entre un simulador local durante las pruebas y un ordenador cuántico real contratado en la nube para producción. Además, por contingencia regulatoria podemos tener que conmutar en menos de un minuto de un proveedor cuántico a otro o volver a un optimizador clásico sin parar el servicio de cara al comité.

Necesito que diseñes el contrato de servicio y el modelo de trazabilidad a nivel lógico, sin nombres de proveedores, librerías ni detalles de circuitos: campos del contrato de entrada y salida orientados a auditoría, cadena de trazabilidad que conecte la petición de negocio con los datos usados, la configuración lógica, los resúmenes estadísticos del muestreo y la decisión final tomada por el banco, y cómo definimos reproducibilidad cuando el proceso es probabilístico por naturaleza (no basta con pedir «misma semilla» y ya está). Explica también cómo debe funcionar la conmutación en caliente entre motores mediante adaptadores, la cancelación asíncrona de trabajos ya enviados y la idempotencia de reintentos.

Los compromisos que no pueden romperse son estos: toda decisión almacenada incluye la evidencia de verificación clásica de factibilidad y de cumplimiento de límites regulatorios; ningún motor puede devolver una cifra de retorno o riesgo sin acompañarla de su incertidumbre o intervalo de confianza; la identidad del motor y la configuración lógica completa quedan registradas aunque el cliente del servicio no las vea en su interfaz funcional; y cancelar una petición de negocio impide que un resultado tardío se aplique al comité.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en dominio-arq-hibrida: contrato-hibrido. Categoría: contrato_hibrido.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Evidencia clásica de factibilidad y regulación: toda decisión guardada incluye evidencia de verificación clásica
- INV2: Incertidumbre obligatoria en cifras: ningún retorno o riesgo sin incertidumbre o intervalo de confianza
- INV3: Registro íntegro de motor y configuración lógica: motor y configuración lógica quedan registrados en auditoría
- INV4: Cancelación efectiva sobre resultados tardíos: cancelar una petición impide aplicar un resultado tardío al comité
Focos R1..R5 de la consulta: R1 (Campos de contrato de entrada y salida orientados a auditoría y cumplimiento); R2 (Cadena completa de trazabilidad desde petición de negocio hasta decisión del comité); R3 (Reproducibilidad estadística en procesos probabilísticos más allá de repetir semilla (distribución, media, IC95, tolerancia)); R4 (Conmutación en caliente entre simulador, QPU o motor clásico mediante adaptadores neutros y registro del motor); R5 (Cancelación asíncrona con invalidación de resultados tardíos e idempotencia de reintentos).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L5_09",
  "title": "Contrato de servicio auditable, reproducible e intercambiable entre simulador, QPU y motor clásico",
  "expected_inferred_level": "dominio-arq-hibrida",
  "primary_skill": "contrato-hibrido",
  "requirements": [
    {
      "id": "R1",
      "text": "Campos de contrato de entrada y salida orientados a auditoría y cumplimiento",
      "groups": [
        [
          "auditor",
          "campos",
          "entrada",
          "salida"
        ]
      ],
      "sample": "Definimos campos de entrada y salida del contrato orientados a auditoría y cumplimiento."
    },
    {
      "id": "R2",
      "text": "Cadena completa de trazabilidad desde petición de negocio hasta decisión del comité",
      "groups": [
        [
          "trazabilidad",
          "petición de negocio",
          "hash",
          "decisión"
        ]
      ],
      "sample": "Establecemos la cadena de trazabilidad desde la petición de negocio y el hash de datos hasta la decisión."
    },
    {
      "id": "R3",
      "text": "Reproducibilidad estadística en procesos probabilísticos más allá de repetir semilla (distribución, media, IC95, tolerancia)",
      "groups": [
        [
          "reproducib",
          "semilla",
          "intervalo de confianza",
          "IC95",
          "distribución"
        ]
      ],
      "sample": "Definimos reproducibilidad estadística mediante distribución, media, dispersión e intervalo de confianza, no solo semilla."
    },
    {
      "id": "R4",
      "text": "Conmutación en caliente entre simulador, QPU o motor clásico mediante adaptadores neutros y registro del motor",
      "groups": [
        [
          "adaptadores",
          "conmutación",
          "intercambiable",
          "motor"
        ]
      ],
      "sample": "Implementamos conmutación en caliente mediante adaptadores neutros con registro del motor ejecutor."
    },
    {
      "id": "R5",
      "text": "Cancelación asíncrona con invalidación de resultados tardíos e idempotencia de reintentos",
      "groups": [
        [
          "cancelación",
          "tardío",
          "idempoten",
          "cancelar"
        ]
      ],
      "sample": "Diseñamos cancelación asíncrona que invalida resultados tardíos junto con idempotencia de reintentos."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Evidencia clásica de factibilidad y regulación: toda decisión guardada incluye evidencia de verificación clásica",
      "groups": [
        [
          "verificación clásica",
          "límites regulatorios"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Incertidumbre obligatoria en cifras: ningún retorno o riesgo sin incertidumbre o intervalo de confianza",
      "groups": [
        [
          "incertidumbre",
          "intervalo de confianza"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Registro íntegro de motor y configuración lógica: motor y configuración lógica quedan registrados en auditoría",
      "groups": [
        [
          "configuración lógica",
          "identidad del motor"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Cancelación efectiva sobre resultados tardíos: cancelar una petición impide aplicar un resultado tardío al comité",
      "groups": [
        [
          "resultado tardío",
          "cancelar"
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
    "reference": "Contrato lógico de servicio con dos caras: vista funcional neutral hacia el cliente de negocio (id_peticion_negocio, payload_lógico con cartera/límites en EUR, restricciones regulatorias codificadas como reglas lógicas, presupuesto_tiempo_ms, criterio_calidad_solicitado, idempotency_key, política de servicio solicitada) y sobre de auditoría inmutable interno firmado (envelope_audit) que no filtra detalles al cliente si la política lo exige pero queda persistido. Cadena de trazabilidad: id_peticion_negocio y trace_id → hash canónico SHA-256 de datos de entrada y versión del catálogo/dataset de mercado y timestamp de corte → configuración lógica versionada (contrato_semver, política_orquestacion, parámetros de esfuerzo, semilla_lógica declarada, nivel de precisión solicitado, límites de post-selección) → identidad lógica y técnica del ejecutor registrada (clase de motor: simulador_clasico / backend_cuantico_remoto / optimizador_clasico, adaptador_id y versión del adaptador, endpoint lógico o etiqueta de entorno interna sin exponer credenciales) → resumen estadístico crudo (n_ejecuciones_validas, n_muestras, tasa de validez bruta p_valid antes de reparación, distribución empírica resumida de coste/energía: media, mediana, SD, percentiles p5/p50/p95, intervalo de confianza al 95 % calculado con método declarado, incertidumbre absoluta y relativa) → evidencia del verificador clásico (hash de la versión del verificador, lista de reglas comprobadas con resultado bool, límites regulatorios evaluados, factibilidad exacta en EUR y tolerancias) → decisión final del comité (candidato seleccionado, motivo de selección frente a alternativas, actor/regla que aprobó, timestamp). Reproducibilidad probabilística: distinguir reproducibilidad bitwise (solo en simulador determinista con semilla, mismo binario y misma config lógica) de reproducibilidad estadística/funcional (misma distribución de decisión dentro de tolerancia ε sobre métricas de coste y tasa de factibilidad, intervalos de confianza solapados según test estadístico acordado, repetibilidad bajo mismo número de muestras; semilla en hardware real no garantiza mismos shots por fluctuaciones de calibración, drift del dispositivo y colas). Conmutación en caliente: puerto lógico MotorOptimizacion con adaptadores por ejecutor (AdaptadorSimulador, AdaptadorBackendRemoto, AdaptadorClasicoLocal), tabla de conmutación por configuración versionada y feature flag atómico, conmutación en <60 s con drenado o cancelación controlada de trabajos en vuelo y validación de paridad de contrato (mismos campos y mismas reglas de verificación clásica en todos los adaptadores). Cancelación asíncrona: API cancelar(id_peticion) → estado CANCELADA con token de cancelación que el orquestador comprueba antes de aceptar cualquier resultado tardío (fencing token / generación monótona de petición: un resultado que llegue con generación antigua o tras cancelación se archiva como descartado, nunca se entrega al comité). Idempotencia: misma idempotency_key y hash de payload → misma petición lógica, deduplicación en almacén transaccional y no doble cargo/ejecución lógica.",
    "notes": "Destacar fencing/generación frente a resultados tardíos, reproducibilidad estadística vs bitwise y hash de datos/verificador."
  }
}
```

