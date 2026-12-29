---
name: 09-codificacion-enteros-maquinas-binaria-onehot
id: L4_09
title: Codificación de variables enteras 0..7 en 12 máquinas para QAOA
level: L4
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L4 y la respuesta técnica de algoritmos-patrones para este caso sobre Codificación de variables enteras 0..7 en 12 máquinas para QAOA.
metadata:
  logical_id: interaction.l4.codificacion-enteros-maquinas-binaria-onehot
  abstraction_level: L4
  group: algoritmos-patrones
  primary_skill: codificacion-restricciones
  category: codificacion_restricciones
  persona: novato
  persona_label: Programador que empieza a traducir problemas de scheduling a QUBO
  stress_focus: Codificación binaria frente a one-hot/unaria para dominios discretos y mapeo a variables de Pauli Z
---


# Codificación de variables enteras 0..7 en 12 máquinas para QAOA

- Nivel esperado (inferencia neutra): `L4` (`algoritmos-patrones`)
- Grupo de skills: `algoritmos-patrones` · Skill primaria: `codificacion-restricciones` · Categoría: `codificacion_restricciones`
- Persona simulada: Programador que empieza a traducir problemas de scheduling a QUBO (`novato`)
- Foco de presión del ítem: Codificación binaria frente a one-hot/unaria para dominios discretos y mapeo a variables de Pauli Z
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

Tengo que repartir carga entre J = 12 máquinas. En cada máquina la variable de decisión y_j solo puede tomar un valor entero del conjunto {0, 1, 2, 3, 4, 5, 6, 7} (horas extra asignadas a esa máquina). El modelo final lo queremos resolver con QAOA sobre variables binarias, y me confunde cómo traducir un número entero a unos y ceros: me han hablado de «codificación binaria» con 3 qubits por variable y de «one-hot» o «unaria» con 7 u 8 qubits por variable.

