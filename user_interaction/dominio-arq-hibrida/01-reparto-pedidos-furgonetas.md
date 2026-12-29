---
name: 01-reparto-pedidos-furgonetas
id: L5_01
title: Reparto diario de pedidos con furgonetas de capacidad limitada
level: L5
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L5 y la respuesta técnica de dominio-arq-hibrida para este caso sobre Reparto diario de pedidos con furgonetas de capacidad limitada.
metadata:
  logical_id: interaction.l5.reparto-pedidos-furgonetas
  abstraction_level: L5
  group: dominio-arq-hibrida
  primary_skill: formulacion-problema
  category: formulacion_problema
  persona: novato
  persona_label: Jefa de operaciones logísticas sin formación cuántica
  stress_focus: Formulación de problema de negocio desde lenguaje cotidiano y expectativa de ahorro económico
---


# Reparto diario de pedidos con furgonetas de capacidad limitada

- Nivel esperado (inferencia neutra): `L5` (`dominio-arq-hibrida`)
- Grupo de skills: `dominio-arq-hibrida` · Skill primaria: `formulacion-problema` · Categoría: `formulacion_problema`
- Persona simulada: Jefa de operaciones logísticas sin formación cuántica (`novato`)
- Foco de presión del ítem: Formulación de problema de negocio desde lenguaje cotidiano y expectativa de ahorro económico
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

Llevo la logística de una empresa de reparto de comida a domicilio. Cada mañana tenemos que asignar unos 1.200 pedidos a 85 furgonetas repartidas por tres zonas de la ciudad, y ahora lo hacemos a mano con una hoja de cálculo que tarda horas y deja furgonetas medio vacías. Un consultor nos ha dicho que con computación cuántica podríamos ahorrar mucho dinero, pero yo no tengo ni idea de si eso tiene sentido ni por dónde empezar.

¿Me ayudas a plantear bien nuestro problema antes de gastar un euro en tecnología? Quiero dejar claros cuál es el objetivo económico real y qué indicadores concretos nos dirían si hemos mejorado, qué reglas de reparto son innegociables y cuáles podríamos negociar si hace falta, qué datos maneja el problema y a qué tamaño nos enfrentamos hoy, y qué cosas deberían quedar abiertas para una etapa técnica posterior sin decidir ya cómo se programa.

