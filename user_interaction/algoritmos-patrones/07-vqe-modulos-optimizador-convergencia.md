---
name: 07-vqe-modulos-optimizador-convergencia
id: L4_07
title: Arquitectura modular de VQE con 24 parámetros: presupuesto de shots y criterio de parada
level: L4
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L4 y la respuesta técnica de algoritmos-patrones para este caso sobre Arquitectura modular de VQE con 24 parámetros: presupuesto de shots y criterio de parada.
metadata:
  logical_id: interaction.l4.vqe-modulos-optimizador-convergencia
  abstraction_level: L4
  group: algoritmos-patrones
  primary_skill: patrones-modulares
  category: patrones_modulares
  persona: experto_qc
  persona_label: Química computacional con experiencia en métodos variacionales
  stress_focus: Diseño modular VQE (ansatz, evaluador de energía, estimador de gradiente, optimizador), coste de derivadas y barren plateaus
---


# Arquitectura modular de VQE con 24 parámetros: presupuesto de shots y criterio de parada

- Nivel esperado (inferencia neutra): `L4` (`algoritmos-patrones`)
- Grupo de skills: `algoritmos-patrones` · Skill primaria: `patrones-modulares` · Categoría: `patrones_modulares`
- Persona simulada: Química computacional con experiencia en métodos variacionales (`experto_qc`)
- Foco de presión del ítem: Diseño modular VQE (ansatz, evaluador de energía, estimador de gradiente, optimizador), coste de derivadas y barren plateaus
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

Estoy montando un cálculo de energía de estado fundamental con VQE para una molécula pequeña modelada con n = 6 qubits y un ansatz variacional de p = 3 capas que tiene en total n_par = 24 parámetros. Quiero diseñar el algoritmo como una arquitectura de bloques modulares bien separados que pueda probar por partes y sustituir sin romper el resto.

