---
name: 08-frontera-datos-densos-matrices
id: L5_08
title: Frontera de datos densos y voluminosos: qué cruza entre el sistema clásico y el módulo cuántico
level: L5
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L5 y la respuesta técnica de dominio-arq-hibrida para este caso sobre Frontera de datos densos y voluminosos: qué cruza entre el sistema clásico y el módulo cuántico.
metadata:
  logical_id: interaction.l5.frontera-datos-densos-matrices
  abstraction_level: L5
  group: dominio-arq-hibrida
  primary_skill: descomposicion-hibrida
  category: descomposicion_hibrida
  persona: experto_qc
  persona_label: Arquitecto principal de interfaces clásico-cuánticas
  stress_focus: Cuello de botella de frontera de datos - volumen de entrada/salida por llamada, matrices densas y muestreo
---


# Frontera de datos densos y voluminosos: qué cruza entre el sistema clásico y el módulo cuántico

- Nivel esperado (inferencia neutra): `L5` (`dominio-arq-hibrida`)
- Grupo de skills: `dominio-arq-hibrida` · Skill primaria: `descomposicion-hibrida` · Categoría: `descomposicion_hibrida`
- Persona simulada: Arquitecto principal de interfaces clásico-cuánticas (`experto_qc`)
- Foco de presión del ítem: Cuello de botella de frontera de datos: volumen de entrada/salida por llamada, matrices densas y muestreo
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

Estamos evaluando un flujo híbrido para un problema de física aplicada en el que, en cada paso de un ciclo clásico de simulación, aparece una matriz real simétrica muy grande (del orden de decenas de miles de filas y columnas, aproximadamente 40.000 × 40.000) con valores reales en casi todas sus posiciones, es decir, prácticamente densa. Nuestro software actual guarda estas matrices en disco en doble precisión y las procesa en clúster clásico con muchas CPUs y bastante memoria.

Un proveedor externo nos propone enviar la matriz a su servicio cuántico en cada iteración para «acelerar el paso central». Antes de firmar nada quiero entender la frontera de datos: cuánta información tendría que salir de nuestro clúster clásico y entrar al dispositivo cuántico en cada llamada, cuánto cuesta esa transferencia y preparación en comparación con lo que cuesta el propio cálculo, cuántas llamadas necesitaríamos por cada paso de nuestra simulación y, sobre todo, qué nos devuelven al final (si hay que leer la distribución completa de miles o millones de resultados medidos para reconstruir lo que necesitamos, o si basta con devolver una cantidad muy compacta). También quiero saber qué preguntas críticas hay que hacerle al proveedor antes de seguir.

