---
name: 07-escalado-diez-veces-datos
id: L5_07
title: Evaluación de viabilidad cuando los datos se multiplican por diez (N → 10N)
level: L5
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L5 y la respuesta técnica de dominio-arq-hibrida para este caso sobre Evaluación de viabilidad cuando los datos se multiplican por diez (N → 10N).
metadata:
  logical_id: interaction.l5.escalado-diez-veces-datos
  abstraction_level: L5
  group: dominio-arq-hibrida
  primary_skill: evaluacion-viabilidad
  category: evaluacion_viabilidad
  persona: experto_qc
  persona_label: Investigadora principal de viabilidad computacional cuántica
  stress_focus: Qué supuestos de viabilidad se rompen al multiplicar N por 10 y punto de cruce
---


# Evaluación de viabilidad cuando los datos se multiplican por diez (N → 10N)

- Nivel esperado (inferencia neutra): `L5` (`dominio-arq-hibrida`)
- Grupo de skills: `dominio-arq-hibrida` · Skill primaria: `evaluacion-viabilidad` · Categoría: `evaluacion_viabilidad`
- Persona simulada: Investigadora principal de viabilidad computacional cuántica (`experto_qc`)
- Foco de presión del ítem: Qué supuestos de viabilidad se rompen al multiplicar N por 10 y punto de cruce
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

Hemos hecho un estudio preliminar prometedor para un problema de optimización combinatoria de asignación con un tamaño de entrada N actual que podemos resolver razonablemente bien con nuestras herramientas clásicas actuales, y en simulaciones reducidas un enfoque híbrido daba señales interesantes. La dirección comercial ahora quiere vender el servicio a un cliente mucho mayor donde N se multiplica por diez en cuanto pasemos a producción, y además cada año crecerá otro 20 %.

Quiero un análisis técnico de viabilidad a nivel de arquitectura y escalado que me diga qué supuestos de nuestro estudio preliminar se rompen al pasar de N a 10N y de ahí a 12N, 14,4N..., sin entrar a diseñar el algoritmo ni elegir familia concreta. Necesito que cubras cómo cambia el crecimiento combinatorio del espacio de búsqueda, qué pasa con las propiedades de la instancia (densidad de interacciones, dispersión, estructura, condicionamiento) que puede que hoy nos estén favoreciendo sin saberlo, el coste de preparar y cargar los datos respecto al coste del proceso en sí, el coste estadístico de muestrear (por ejemplo qué ocurre al pedir la mitad de error) y los cuellos de botella externos como red, colas y verificación.