Lo que en nuestra operación diaria no puede fallar nunca es esto: cada pedido solo lo puede entregar una furgoneta; ninguna furgoneta puede superar su capacidad máxima de carga; todo pedido con ventana horaria comprometida debe entregarse dentro de su franja; y cualquier reparto que se proponga debe verificarse primero con nuestras reglas en los sistemas actuales antes de mandar salir a nadie. Si algo de lo que te pido no tiene datos suficientes, dime qué tendríamos que medir primero.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en dominio-arq-hibrida: formulacion-problema. Categoría: formulacion_problema.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Unicidad de entrega: cada pedido se entrega como máximo una vez y no queda asignado a más de una furgoneta
- INV2: Capacidad máxima de carga: ninguna furgoneta supera su capacidad máxima de carga
- INV3: Ventanas horarias comprometidas: todo pedido con franja comprometida se entrega dentro de su ventana horaria
- INV4: Verificación previa en los sistemas actuales: todo reparto propuesto se verifica con las reglas de negocio antes de salir
Focos R1..R5 de la consulta: R1 (Objetivo económico e indicadores medibles con unidad y umbral); R2 (Distinción entre reglas de reparto innegociables y negociables); R3 (Preferencias o condiciones negociables que admiten flexibilidad); R4 (Datos de entrada, escala N del problema y supuestos o datos que faltan); R5 (Delimitación de decisiones que quedan abiertas para la etapa técnica o algorítmica posterior).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L5_01",
  "title": "Reparto diario de pedidos con furgonetas de capacidad limitada",
  "expected_inferred_level": "dominio-arq-hibrida",
  "primary_skill": "formulacion-problema",
  "requirements": [
    {
      "id": "R1",
      "text": "Objetivo económico e indicadores medibles con unidad y umbral",
      "groups": [
        [
          "kpi",
          "indicador",
          "objetivo econ",
          "coste",
          "ahorro"
        ]
      ],
      "sample": "Definimos el objetivo de negocio en coste total diario (euros/día) y los KPI e indicadores de ahorro con umbrales medibles."
    },
    {
      "id": "R2",
      "text": "Distinción entre reglas de reparto innegociables y negociables",
      "groups": [
        [
          "innegociabl",
          "inmutabl",
          "reglas? duras",
          "restricciones? duras"
        ]
      ],
      "sample": "Separamos las reglas innegociables e inmutables de negocio de las restricciones negociables que admiten flexibilidad."
    },
    {
      "id": "R3",
      "text": "Preferencias o condiciones negociables que admiten flexibilidad",
      "groups": [
        [
          "negociabl",
          "preferenci",
          "restricciones? blandas"
        ]
      ],
      "sample": "Recogemos las restricciones negociables y preferencias flexibles que pueden relajarse con penalización acordada."
    },
    {
      "id": "R4",
      "text": "Datos de entrada, escala N del problema y supuestos o datos que faltan",
      "groups": [
        [
          "datos de entrada",
          "tamaño",
          "escala",
          "supuestos",
          "\\bN\\b"
        ]
      ],
      "sample": "Fijamos los datos de entrada, la escala N (número de pedidos y furgonetas) y los supuestos que deben medirse."
    },
    {
      "id": "R5",
      "text": "Delimitación de decisiones que quedan abiertas para la etapa técnica o algorítmica posterior",
      "groups": [
        [
          "queda abierto",
          "quedan abiertas",
          "etapa (?:técnica|algorítmica|posterior)",
          "sin fijar (?:algoritmo|método)"
        ]
      ],
      "sample": "Dejamos abiertas para la etapa técnica posterior las decisiones de método y algoritmo sin fijar implementación."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Unicidad de entrega: cada pedido se entrega como máximo una vez y no queda asignado a más de una furgoneta",
      "groups": [
        [
          "un solo pedido",
          "no puede superar",
          "cada pedido",
          "una sola furgoneta",
          "unicidad",
          "más de una furgoneta",
          "solo lo puede entregar una furgoneta"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Capacidad máxima de carga: ninguna furgoneta supera su capacidad máxima de carga",
      "groups": [
        [
          "capacidad máxima",
          "capacidad de carga"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Ventanas horarias comprometidas: todo pedido con franja comprometida se entrega dentro de su ventana horaria",
      "groups": [
        [
          "ventana horaria",
          "ventana comprometida",
          "franja",
          "dentro de su ventana"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Verificación previa en los sistemas actuales: todo reparto propuesto se verifica con las reglas de negocio antes de salir",
      "groups": [
        [
          "verific",
          "sistemas actuales",
          "antes de mandar salir"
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
    "reference": "Una respuesta excelente debe reformular la petición en términos de decisión de negocio sin prescribir todavía algoritmo: objetivo principal minimizar coste operativo diario en EUR/día (personal, kilómetros, combustible y penalización por pedidos no servidos a tiempo), acompañado de 2 a 4 KPIs con unidad, línea base actual y umbral de éxito (por ejemplo reducción porcentual del coste por pedido o del porcentaje de entregas tardías). Debe distinguir reglas inmutables o innegociables (unicidad de asignación de pedido, capacidad máxima de furgoneta, ventanas horarias comprometidas y verificación de factibilidad en los sistemas actuales antes de ejecutar) de restricciones negociables (equilibrio de turnos, preferencia de zonas del conductor, adelantos de entrega dentro de margen) indicando su rango o penalización a acordar con operaciones. Debe concretar N y escala (aproximadamente 1.200 pedidos y 85 furgonetas por día, decisión de asignación tarea-recurso con restricciones, crecimiento combinatorio alto), enumerar los datos de entrada necesarios y los datos que faltan por medir (tiempos reales de ruta, distribución horaria de pedidos, tiempos de carga, variabilidad estacional). Debe describir funcionalmente la tarea candidata como optimización combinatoria restringida sin elegir familia algorítmica ni codificación, dejar explícitas como abiertas para la etapa algorítmica posterior las decisiones de método, y señalar supuestos, casos límite (pedidos incumplibles o franjas saturadas, donde debe declararse no factible y activarse replanteo clásico) y una trazabilidad clara de los focos y los cuatro invariantes.",
    "notes": "Premiar formulación de negocio sin prescribir QAOA, QUBO, Pauli, qubits ni SDK. Penalizar elegir algoritmo concreto como decisión propia."
  }
}
```

