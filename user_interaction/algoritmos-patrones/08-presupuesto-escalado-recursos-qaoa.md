---
name: 08-presupuesto-escalado-recursos-qaoa
id: L4_08
title: Estimación de recursos y presupuesto de ejecución de QAOA para N=64 con escalado a 2N y 10N
level: L4
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L4 y la respuesta técnica de algoritmos-patrones para este caso sobre Estimación de recursos y presupuesto de ejecución de QAOA para N=64 con escalado a 2N y 10N.
metadata:
  logical_id: interaction.l4.presupuesto-escalado-recursos-qaoa
  abstraction_level: L4
  group: algoritmos-patrones
  primary_skill: estimacion-recursos
  category: estimacion_recursos
  persona: ingeniero_sw
  persona_label: Ingeniero de plataforma encargado de costes de cómputo
  stress_focus: Estimación de recursos lógicos - qubits, shots_totales, 1/ε², escalado N→2N y 10N, lógicos vs físicos y tiempo
---


# Estimación de recursos y presupuesto de ejecución de QAOA para N=64 con escalado a 2N y 10N

- Nivel esperado (inferencia neutra): `L4` (`algoritmos-patrones`)
- Grupo de skills: `algoritmos-patrones` · Skill primaria: `estimacion-recursos` · Categoría: `estimacion_recursos`
- Persona simulada: Ingeniero de plataforma encargado de costes de cómputo (`ingeniero_sw`)
- Foco de presión del ítem: Estimación de recursos lógicos: qubits, shots_totales, 1/ε², escalado N→2N y 10N, lógicos vs físicos y tiempo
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

Mi jefa me ha pedido un presupuesto realista para correr QAOA sobre un problema de optimización de N = 64 variables con p = 4 capas de mezcla y coste. Queremos comparar dos niveles de precisión estadística del estimador de la función objetivo: ε = 0.01 y ε = 0.001 (el error estadístico baja por 1/√S, así que pasar de 0.01 a 0.001 multiplica los shots por 100). Además necesitamos proyectar qué pasa si el problema crece de N a 2N = 128 variables y hasta 10N = 640 variables.