Para no engañarnos con cifras incompletas fijo cuatro condiciones: toda estimación de tiempo debe contar los bytes movidos en red y escritos en disco al doble precisión actual; no se acepta suponer una memoria cuántica mágica gratuita sin declarar su coste de carga y su latencia como supuesto explícito; ningún esquema de salida puede presuponer que leer todas las probabilidades de salida es instantáneo; y la comparación debe hacerse contra la librería algebraica clásica ya optimizada de nuestro clúster.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en dominio-arq-hibrida: descomposicion-hibrida. Categoría: descomposicion_hibrida.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Contabilidad real de bytes: toda estimación de tiempo cuenta los bytes movidos en red y escritos en disco en doble precisión
- INV2: Nada de carga gratuita implícita: no se supone memoria cuántica gratuita sin declarar coste de carga y latencia como supuesto explícito
- INV3: Lectura honesta de salidas: ningún esquema presupone que leer todas las probabilidades de salida es instantáneo
- INV4: Comparación con librería clásica optimizada: la comparación se hace contra la librería algebraica clásica ya optimizada del clúster
Focos R1..R5 de la consulta: R1 (Volumen de datos de entrada por llamada (tamaño en bytes de matrices densas O(N²) y transferencia de red)); R2 (Coste de preparación/carga de la información frente al coste del cómputo central y supuestos sobre memoria de carga); R3 (Volumen y estructura de la salida: lectura de muchas probabilidades frente a devolución de valor escalar agregado compacto); R4 (Número de llamadas y repeticiones de medida necesarios por paso y por ciclo completo); R5 (Preguntas críticas al proveedor y comparación contra la librería clásica optimizada del clúster).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L5_08",
  "title": "Frontera de datos densos y voluminosos: qué cruza entre el sistema clásico y el módulo cuántico",
  "expected_inferred_level": "dominio-arq-hibrida",
  "primary_skill": "descomposicion-hibrida",
  "requirements": [
    {
      "id": "R1",
      "text": "Volumen de datos de entrada por llamada (tamaño en bytes de matrices densas O(N²) y transferencia de red)",
      "groups": [
        [
          "bytes",
          "volumen",
          "transferencia",
          "matriz",
          "densa"
        ]
      ],
      "sample": "Cuantificamos el volumen de entrada en bytes (matriz densa O(N²) a doble precisión) y el tiempo de transferencia por red."
    },
    {
      "id": "R2",
      "text": "Coste de preparación/carga de la información frente al coste del cómputo central y supuestos sobre memoria de carga",
      "groups": [
        [
          "preparación",
          "carga",
          "memoria",
          "supuesto",
          "estado"
        ]
      ],
      "sample": "Comparamos carga y preparación con el núcleo y declaramos explícitos los supuestos de memoria y carga."
    },
    {
      "id": "R3",
      "text": "Volumen y estructura de la salida: lectura de muchas probabilidades frente a devolución de valor escalar agregado compacto",
      "groups": [
        [
          "salida",
          "probabilidades",
          "amplitudes",
          "escalar",
          "compact"
        ]
      ],
      "sample": "Comparamos leer miles/millones de amplitudes o probabilidades frente a devolver un resultado escalar agregado compacto."
    },
    {
      "id": "R4",
      "text": "Número de llamadas y repeticiones de medida necesarios por paso y por ciclo completo",
      "groups": [
        [
          "llamadas",
          "repeticiones",
          "muestras",
          "shots",
          "iteraciones"
        ]
      ],
      "sample": "Estimamos llamadas y repeticiones de medida necesarias por paso y por ciclo completo."
    },
    {
      "id": "R5",
      "text": "Preguntas críticas al proveedor y comparación contra la librería clásica optimizada del clúster",
      "groups": [
        [
          "preguntas",
          "proveedor",
          "librería clásica",
          "clúster",
          "cota"
        ]
      ],
      "sample": "Listamos preguntas críticas al proveedor y comparamos contra la librería clásica optimizada del clúster."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Contabilidad real de bytes: toda estimación de tiempo cuenta los bytes movidos en red y escritos en disco en doble precisión",
      "groups": [
        [
          "bytes",
          "disco"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Nada de carga gratuita implícita: no se supone memoria cuántica gratuita sin declarar coste de carga y latencia como supuesto explícito",
      "groups": [
        [
          "coste de carga",
          "supuesto explícito"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Lectura honesta de salidas: ningún esquema presupone que leer todas las probabilidades de salida es instantáneo",
      "groups": [
        [
          "probabilidades de salida",
          "instantáneo"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Comparación con librería clásica optimizada: la comparación se hace contra la librería algebraica clásica ya optimizada del clúster",
      "groups": [
        [
          "librería algebraica clásica",
          "optimizada"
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
    "reference": "Cálculo de orden de magnitud y frontera de E/S imprescindibles: N = 40.000 filas/columnas, matriz densa N² = 1,6·10^9 elementos; en doble precisión (8 bytes/elemento) son 1,6·10^9 × 8 = 12,8·10^9 bytes ≈ 12,8 GB (≈ 11,92 GiB) por matriz. En cada paso del ciclo clásico: escribir/leer de disco aunque sea NVMe a 5–20 GB/s efectivos supone ~0,6–2,5 s solo de disco, y enviar 12,8 GB por red a 1 Gbps (~0,11 GB/s útiles) son ~115 s; a 10 Gbps (~1 GB/s útiles) ~13 s; a 100 Gbps (~11 GB/s efectivos) ~1,2 s, todo ello antes de computar nada, repitiéndose por cada matriz nueva del ciclo. Si la matriz se reutiliza con solo cambios pequeños o baja rango o cambios incrementales de pocos elementos, se debe enviar solo el delta (pregunta crítica al proveedor: ¿hay estructura reutilizable, sparsity oculta, bloques, cambios bajo rango o simetría adicional explotable en clásico?). Carga/preparación de estado cuántico de un vector denso de dimensión 40.000 requiere idealmente ⌈log2(40.000)⌉ = 16 qubits lógicos de estado, pero preparar un estado arbitrario denso cuesta O(2^n) = O(N) operaciones (hasta ~40.000 amplitudes → decenas/cientos de miles de rotaciones con corrección/síntesis), más O(N²) si la entrada es una matriz densa completa que hay que orquestar: la preparación puede dominar o igualar el cálculo. Incluso si una carga tipo memoria cuántica eficiente existiera (declararla solo como supuesto condicional con latencia real de memoria y acceso ancho de banda, jamás gratis), habría que verificar condiciones de acceso a subíndices en O(log N). Salida: medir un estado da una cadena de bits, no amplitudes: para reconstruir un vector denso de 40.000 amplitudes complejas hacen falta tomografía o ~O(N) a O(N²) muestras según estimación (y error estadístico que escala ~1/√M muestras); si la matriz de salida se materializa densa serían otros ~12,8 GB que devolver. En cambio, si el objetivo físico de la simulación es un valor escalar agregado (p. ej. valor esperado ⟨v|M|v⟩, autovalor dominante, traza ponderada, resolvente escalar a una energía dada), la salida es de pocos números (kilobytes) y la interfaz puede tener sentido solo si el estado de salida no necesita reconstruirse entero. Llamadas por paso: si se requieren k pasos internos (búsqueda, refinamiento, iteraciones de subespacio) × M_obs cantidades a estimar × S repeticiones por cantidad, número de ejecuciones crece multiplicativamente. Exigir benchmark contra librería algebraica clásica optimizada (BLAS/LAPACK acelerada en CPUs/GPUs del clúster, multi-GPU con NVLink) midiendo E2E con I/O y energía/coste. Recomendación clara: para matrices genéricas densas de 40.000 × 40.000 que deban cruzar la red enteras y cuya salida densa deba volver entera, arquitectura normalmente No-Go salvo propiedad estructural fuerte no explotada aún en clásico y salida escalar compacta.",
    "notes": "Debe cuantificar ~12,8 GB (1,6e9 × 8 B), discutir carga O(N) y salida no instantánea (amplitudes vs escalar agregado)."
  }
}
```

