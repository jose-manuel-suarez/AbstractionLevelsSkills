---
name: 03-cartera-proyectos-capital-limitado
id: L5_03
title: Formulación de selección de cartera de proyectos con capital limitado
level: L5
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L5 y la respuesta técnica de dominio-arq-hibrida para este caso sobre Formulación de selección de cartera de proyectos con capital limitado.
metadata:
  logical_id: interaction.l5.cartera-proyectos-capital-limitado
  abstraction_level: L5
  group: dominio-arq-hibrida
  primary_skill: formulacion-problema
  category: formulacion_problema
  persona: ingeniero_sw
  persona_label: Ingeniero de software en herramienta interna de dirección financiera
  stress_focus: Formulación completa de decisión combinatoria con unidades, horizonte, reglas duras y casos límite
---


# Formulación de selección de cartera de proyectos con capital limitado

- Nivel esperado (inferencia neutra): `L5` (`dominio-arq-hibrida`)
- Grupo de skills: `dominio-arq-hibrida` · Skill primaria: `formulacion-problema` · Categoría: `formulacion_problema`
- Persona simulada: Ingeniero de software en herramienta interna de dirección financiera (`ingeniero_sw`)
- Foco de presión del ítem: Formulación completa de decisión combinatoria con unidades, horizonte, reglas duras y casos límite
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

En la oficina de proyectos tenemos una lista de 45 iniciativas tecnológicas candidatas para el próximo ejercicio y un presupuesto de capital de 6 millones de euros. Cada iniciativa tiene un coste estimado, un flujo de caja esperado a tres años, una puntuación de riesgo técnico de 1 a 5 y dependencias con otras iniciativas (por ejemplo, el proyecto C solo tiene sentido si antes se aprueba A, y B y D son excluyentes porque cubren la misma plataforma). Hoy se priorizan por votación en un comité y queremos formalizar el problema para poder comparar carteras de forma objetiva.

Necesito que formules el problema de selección de cartera a nivel de negocio y estructura matemática conceptual: cuál es la función objetivo con su unidad y horizonte temporal, cuáles son las reglas duras que no se pueden violar y cuáles son preferencias blandas que podemos penalizar, qué supuestos estamos haciendo sobre los flujos de caja y el riesgo, y qué casos límite debemos contemplar cuando el presupuesto no alcanza ni para cubrir las iniciativas obligatorias. Indica también cómo medirías el tamaño del problema y qué decisiones dejarías explícitamente sin resolver en esta fase.

