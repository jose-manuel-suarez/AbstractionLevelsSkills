---
name: 06-deteccion-anomalias-kernel-variacional
id: L4_06
title: Detección de anomalías en 12 sensores con solo 5 % de etiquetas positivas
level: L4
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L4 y la respuesta técnica de algoritmos-patrones para este caso sobre Detección de anomalías en 12 sensores con solo 5 % de etiquetas positivas.
metadata:
  logical_id: interaction.l4.deteccion-anomalias-kernel-variacional
  abstraction_level: L4
  group: algoritmos-patrones
  primary_skill: seleccion-familia
  category: seleccion_familia
  persona: novato
  persona_label: Responsable junior de mantenimiento predictivo
  stress_focus: Selección entre kernel cuántico+SVM clásico, VQC y baseline clásico RBF en desbalanceo fuerte
---


# Detección de anomalías en 12 sensores con solo 5 % de etiquetas positivas

- Nivel esperado (inferencia neutra): `L4` (`algoritmos-patrones`)
- Grupo de skills: `algoritmos-patrones` · Skill primaria: `seleccion-familia` · Categoría: `seleccion_familia`
- Persona simulada: Responsable junior de mantenimiento predictivo (`novato`)
- Foco de presión del ítem: Selección entre kernel cuántico+SVM clásico, VQC y baseline clásico RBF en desbalanceo fuerte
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

En nuestra planta leemos 12 sensores analógicos (temperatura, vibración, presión...) y hemos etiquetado 600 episodios históricos, pero solo el 5 % son anomalías reales (unos 30 casos positivos y 570 normales). Queremos un clasificador que detecte anomalías y un proveedor nos insiste en que «un clasificador cuántico» va a ser mejor.