Desarrolla con detalle: (1) los módulos del sistema y sus interfaces (preparación del estado de referencia, ansatz parametrizado, agrupación de términos/observables de Pauli para estimar energía, estimador de gradiente clásico-cuántico, optimizador clásico y verificador de convergencia), explicando qué entra y qué sale de cada uno; (2) comparación del coste por iteración entre optimizadores sin gradiente (COBYLA, SPSA con 2 o 2n evals) y gradientes por parameter-shift (cuántas evaluaciones de energía cuesta una iteración con n_par = 24, por ejemplo 2*n_par = 48 evaluaciones antes de agrupar circuitos); (3) pseudocódigo modular completo en bloque ```pseudocodigo del bucle VQE mostrando las llamadas entre módulos; (4) mitigación de barren plateaus e inicialización (inicialización local de ángulos, warm-start desde Hartree-Fock, arranque por capas) y cómo evitar mínimos locales; y (5) cómo separar error estadístico por muestreo de error de convergencia y definir una condición de parada doble (precisión estadística de energía y número máximo de evaluaciones).

Condiciones innegociables del cálculo: presupuesto total de shots acotado por 2·10^7 (20 millones) para todo el experimento; error estadístico de energía ε_stat <= 10^-3 al cerrar; condición de parada que detenga si no hay mejora relativa mayor que ε_conv durante W = 8 iteraciones seguidas o al llegar a E_max = 400 evaluaciones de energía; y ninguna llamada directa a SDK de proveedor en el pseudocódigo.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en algoritmos-patrones: patrones-modulares. Categoría: patrones_modulares.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Presupuesto de shots: total acotado por 2·10^7 shots
- INV2: Precisión estadística: error estadístico ε_stat <= 10^-3 en energía
- INV3: Regla de parada: W = 8 iteraciones sin mejora relativa > ε_conv o E_max = 400 evaluaciones
- INV4: Neutralidad de proveedor: sin llamadas a SDK de proveedor en pseudocódigo
Focos R1..R5 de la consulta: R1 (Módulos VQE e interfaces explícitas (estado inicial, ansatz, observables, optimizador, parada)); R2 (Coste por iteración de optimizadores: COBYLA, SPSA frente a parameter-shift (2·n_par)); R3 (Pseudocódigo modular del bucle VQE en bloque pseudocodigo); R4 (Barren plateaus e inicialización (ángulos pequeños/locales, warm-start, por capas)); R5 (Presupuesto de shots (S por evaluación), ε_stat y criterio de parada doble).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L4_07",
  "title": "Arquitectura modular de VQE con 24 parámetros: presupuesto de shots y criterio de parada",
  "expected_inferred_level": "algoritmos-patrones",
  "primary_skill": "patrones-modulares",
  "requirements": [
    {
      "id": "R1",
      "text": "Módulos VQE e interfaces explícitas (estado inicial, ansatz, observables, optimizador, parada)",
      "groups": [
        [
          "módulo",
          "bloque",
          "interfaz",
          "ansatz",
          "observables"
        ]
      ],
      "sample": "Diseñamos módulos con interfaces claras para ansatz, agrupación de observables y optimizador."
    },
    {
      "id": "R2",
      "text": "Coste por iteración de optimizadores: COBYLA, SPSA frente a parameter-shift (2·n_par)",
      "groups": [
        [
          "cobyla",
          "spsa",
          "parameter-shift",
          "derivada",
          "gradiente"
        ]
      ],
      "sample": "Comparamos COBYLA y SPSA con gradientes por parameter-shift en su número de evaluaciones."
    },
    {
      "id": "R3",
      "text": "Pseudocódigo modular del bucle VQE en bloque pseudocodigo",
      "groups": [
        [
          "pseudocodigo",
          "pseudocódigo"
        ]
      ],
      "sample": "Escribimos el bucle VQE en pseudocodigo llamando a los módulos definidos."
    },
    {
      "id": "R4",
      "text": "Barren plateaus e inicialización (ángulos pequeños/locales, warm-start, por capas)",
      "groups": [
        [
          "barren",
          "meseta",
          "inicialización",
          "hartree",
          "capas"
        ]
      ],
      "sample": "Mitigamos barren plateaus con inicialización local de ángulos y arranque por capas."
    },
    {
      "id": "R5",
      "text": "Presupuesto de shots (S por evaluación), ε_stat y criterio de parada doble",
      "groups": [
        [
          "shots",
          "ε_stat",
          "parada",
          "s >",
          "m_obs",
          "agrupaci"
        ]
      ],
      "sample": "Relacionamos shots por evaluación S con ε_stat y aplicamos una condición de parada doble."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Presupuesto de shots: total acotado por 2·10^7 shots",
      "groups": [
        [
          "2·10^7",
          "2*10^7",
          "20 millones",
          "20.000.000",
          "shots"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Precisión estadística: error estadístico ε_stat <= 10^-3 en energía",
      "groups": [
        [
          "ε_stat",
          "10^-3",
          "0.001",
          "estadístico"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Regla de parada: W = 8 iteraciones sin mejora relativa > ε_conv o E_max = 400 evaluaciones",
      "groups": [
        [
          "w = 8",
          "400",
          "ε_conv",
          "iteraciones seguidas"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Neutralidad de proveedor: sin llamadas a SDK de proveedor en pseudocódigo",
      "groups": [
        [
          "sdk",
          "pseudocódigo",
          "proveedor",
          "independiente"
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
    "reference": "Debe descomponer en módulos con contratos de datos: M1 PreparadorReferencia(n=6) -> estado base (Hartree-Fock); M2 Ansatz(n=6, p=3, theta vector de n_par=24) recibe theta y devuelve estado parametrizado (hardware-efficient o UCCSD simplificado con entrelazamiento definido a nivel de bloque, sin listar puertas con índices); M3 AgrupadorObservables devuelve M_obs grupos de Pauli que conmutan qubit-wise (menos grupos reduce shots); M4 EvaluadorEnergia(theta, S, M_obs) -> (E_hat, Var_hat, se) donde S son shots por observable por evaluación y se ≈ sqrt(sum_g Var_g / S) dependiendo de las normas L1 de cada grupo; M5 EstimadorGradiente: parameter-shift exacto para generadores Pauli requiere 2 evaluaciones por parámetro (2*n_par = 48 evaluaciones de energía por gradiente, o 48·M_obs circuitos si no se reutilizan mediciones, reducible agrupando observables simultáneos dentro de una misma evaluación de energía y usando técnicas de shift con valores compartidos en términos idénticos, pero cota estándar 2·24 = 48); SPSA usa 2 evaluaciones de energía por iteración independientemente de n_par (más una opcional de calibración), ideal bajo presupuesto de shots; COBYLA usa O(n_par) a O(n_par^2) evaluaciones por iteración (~24-100 según simplex, sin gradientes). Pseudocodigo claro: E_ref via PrepararEstado; inicializar theta pequeño cerca de 0 o por capas; en bucle while no parar: medir E en S shots con control de varianza (más shots en grupos de mayor varianza), actualizar theta con SPSA/COBYLA o gradiente, evaluar parada. Cuenta de presupuesto: presupuesto total 2·10^7 shots con E_max = 400 evaluaciones de energía implica S <= 2e7 / 400 = 50.000 shots por evaluación repartidos entre los M_obs grupos (s = 50.000 / M_obs por grupo si se reparte uniformemente); con ε_stat <= 10^-3 se fija S por grupo según Var_g/(10^-3)^2. Parada doble: parar si |E_t - min_E_prev| <= ε_conv*|E_t| durante W = 8 iteraciones consecutivas verificando además se <= ε_stat = 10^-3, o al alcanzar E_max = 400 evaluaciones (acumulando evaluaciones de línea/paso del optimizador, no solo iteraciones externas: precisar qué se cuenta como evaluación). Sin SDK.",
    "notes": "Muy rico para diferenciar skills vs no_skills en L4: cobertura de parada doble, presupuesto S total, y separación M_obs."
  }
}
```