Las condiciones que el comité considera innegociables son estas: no superar en ningún caso el presupuesto de capital de 6 millones de euros; no incluir ningún proyecto sin incluir antes todas sus dependencias obligatorias; respetar las exclusiones mutuas entre plataformas alternativas; y limitar la suma ponderada de riesgo de la cartera por debajo de un umbral máximo fijado por dirección.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en dominio-arq-hibrida: formulacion-problema. Categoría: formulacion_problema.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Presupuesto de capital máximo: el coste total de la cartera seleccionada nunca supera 6 M€
- INV2: Dependencias obligatorias: ningún proyecto entra sin sus dependencias previas obligatorias
- INV3: Exclusiones mutuas: dos proyectos excluyentes nunca se seleccionan simultáneamente en la misma cartera
- INV4: Límite de riesgo agregado: la exposición o suma de riesgo de la cartera no supera el umbral de dirección
Focos R1..R5 de la consulta: R1 (Función objetivo con unidad monetaria y horizonte temporal); R2 (Restricciones duras frente a preferencias blandas con penalización); R3 (Supuestos sobre flujos de caja, incertidumbre del retorno y riesgo); R4 (Casos límite e infactibilidad cuando el presupuesto no cubre obligaciones); R5 (Tamaño/escala del problema y decisiones abiertas para fases posteriores).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L5_03",
  "title": "Formulación de selección de cartera de proyectos con capital limitado",
  "expected_inferred_level": "dominio-arq-hibrida",
  "primary_skill": "formulacion-problema",
  "requirements": [
    {
      "id": "R1",
      "text": "Función objetivo con unidad monetaria y horizonte temporal",
      "groups": [
        [
          "función objetivo",
          "objetivo",
          "valor presente",
          "neto",
          "horizonte"
        ]
      ],
      "sample": "Formulamos la función objetivo como valor económico neto esperado (M€ o EUR) en el horizonte temporal de tres años."
    },
    {
      "id": "R2",
      "text": "Restricciones duras frente a preferencias blandas con penalización",
      "groups": [
        [
          "duras",
          "inmutables",
          "blandas",
          "negociables",
          "preferencias"
        ]
      ],
      "sample": "Distinguimos restricciones duras o inmutables de preferencias blandas penalizables."
    },
    {
      "id": "R3",
      "text": "Supuestos sobre flujos de caja, incertidumbre del retorno y riesgo",
      "groups": [
        [
          "supuestos",
          "incertidumbre",
          "flujo de caja",
          "riesgo"
        ]
      ],
      "sample": "Explicitamos supuestos sobre flujos de caja esperados, incertidumbre del retorno y modelado del riesgo."
    },
    {
      "id": "R4",
      "text": "Casos límite e infactibilidad cuando el presupuesto no cubre obligaciones",
      "groups": [
        [
          "infactibilidad",
          "casos límite",
          "no factible",
          "infactible",
          "incompatib"
        ]
      ],
      "sample": "Analizamos casos límite e infactibilidad cuando el presupuesto no alcanza para las iniciativas obligatorias."
    },
    {
      "id": "R5",
      "text": "Tamaño/escala del problema y decisiones abiertas para fases posteriores",
      "groups": [
        [
          "tamaño",
          "escala",
          "2^",
          "abiertas",
          "posterior"
        ]
      ],
      "sample": "Cuantificamos el tamaño del espacio de candidatos y dejamos abiertas las decisiones de método para la etapa posterior."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Presupuesto de capital máximo: el coste total de la cartera seleccionada nunca supera 6 M€",
      "groups": [
        [
          "presupuesto",
          "capital",
          "6 millones",
          "6 M€"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Dependencias obligatorias: ningún proyecto entra sin sus dependencias previas obligatorias",
      "groups": [
        [
          "dependencias",
          "obligatori"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Exclusiones mutuas: dos proyectos excluyentes nunca se seleccionan simultáneamente en la misma cartera",
      "groups": [
        [
          "exclu",
          "alternativas",
          "exclusiones"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Límite de riesgo agregado: la exposición o suma de riesgo de la cartera no supera el umbral de dirección",
      "groups": [
        [
          "riesgo",
          "umbral",
          "dirección"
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
    "reference": "Una formulación sólida define conjunto de candidatos i = 1..N (N = 45, espacio combinatorio de 2^45 subconjuntos aproximadamente 3,5·10^13 antes de restricciones, reducible por dependencias y presupuesto), variables de decisión conceptuales seleccionar/no seleccionar (descritas como decisión binaria a nivel funcional, sin codificación a qubits ni Hamiltoniano de Pauli), y función objetivo maximizar el valor actual neto esperado (VAN en EUR o M€) del horizonte de 3 años, descontando tasa financiera explícita r si procede, indicando qué es flujo nominal frente a esperanza matemática. Reglas duras: presupuesto suma coste_i <= B = 6 M€; precedencia/dependencia i -> j implica si i entra j entra; exclusiones mutuas x_B + x_D <= 1; riesgo agregado ponderado <= umbral R_max definido por dirección (precisar cómo se pondera: por capital invertido o igual por proyecto). Preferencias blandas negociables con rangos y dueño (equilibrio por líneas de negocio, cobertura geográfica, penalización suave al exceso de concentración sectorial). Supuestos y datos que validar: estabilidad de estimaciones de flujo de caja, correlación de retornos entre proyectos relacionados, horizonte fijo, tasa de descuento, independencia o dependencia de riesgos. Casos límite: obligatorios cuyo coste suma > 6 M€ → infactibilidad estructural que debe detectarse antes de lanzar cualquier optimizador; presupuesto sobrante sin proyectos rentables → seleccionar subconjunto; dependencias circulares; proyectos con VAN negativo. Debe dejar abierta la familia algorítmica (exacta MILP/CP-SAT clásica frente a alternativas futuras) como criterio de línea base clásica frente a candidata, sin prescribir algoritmo concreto de optimización cuántica.",
    "notes": "Debe diferenciar bien duras de blandas, tratar infactibilidad y no bajar a QUBO/Pauli/qubits."
  }
}
```