Explícamelo paso a paso con números concretos: (1) cómo funciona la codificación binaria estándar (y_j = sum_{b=0}^{2} 2^b x_{j,b} con 3 bits) y qué qubits totales hacen falta para J = 12 máquinas; (2) cómo funcionan one-hot (un activo entre 8 estados → 8 qubits, o 7 qubits por identificación con el estado 0000000) y unaria (7 indicadores para valor ≥ k) con sus restricciones de validez (suma = 1 o monotonía de bits x_1 ≥ x_2 ≥ ...); (3) comparación práctica para QAOA: número total de qubits de datos (36 frente a 84/96), conectividad de términos de interacción y facilidad de expresar una restricción como suma total acotada (por ejemplo Σ_j y_j ≤ 50 horas extra); (4) mapeo de variables binarias a spins Pauli Z con la relación x = (1 - Z)/2 o z = 1 - 2x (fijar claramente cuál se usa y qué signo tiene Z cuando x=1), sin olvidar términos constantes de offset y escala; y (5) pseudocódigo en bloque ```pseudocodigo que codifique un vector de 12 enteros a bits, decodifique de vuelta y verifique que cada entero está en {0..7} y que la suma es válida.

Condiciones obligatorias: cada máquina queda representada por exactamente un valor entero en {0..7}; la suma total de horas extra debe ser <= 50 unidades; cualquier configuración de bits fuera de rango (por ejemplo bits one-hot inválidos o suma > 50) es rechazada por la verificación clásica; y el orden de los bits (cuál es el bit 0, el 1 y el 2 en la fórmula de potencias de 2) queda fijado y documentado.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en algoritmos-patrones: codificacion-restricciones. Categoría: codificacion_restricciones.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Unicidad de valor: exactamente un entero en {0..7} por máquina
- INV2: Presupuesto global: suma total <= 50 unidades
- INV3: Rechazo fuera de rango: configuraciones inválidas rechazadas por verificación clásica
- INV4: Orden de bits: documentado y fijado (b=0 es 2^0)
Focos R1..R5 de la consulta: R1 (Codificación binaria con 3 bits y 36 qubits totales para J=12); R2 (Codificación one-hot (8 o 7 qubits) y unaria (7 qubits) con su restricción de validez); R3 (Comparación de recursos, conectividad de interacciones y término Σ y_j ≤ 50); R4 (Relación binario-spín Pauli Z (x=(1-Z)/2 o z=1-2x), signo, offset y escala); R5 (Pseudocódigo de codificación, decodificación y verificación en rango).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L4_09",
  "title": "Codificación de variables enteras 0..7 en 12 máquinas para QAOA",
  "expected_inferred_level": "algoritmos-patrones",
  "primary_skill": "codificacion-restricciones",
  "requirements": [
    {
      "id": "R1",
      "text": "Codificación binaria con 3 bits y 36 qubits totales para J=12",
      "groups": [
        [
          "binaria",
          "3 qubits",
          "36",
          "2^b"
        ]
      ],
      "sample": "Con codificación binaria usamos 3 qubits por máquina y 36 qubits de datos en total."
    },
    {
      "id": "R2",
      "text": "Codificación one-hot (8 o 7 qubits) y unaria (7 qubits) con su restricción de validez",
      "groups": [
        [
          "one-hot",
          "one hot",
          "unaria",
          "84",
          "96"
        ]
      ],
      "sample": "Describimos one-hot (84 o 96 qubits) y unaria (84 qubits) con su penalización de validez."
    },
    {
      "id": "R3",
      "text": "Comparación de recursos, conectividad de interacciones y término Σ y_j ≤ 50",
      "groups": [
        [
          "conectividad",
          "interacciones",
          "suma total",
          "50",
          "36"
        ]
      ],
      "sample": "Comparamos qubits y conectividad del grafo de interacciones al imponer suma total <= 50."
    },
    {
      "id": "R4",
      "text": "Relación binario-spín Pauli Z (x=(1-Z)/2 o z=1-2x), signo, offset y escala",
      "groups": [
        [
          "pauli",
          "offset",
          "signo",
          "escala",
          "(1 - z)",
          "1 - 2x"
        ]
      ],
      "sample": "Fijamos el mapeo x = (1 - Z)/2 indicando signo de Z, offset y escala."
    },
    {
      "id": "R5",
      "text": "Pseudocódigo de codificación, decodificación y verificación en rango",
      "groups": [
        [
          "pseudocodigo",
          "pseudocódigo",
          "decodific",
          "verific"
        ]
      ],
      "sample": "Incluimos pseudocodigo para codificar, decodificar y verificar el rango {0..7}."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Unicidad de valor: exactamente un entero en {0..7} por máquina",
      "groups": [
        [
          "un valor entero",
          "exactamente un",
          "en {0..7}",
          "rango {0..7}"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Presupuesto global: suma total <= 50 unidades",
      "groups": [
        [
          "<= 50",
          "suma total"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Rechazo fuera de rango: configuraciones inválidas rechazadas por verificación clásica",
      "groups": [
        [
          "rechaz",
          "verificación clásica",
          "fuera de rango",
          "inválidas"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Orden de bits: documentado y fijado (b=0 es 2^0)",
      "groups": [
        [
          "orden de los bits",
          "bit 0",
          "potencias de 2",
          "documentado"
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
    "reference": "Debe concretar para J=12, dominio {0..7}: binaria pura con b=0..2 (y_j = 1*x_{j,0} + 2*x_{j,1} + 4*x_{j,2}) usa exactamente 2^3 = 8 estados sin estados basura fuera de rango: 3*12 = 36 qubits de datos. One-hot clásico con 8 indicadores u_{j,v} (v=0..7) exige sum_v u_{j,v} = 1 mediante λ*(sum_v u_{j,v} - 1)^2 y usa 8*12 = 96 qubits (o 7 indicadores con el valor 7 representado por todos ceros, ahorrando qubits a cambio de hacer asimétrico el valor 7 y sesgar penalizaciones: 7*12 = 84 qubits). Unaria con 7 bits w_{j,k} ∈ {0,1} indicando y_j ≥ k usa 7*12 = 84 qubits y exige monotonía w_{j,k+1} <= w_{j,k} (penalización sobre pares invertidos), con y_j = Σ_{k=1}^7 w_{j,k}. Restricción Σ y_j <= 50: en binaria se escribe Σ_j Σ_b 2^b x_{j,b} + h = 50 con holgura entera h ∈ [0, ...] codificada en ceil(log2(51)) = 6 bits auxiliares (o desigualdad penalizada sin holgura), y penalización cuadrática λ*(...)²; en unaria Σ y_j = Σ_{j,k} w_{j,k} es lineal en bits sin pesos 2^b, lo que abarata la expresión directa de la suma (solo Z_i Z_j con pesos uniformes frente a pesos 1,2,4), y en one-hot la suma es Σ_{j,v} v*u_{j,v}. Conectividad: binaria mezcla pesos 1,2,4 dentro de cada máquina (términos locales de 3 variables) y acopla todas las máquinas en la restricción global Σ y_j ≤ 50 generando interacción casi completa K_12 entre registros (grafos densos -> profundidad de U_C alta en hardware de conectividad limitada salvo SWAP o compilación); one-hot/unaria igualmente densos en restricción global pero con sumas homogéneas. Mapeo spin: si x = (1 - Z)/2 entonces x=0 ↔ Z=+1 (|0>) y x=1 ↔ Z=-1 (|1>) y Z = 1 - 2x; si en cambio se define z = 2x - 1 cambia el signo: elegir una convención y mantenerla. Al expandir x_j = (1-Z_j)/2 aparecen offsets constantes C (no afectan al estado óptimo pero sí a la energía reportada: guardar C para recomponer E_objetivo = E_Hamiltoniano - C) y escalas 1/2 y 1/4. Pseudocodigo con CodificarEntero, DecodificarBits, Verificar(vector_bits) -> bool sin SDK.",
    "notes": "Evita ambigüedad de signo en Z: cualquiera de x=(1-Z)/2 o x=(1+Z)/2 es válido si se declara coherentemente."
  }
}
```