Necesito que me ayudes a decidir con criterio técnico, explicado para alguien que sabe de sensores pero poca cosa de algoritmos: (1) qué familia algorítmica recomiendas entre kernel cuántico + SVM clásico (máquina de vectores de soporte), clasificador variacional VQC (circuito variacional entrenado con pérdida) y un baseline clásico potente (SVM con kernel RBF o gradient boosting), con motivos de elección y descarte; (2) cómo se codifican nuestras 12 variables continuas de sensor (escalado/estandarización previa, codificación angular con 12 qubits u otra, mapa de características/feature map); (3) cómo tratar el desequilibrio 5 % frente a 95 % (pesos de clase, umbral de decisión, función de pérdida) sin hacer trampas con los datos; (4) esquema de validación cruzada y pseudocódigo en bloque ```pseudocodigo del entrenamiento/evaluación híbrido; y (5) qué métrica mirar (precision, recall, F1 de la clase minoritaria, matriz de confusión) y qué riesgo hay de sobreajuste con solo 30 positivos.

Restricciones que debemos cumplir sí o sí: F1 de la clase minoritaria de al menos 0.70 en validación para considerar útil el modelo; exactamente la misma partición estratificada train/validación/test para todos los modelos comparados; el conjunto test queda intacto y solo se toca para la evaluación final; y tiempo máximo de entrenamiento de 2 horas de reloj en nuestra infraestructura actual.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en algoritmos-patrones: seleccion-familia. Categoría: seleccion_familia.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Objetivo de calidad: F1 minoritaria >= 0.70 en validación
- INV2: Particiones comunes: misma partición estratificada train/val/test para todos
- INV3: Protección del test: conjunto test intacto salvo evaluación final
- INV4: Presupuesto de entrenamiento: tiempo máximo de 2 horas
Focos R1..R5 de la consulta: R1 (Familia elegida y comparación kernel cuántico+SVM, VQC y baseline clásico (RBF/GB)); R2 (Codificación de las 12 variables continuas (escalado, feature map, qubits)); R3 (Tratamiento del desequilibrio 5 % / 95 % (pesos de clase, pérdida, umbral)); R4 (Validación cruzada y pseudocódigo del flujo de entrenamiento y evaluación); R5 (Métricas apropiadas (F1 minoritaria, matriz de confusión) y riesgo de sobreajuste con 30 positivos).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L4_06",
  "title": "Detección de anomalías en 12 sensores con solo 5 % de etiquetas positivas",
  "expected_inferred_level": "algoritmos-patrones",
  "primary_skill": "seleccion-familia",
  "requirements": [
    {
      "id": "R1",
      "text": "Familia elegida y comparación kernel cuántico+SVM, VQC y baseline clásico (RBF/GB)",
      "groups": [
        [
          "kernel",
          "svm",
          "vqc",
          "rbf",
          "gradient boosting",
          "clásico"
        ]
      ],
      "sample": "Comparamos kernel cuántico con SVM clásico, VQC variacional y baseline clásico SVM-RBF."
    },
    {
      "id": "R2",
      "text": "Codificación de las 12 variables continuas (escalado, feature map, qubits)",
      "groups": [
        [
          "12 qubits",
          "angular",
          "escalad",
          "estandariz",
          "características",
          "feature map"
        ]
      ],
      "sample": "Estandarizamos las 12 variables y las codificamos angularmente en 12 qubits con un feature map."
    },
    {
      "id": "R3",
      "text": "Tratamiento del desequilibrio 5 % / 95 % (pesos de clase, pérdida, umbral)",
      "groups": [
        [
          "desequilibrio",
          "desbalance",
          "pesos",
          "minoritaria",
          "umbral",
          "pérdida"
        ]
      ],
      "sample": "Tratamos el desequilibrio de clases con pesos y ajuste de umbral sin tocar el test."
    },
    {
      "id": "R4",
      "text": "Validación cruzada y pseudocódigo del flujo de entrenamiento y evaluación",
      "groups": [
        [
          "validación cruzada",
          "pseudocodigo",
          "pseudocódigo"
        ]
      ],
      "sample": "Definimos validación cruzada estratificada y un bloque pseudocodigo de entrenamiento y evaluación."
    },
    {
      "id": "R5",
      "text": "Métricas apropiadas (F1 minoritaria, matriz de confusión) y riesgo de sobreajuste con 30 positivos",
      "groups": [
        [
          "f1",
          "matriz de confusión",
          "precisión",
          "recall",
          "sobreajuste"
        ]
      ],
      "sample": "Evaluamos F1 de la clase minoritaria y matriz de confusión vigilando el sobreajuste con 30 positivos."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Objetivo de calidad: F1 minoritaria >= 0.70 en validación",
      "groups": [
        [
          "f1",
          "0.70",
          "0,70",
          "minoritaria"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Particiones comunes: misma partición estratificada train/val/test para todos",
      "groups": [
        [
          "misma partición",
          "estratificada",
          "partición estratificada"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Protección del test: conjunto test intacto salvo evaluación final",
      "groups": [
        [
          "test",
          "intacto",
          "evaluación final"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Presupuesto de entrenamiento: tiempo máximo de 2 horas",
      "groups": [
        [
          "2 horas",
          "2 hora",
          "horas"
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
    "reference": "Debe ser escéptico con la promesa del proveedor: con d=12 características y solo ~30 positivos (420 train en partición típica 70/15/15 con ~21 positivos en train), el cuello de botella es la falta de datos positivos, no la capacidad del modelo. Recomendación honesta: baseline clásico SVM con kernel RBF (o gradient boosting / regresión logística regularizada) como referencia principal a batir; kernel cuántico (feature map en 12 qubits con codificación angular de variables previamente estandarizadas a rango [0, π] o [-π, π] usando medias y desviaciones calculadas SOLO en train de cada fold) + SVM clásico como candidato cuántico razonable porque el entrenamiento del SVM y la búsqueda de hiperparámetros son clásicos y baratos (la matriz Gram M×M con M≈420 requiere M*(M-1)/2 ≈ 88.000 evaluaciones de kernel, factible dentro de 2 horas si cada evaluación de circuito tarda segundos o decenas de ms en simulador/hardware con shots moderados, mientras que VQC con gradientes parameter-shift en 12 parámetros-capa puede requerir cientos de circuitos por época y cientos de épocas superando el presupuesto o sufriendo barren plateaus). Descartar VQC como primera opción por coste de entrenamiento, varianza de gradiente y sobreajuste con 30 positivos. Desbalanceo: class_weight balanceado o pesos inversos a frecuencia, pérdida ponderada para VQC, ajuste de umbral SOLO en validación. Validación cruzada estratificada (StratifiedKFold, p.ej. 5 folds) anidada o con fold de validación fijo y misma partición train/val/test estratificada para todos los modelos; test bloqueado hasta evaluación final única. Métricas: F1 de la clase minoritaria (umbral ≥0.70 en validación para considerar útil, no como criterio de selección sobre test), precision, recall, matriz de confusión y PR-AUC, intervalos de confianza amplios por pocos positivos. Pseudocodigo neutro sin Qiskit.",
    "notes": "Muy adecuado para juzgar rigor experimental: fuga de test o usar accuracy como métrica única debe penalizarse en llm_judge_score."
  }
}
```