Necesito que cierres con una regla clara para decidir si seguimos invirtiendo o paramos, y cuatro condiciones son inegociables para cualquier conclusión que yo presente: toda afirmación de ventaja debe compararse con la mejor línea base clásica conocida para ese tamaño y no contra fuerza bruta; no se da por válida una ventaja medida en simulación ideal sin corregir por ruido o sin indicar el supuesto de ruido; cualquier beneficio debe expresarse en tiempo total de extremo a extremo incluyendo preparación y verificación; y el veredicto debe fijar umbrales cuantitativos explícitos para seguir o abandonar.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en dominio-arq-hibrida: evaluacion-viabilidad. Categoría: evaluacion_viabilidad.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Comparación justa contra el mejor clásico: toda afirmación de ventaja se compara con la mejor línea base clásica conocida para ese tamaño
- INV2: Rigor sobre ruido de simulación: ninguna ventaja medida en simulación ideal vale sin corregir por ruido o declarar el supuesto
- INV3: Extremo a extremo completo: cualquier beneficio se expresa en tiempo total de extremo a extremo incluyendo preparación y verificación
- INV4: Umbrales explícitos de decisión: el veredicto fija umbrales cuantitativos para seguir o abandonar
Focos R1..R5 de la consulta: R1 (Crecimiento combinatorio del espacio de búsqueda y cambio de régimen de dificultad al pasar a 10N); R2 (Cambios en estructura de la instancia (densidad, dispersión, esparsidad, condicionamiento, correlaciones) al escalar); R3 (Coste de preparación/carga de datos frente al coste del núcleo y análisis tipo Amdahl de extremo a extremo); R4 (Coste estadístico de muestreo (escalado 1/ε²: reducir error a la mitad multiplica muestras por cuatro) y efecto del ruido); R5 (Criterio de punto de cruce N* y umbrales cuantitativos de veredicto Go / Go condicional / No-Go contra línea base clásica).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L5_07",
  "title": "Evaluación de viabilidad cuando los datos se multiplican por diez (N → 10N)",
  "expected_inferred_level": "dominio-arq-hibrida",
  "primary_skill": "evaluacion-viabilidad",
  "requirements": [
    {
      "id": "R1",
      "text": "Crecimiento combinatorio del espacio de búsqueda y cambio de régimen de dificultad al pasar a 10N",
      "groups": [
        [
          "combinatori",
          "espacio de búsqueda",
          "exponencial",
          "10N"
        ]
      ],
      "sample": "Analizamos el crecimiento combinatorio del espacio de búsqueda al pasar de N a 10N."
    },
    {
      "id": "R2",
      "text": "Cambios en estructura de la instancia (densidad, dispersión, esparsidad, condicionamiento, correlaciones) al escalar",
      "groups": [
        [
          "densidad",
          "esparsidad",
          "dispersión",
          "condicionamiento",
          "estructura"
        ]
      ],
      "sample": "Revisamos densidad, dispersión, estructura y condicionamiento de las instancias al escalar."
    },
    {
      "id": "R3",
      "text": "Coste de preparación/carga de datos frente al coste del núcleo y análisis tipo Amdahl de extremo a extremo",
      "groups": [
        [
          "preparación de datos",
          "carga de datos",
          "Amdahl",
          "extremo a extremo",
          "end-to-end"
        ]
      ],
      "sample": "Comparamos el coste de preparación y carga de datos con el núcleo mediante Amdahl de extremo a extremo."
    },
    {
      "id": "R4",
      "text": "Coste estadístico de muestreo (escalado 1/ε²: reducir error a la mitad multiplica muestras por cuatro) y efecto del ruido",
      "groups": [
        [
          "muestreo",
          "muestras",
          "1/ε",
          "cuatro",
          "ruido"
        ]
      ],
      "sample": "Cuantificamos el coste de muestreo con ley 1/ε² (×4 muestras al bajar a la mitad el error) y el ruido."
    },
    {
      "id": "R5",
      "text": "Criterio de punto de cruce N* y umbrales cuantitativos de veredicto Go / Go condicional / No-Go contra línea base clásica",
      "groups": [
        [
          "N*",
          "punto de cruce",
          "umbrales",
          "No-Go",
          "Go"
        ]
      ],
      "sample": "Definimos punto de cruce N* y umbrales cuantitativos de veredicto Go / Go condicional / No-Go contra línea base."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Comparación justa contra el mejor clásico: toda afirmación de ventaja se compara con la mejor línea base clásica conocida para ese tamaño",
      "groups": [
        [
          "línea base clásica",
          "mejor línea base"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Rigor sobre ruido de simulación: ninguna ventaja medida en simulación ideal vale sin corregir por ruido o declarar el supuesto",
      "groups": [
        [
          "ruido",
          "simulación ideal"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Extremo a extremo completo: cualquier beneficio se expresa en tiempo total de extremo a extremo incluyendo preparación y verificación",
      "groups": [
        [
          "extremo a extremo",
          "preparación y verificación"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Umbrales explícitos de decisión: el veredicto fija umbrales cuantitativos para seguir o abandonar",
      "groups": [
        [
          "umbrales cuantitativos",
          "seguir o abandonar"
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
    "reference": "Análisis E2E sobresaliente: el crecimiento combinatorio de asignación N elementos a recursos crece de forma superexponencial en el espacio bruto, pero la dificultad práctica para MILP/CP-SAT y metaheurísticas no es solo N sino densidad de aristas M/N^2, distribución de costes, holgura de restricciones (ratio demanda/capacidad cercano a 1 → zona dura de transición de fase), localidad de interacciones y condicionamiento numérico/energético (brecha espectral relativa o ratio entre coste medio y dispersión de costes, que afecta a temperatura efectiva/mezcla sin entrar a diseño QUBO). Al pasar N → 10N se rompen supuestos típicos de estudios preliminares: (a) que la instancia pequeña tiene la misma densidad y distribución de costes que la grande (a menudo N grande es mucho más denso → O(N²) o más términos); (b) que preparación/serialización y carga son despreciables: coste de entrada Ω(N) y si hay interacciones por pares Ω(N²) datos, que si hay que codificar amplitudes o leer N amplitudes introduce coste O(N) o O(√N) por consulta con supuestos de memoria QRAM que hay que explicitar como supuesto, no como hecho gratis; (c) estadística de muestreo: error estándar σ/√S, reducir ε a la mitad multiplica muestras S por 4 (ley 1/ε²); con probabilidad de acierto p, muestras esperadas 1/p se degradan si la fracción de soluciones buenas cae al crecer N (riesgo de colapso de probabilidad de éxito con N); (d) ruido y decoherencia: profundidad/operaciones efectivas suelen crecer con N o densidad, aumentando errores que requieren más repeticiones o mitigación, dejando de valer la simulación ideal; (e) Amdahl E2E: si la fracción f optimizable tiene aceleración S y el resto (carga, red, cola, postproceso, verificación clásica) tarda T_rest, T_total = T_rest + T_f/S, límite asintótico 1/(1-f) → sin aceleración neta por encima de N* si crece el overhead; (f) coste económico por llamada cloud y escalado anual compuesto ×1,2. Definir N* (punto de cruce donde T_E2E_híbrido(N) = T_mejor_clásico(N) con igual calidad de solución, o coste total equivalente), tabla de umbrales Go (T_E2E <= 0.8·T_clásico a calidad igual o superior en N producción, ventaja persistente N→2N→5N/10N y coste marginal decreciente frente a clásico), Go condicional (ventaja solo tras supuestos no verificados como carga eficiente o ruido bajo: exigir benchmark con ruido y preparación real), No-Go (mejor baseline clásico ya resuelve N objetivo dentro de SLA, o T_E2E domina overhead). Siempre prohibido comparar contra fuerza bruta.",
    "notes": "Aceptar 1/ε² y ×4 en error/muestras, N* y ley de Amdahl; penalizar comparar contra fuerza bruta o ignorar QRAM/carga."
  }
}
```