Prepara una estimación de recursos y escalado bien fundamentada: (1) modelo de coste de QAOA: número de qubits de datos frente a qubits auxiliares (ancla, rango, comparadores) y cómo cuentan los concurrentes (vivos al mismo tiempo en el registro) frente a persistentes (acumulados a lo largo de una rutina); (2) fórmula completa de shots totales: shots_totales = n_iter · evals_por_iter · M_obs · S (con S shots por medición de grupo observable) y efecto del factor 1/ε²; (3) tabla numérica con cifras coherentes derivadas de tus fórmulas (puedes fijar supuestos explícitos razonables de n_iter, evals por iteración y M_obs para max-cut o QUBO disperso con grado medio d ≈ 5) para N=64, N=128 (2N) y N=640 (10N), y profundidad/coste de mezcla con p=4; (4) umbrales de tamaño crítico N* donde se cruza un límite de memoria/clásico o de recursos lógicos y diferencia entre qubits lógicos y qubits físicos con código de corrección de errores (orden de magnitud de factor de sobrecarga y factor de tiempo por operación lógica en surface code); y (5) pseudocódigo o esquema de cálculo en bloque ```pseudocodigo para recalcular el presupuesto.

Restricciones duras de la plataforma: shots_totales <= 5·10^8 y tiempo máximo de ejecución T_max <= 3600 s (1 hora) por instancia; error estadístico exigido ε_stat <= 0.005 en el punto de operación elegido; separar siempre qubits de datos, qubits de fase/auxiliares y concurrentes frente a persistentes; y toda cifra de las tablas debe derivarse explícitamente de las fórmulas, sin números inventados.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en algoritmos-patrones: estimacion-recursos. Categoría: estimacion_recursos.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Presupuestos duros: shots_totales <= 5·10^8 y T_max <= 3600 s
- INV2: Precisión objetivo: ε_stat <= 0.005
- INV3: Separación de recursos: concurrentes frente a persistentes
- INV4: Trazabilidad numérica: cifras de tablas derivadas de fórmulas
Focos R1..R5 de la consulta: R1 (Qubits de datos, de fase/auxiliares y distinción concurrentes vs persistentes); R2 (Fórmula de shots_totales (n_iter · evals · M_obs · S) y escalado 1/ε² (×100 de 0.01 a 0.001)); R3 (Tabla numérica de recursos y escalado N=64, 2N=128 y 10N=640 con p=4); R4 (Qubits lógicos frente a físicos y umbral N* de cruce de recursos); R5 (Tiempo de ejecución T, presupuesto y pseudocódigo del estimador de recursos).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L4_08",
  "title": "Estimación de recursos y presupuesto de ejecución de QAOA para N=64 con escalado a 2N y 10N",
  "expected_inferred_level": "algoritmos-patrones",
  "primary_skill": "estimacion-recursos",
  "requirements": [
    {
      "id": "R1",
      "text": "Qubits de datos, de fase/auxiliares y distinción concurrentes vs persistentes",
      "groups": [
        [
          "concurrentes",
          "persistentes",
          "auxiliares",
          "datos"
        ]
      ],
      "sample": "Separamos qubits de datos, auxiliares y su carácter concurrente frente a persistente."
    },
    {
      "id": "R2",
      "text": "Fórmula de shots_totales (n_iter · evals · M_obs · S) y escalado 1/ε² (×100 de 0.01 a 0.001)",
      "groups": [
        [
          "shots_totales",
          "m_obs",
          "1/ε",
          "n_iter"
        ]
      ],
      "sample": "Aplicamos la fórmula de shots_totales y la ley 1/ε² que multiplica por 100 al dividir ε por 10."
    },
    {
      "id": "R3",
      "text": "Tabla numérica de recursos y escalado N=64, 2N=128 y 10N=640 con p=4",
      "groups": [
        [
          "n = 64",
          "128",
          "640",
          "tabla",
          "escalado"
        ]
      ],
      "sample": "Tabulamos N=64, 2N=128 y 10N=640 con p=4 calculando cada celda desde las fórmulas."
    },
    {
      "id": "R4",
      "text": "Qubits lógicos frente a físicos y umbral N* de cruce de recursos",
      "groups": [
        [
          "lógicos",
          "físicos",
          "n*",
          "surface",
          "sobrecarga"
        ]
      ],
      "sample": "Distinguimos qubits lógicos de físicos y discutimos el umbral N* y la sobrecarga."
    },
    {
      "id": "R5",
      "text": "Tiempo de ejecución T, presupuesto y pseudocódigo del estimador de recursos",
      "groups": [
        [
          "tiempo",
          "t_max",
          "presupuesto",
          "pseudocodigo",
          "pseudocódigo"
        ]
      ],
      "sample": "Verificamos T <= T_max = 3600 s y shots_totales <= 5·10^8 con un pseudocodigo del cálculo."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Presupuestos duros: shots_totales <= 5·10^8 y T_max <= 3600 s",
      "groups": [
        [
          "5·10^8",
          "5*10^8",
          "3600",
          "presupuesto"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Precisión objetivo: ε_stat <= 0.005",
      "groups": [
        [
          "0.005",
          "ε_stat"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Separación de recursos: concurrentes frente a persistentes",
      "groups": [
        [
          "concurrentes",
          "persistentes"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Trazabilidad numérica: cifras de tablas derivadas de fórmulas",
      "groups": [
        [
          "fórmulas",
          "derivad",
          "supuestos"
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
    "reference": "La referencia fija supuestos explícitos y coherentes: para QUBO con grado medio d=5, número de términos cuadráticos m ≈ N·d/2 (para N=64, m≈160; agrupados en M_obs grupos que conmutan a nivel de Z o medidos como correlaciones ZZ con base compartida por coloración de aristas del grafo, M_obs ≈ cromaticidad ≈ d+1 ≈ 6 grupos, o M_obs=1 si se mide directamente en base Z las paridades, explicar elección). Shots por evaluación de energía: S = ceil(Var_obj / ε_stat^2); por ejemplo con desviación típica de energía por shot σ_E ≈ N/2 = 32, S ≈ 32^2/0.005^2 = 1024/0.000025 = 4.1·10^7 shots por punto (!) si no se normaliza por N: ¡clave! advertir que ε_stat absoluto sobre E_total escala con Var(E) ∝ N, por lo que S crece con N si ε_stat es absoluto y no relativo. Si ε_stat se define sobre energía por variable normalizada (σ ≈ 1/√N), el escalado cambia: el modelo debe declarar explícitamente si ε_stat es absoluto o por variable. Fórmula: Shots_totales = n_iter · evals_por_iter · M_obs · S (si S se refiere a shots por término/grupo; si S es total por punto, no multiplicar otra vez por M_obs: advertir doble conteo). Pasar de ε=0.01 a 0.001 multiplica S por (0.01/0.001)^2 = 100. Con n_iter=100, evals_por_iter=2 (SPSA), M_obs=6, S_por_grupo p.ej. 10.000: Shots_totales = 100·2·6·10.000 = 1.2·10^7 <= 5·10^8. Qubits de datos = N (64, 128, 640); auxiliares concurrentes máximos = ancho máximo vivo de las unidades aritméticas (p.ej. O(log B) a O(k) según implementación de U_C por término reutilizando ancillas, o O(m) si se materializan todos los términos en paralelo), frente a persistentes que acumulan auxiliares no liberados si no se descomputan. Profundidad D ∝ p·(tiempo por capa U_C); escalado N->2N y 10N: datos ×2 y ×10, términos m ×2 y ×10, shots con ε_stat absoluto pueden crecer además con Var(E) ∝ N. T = Shots_totales / tasa de shots (shots/s de la plataforma): verificar T <= 3600 s (p.ej. a 10^4 shots/s, 5·10^8 shots tardarían 50.000 s > 3600 s, lo que muestra que T_max puede ser la restricción vinculante). Lógicos vs físicos: surface code distancia d_color, qubits físicos ≈ 2·d_color^2 por qubit lógico; para error lógico por puerta p_L y factor N_qubits·N_puertas·p_L << 1, con p_físico=10^-3 se necesita d_color del orden de decenas (p.ej. d≈15-25 → ~450-1250 físicos por lógico), y factor de tiempo de un ciclo de superficie (µs) multiplicado por T-gates vía destilación. Umbral N* se define donde presupuesto u óptimo clásico cruza (p.ej. máx N tal que Shots_totales <= 5e8 y T <= 3600 s dado shots/s y σ(E)). Pseudocodigo de función EstimarRecursos(N, p, eps, S_tasa) sin SDK.",
    "notes": "Penalizar en juez si multiplica por M_obs habiendo definido S ya como shots totales por punto, o si ignora 1/ε² = ×100."
  }
}
```

