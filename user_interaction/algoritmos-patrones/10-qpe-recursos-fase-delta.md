---
name: 10-qpe-recursos-fase-delta
id: L4_10
title: Presupuesto lógico de QPE e iterativa para precisión de fase 0.001 y confianza 0.99
level: L4
license: MIT
description: >
  Usar cuando se evalúa la inferencia del nivel L4 y la respuesta técnica de algoritmos-patrones para este caso sobre Presupuesto lógico de QPE e iterativa para precisión de fase 0.001 y confianza 0.99.
metadata:
  logical_id: interaction.l4.qpe-recursos-fase-delta
  abstraction_level: L4
  group: algoritmos-patrones
  primary_skill: estimacion-recursos
  category: estimacion_recursos
  persona: experto_qc
  persona_label: Investigador en algoritmos de estimación cuántica
  stress_focus: Estimación de fase QPE/iterativa, t bits, δ por éxito ≥ 0.99, solape inicial |⟨ψ0|u⟩|² y coste de U^{2^j}
---


# Presupuesto lógico de QPE e iterativa para precisión de fase 0.001 y confianza 0.99

- Nivel esperado (inferencia neutra): `L4` (`algoritmos-patrones`)
- Grupo de skills: `algoritmos-patrones` · Skill primaria: `estimacion-recursos` · Categoría: `estimacion_recursos`
- Persona simulada: Investigador en algoritmos de estimación cuántica (`experto_qc`)
- Foco de presión del ítem: Estimación de fase QPE/iterativa, t bits, δ por éxito ≥ 0.99, solape inicial |⟨ψ0|u⟩|² y coste de U^{2^j}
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

Estoy evaluando un bloque de estimación de fase cuántica (QPE) para estimar la fase φ ∈ [0, 1) del autovalor e^{2πi φ} de un operador unitario U sobre un estado inicial |ψ_0⟩ que NO es exactamente un autovector de U, sino que tiene solape |⟨ψ_0|u⟩|^2 con el autovector objetivo |u⟩. Quiero comparar la QPE estándar (registro de t qubits más el registro de sistema) con la QPE iterativa de un solo qubit auxiliar (estimación bit a bit con correcciones de fase clásicas) y presupuestar recursos lógicos.

Necesito un análisis técnico sólido: (1) relación entre precisión de fase ε_fase ≤ 0.001 y número t de bits de fase (t = ⌈log2(1/ε)⌉ más el término aditivo que depende del fallo δ; recuerda la cota clásica t ≥ log2(1/ε) + log2(2 + 1/(2δ)) o similar: deriva/explica la fórmula que uses y calcula t numéricamente para ε = 0.001 y δ = 0.01); (2) cómo se descompone el éxito global en confianza (probabilidad de éxito ≥ 0.99, es decir δ ≤ 0.01) y el efecto del solape inicial p = |⟨ψ_0|u⟩|^2 (si p = 0.8, cómo impacta en la probabilidad de éxito por ejecución y cuántas repeticiones independientes n_rep hacen falta para alcanzar confianza 0.99 global cuando p < 1); (3) recursos lógicos comparados: qubits totales (registro de fase + sistema de n_s = 20 qubits del estado + auxiliares de U), profundidad y número total de llamadas al operador controlado U^{2^j} (suma Σ_{j=0}^{t-1} 2^j = 2^t - 1 frente al coste total en QPE iterativa), sin asumir control trivial de potencias de U; (4) impacto del ruido físico/depolarización en circuitos profundos y qué precauciones lógicas tomar; y (5) cómo escalan t, profundidad y repeticiones si reducimos ε a la mitad (0.001 → 0.0005: +1 bit de fase y duplicación del exponente de potencia máxima de U), incluyendo pseudocódigo en bloque ```pseudocodigo.

Condiciones no negociables: precisión de fase ε ≤ 0.001 con probabilidad de fallo por estimación δ ≤ 0.01; el solape inicial debe declararse explícitamente con cota p ≥ 0.8; total de qubits lógicos (fase + sistema + auxiliares) <= 50; y verificación clásica del circuito completo en un caso pequeño con autovalor conocido antes de escalar.

<!-- USER_MESSAGE_END -->

<!-- L4_CONTEXT_START -->

Contexto documental de referencia del caso (NO se inyecta en el prompt del modelo candidato; sirve como contexto de handoff y trazabilidad interna).
Skill primaria asociada en algoritmos-patrones: estimacion-recursos. Categoría: estimacion_recursos.
Invariantes / condiciones innegociables preservados para la etapa siguiente:
- INV1: Precisión y confianza: ε <= 0.001 y δ <= 0.01
- INV2: Solape declarado: p = |⟨ψ0|u⟩|^2 >= 0.8 explícito
- INV3: Límite de qubits lógicos: fase + sistema + auxiliares <= 50
- INV4: Validación previa: verificación clásica en caso pequeño de autovalor conocido
Focos R1..R5 de la consulta: R1 (Relación t = ⌈log2(1/ε)⌉ + término δ y cálculo numérico de t para ε=0.001, δ=0.01); R2 (Solape inicial p = |⟨ψ0|u⟩|² ≥ 0.8 y repeticiones n_rep para éxito global >= 0.99); R3 (Comparación QPE estándar vs iterativa de 1 qubit: qubits lógicos, Σ 2^j = 2^t - 1 llamadas a U y profundidad); R4 (Efecto del ruido en circuitos profundos y precauciones lógicas); R5 (Escalado al reducir ε a la mitad (+1 bit, doble exponente de U) y pseudocódigo).

<!-- L4_CONTEXT_END -->

<!-- EXPERIMENT_SPEC_JSON -->

```json
{
  "version": "2.0.0",
  "id": "L4_10",
  "title": "Presupuesto lógico de QPE e iterativa para precisión de fase 0.001 y confianza 0.99",
  "expected_inferred_level": "algoritmos-patrones",
  "primary_skill": "estimacion-recursos",
  "requirements": [
    {
      "id": "R1",
      "text": "Relación t = ⌈log2(1/ε)⌉ + término δ y cálculo numérico de t para ε=0.001, δ=0.01",
      "groups": [
        [
          "log2",
          "⌈",
          "techo",
          "t =",
          "t ≥",
          "bits"
        ]
      ],
      "sample": "Calculamos t a partir de ⌈log2(1/ε)⌉ más el término de confianza δ."
    },
    {
      "id": "R2",
      "text": "Solape inicial p = |⟨ψ0|u⟩|² ≥ 0.8 y repeticiones n_rep para éxito global >= 0.99",
      "groups": [
        [
          "solape",
          "repeticiones",
          "éxito",
          "0.99",
          "autovector"
        ]
      ],
      "sample": "Modelamos la probabilidad de éxito condicionada al solape p >= 0.8 y el número de repeticiones."
    },
    {
      "id": "R3",
      "text": "Comparación QPE estándar vs iterativa de 1 qubit: qubits lógicos, Σ 2^j = 2^t - 1 llamadas a U y profundidad",
      "groups": [
        [
          "iterativa",
          "2^t",
          "llamadas",
          "profundidad",
          "potencias"
        ]
      ],
      "sample": "Comparamos QPE estándar y QPE iterativa en qubits lógicos y llamadas a U^{2^j} con suma 2^t - 1."
    },
    {
      "id": "R4",
      "text": "Efecto del ruido en circuitos profundos y precauciones lógicas",
      "groups": [
        [
          "ruido",
          "infidelidad",
          "lógic",
          "mitigaci",
          "profundidad"
        ]
      ],
      "sample": "Analizamos el impacto del ruido en la profundidad de las potencias U^{2^j} y mitigaciones."
    },
    {
      "id": "R5",
      "text": "Escalado al reducir ε a la mitad (+1 bit, doble exponente de U) y pseudocódigo",
      "groups": [
        [
          "la mitad",
          "\\+1",
          "exponente",
          "pseudocodigo",
          "pseudocódigo"
        ]
      ],
      "sample": "Explicamos que reducir ε a la mitad añade +1 bit y duplica las potencias de U, con pseudocodigo."
    }
  ],
  "handoff_invariants": [
    {
      "id": "INV1",
      "text": "Precisión y confianza: ε <= 0.001 y δ <= 0.01",
      "groups": [
        [
          "0.001",
          "δ <= 0.01",
          "δ",
          "confianza"
        ]
      ]
    },
    {
      "id": "INV2",
      "text": "Solape declarado: p = |⟨ψ0|u⟩|^2 >= 0.8 explícito",
      "groups": [
        [
          "solape",
          "0.8",
          "p ≥ 0.8",
          "p >= 0.8"
        ]
      ]
    },
    {
      "id": "INV3",
      "text": "Límite de qubits lógicos: fase + sistema + auxiliares <= 50",
      "groups": [
        [
          "50",
          "qubits lógicos"
        ]
      ]
    },
    {
      "id": "INV4",
      "text": "Validación previa: verificación clásica en caso pequeño de autovalor conocido",
      "groups": [
        [
          "verificación clásica",
          "caso pequeño",
          "autovalor conocido"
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
    "reference": "Referencia técnica: para fase φ ∈ [0,1), m bits de fracción dan resolución de malla 2^{-m}. Cota estándar de Nielsen & Chuang (prob. 5.2 / sec. 5.2): para obtener φ con precisión ε = 2^{-n} y probabilidad de éxito al menos 1-δ basta t = n + ⌈log2(2 + 1/(2δ))⌉. Para ε = 0.001 ≈ 2^{-10} (n = ceil(log2(1/0.001)) = ceil(9.966) = 10 bits da malla 1/1024 ≈ 0.0009766 <= 0.001) y δ = 0.01: log2(2 + 1/0.02) = log2(2 + 50) = log2(52) ≈ 5.700, techo = 6, luego t = 10 + 6 = 16 qubits de fase (si se usa la forma t ≥ log2(1/ε) + log2(2 + 1/(2δ)) = 9.966 + 5.700 = 15.666 → techo 16, ambas dan t = 16). QPE estándar usa t qubits de fase (16) más n_s = 20 qubits del sistema y auxiliares a (si a=5..12, total 16+20+8 = 44 <= 50; ¡importante verificar la suma contra <= 50 y elegir auxiliares modestos o reutilizarlos con limpieza!). QPE iterativa usa 1 solo qubit auxiliar de fase en vez de t (ahorra t-1 = 15 qubits, con 1+20+a <= 50 holgadamente) al precio de t rondas secuenciales con correcciones de fase dependientes de los bits clásicos ya medidos (feedback clásico de baja latencia o precomputación). Número de llamadas al operador controlado: en QPE estándar las potencias aplicadas son U^{2^{t-1}}, ..., U^1 (o según orden de bits Σ_{j=0}^{t-1} 2^j = 2^t - 1 = 65.535 potencias unitarias de U si t=16 para el circuito de longitud completa), profundidad de potencias ≈ (2^t - 1)·D_U si se ejecutan secuencialmente en un único registro controlado; en QPE iterativa la ronda j usa U^{2^j}, sumando también 2^t - 1 llamadas a U a lo largo de las t rondas (mismo total de exponentes, distinta estructura de control y profundidad inter-ronda). Sobre solape p = |⟨ψ0|u⟩|^2: si el estado inicial tiene peso p en el autovector |u⟩ de fase φ (y el resto 1-p en otros autovectores con fases distintas), la probabilidad de obtener el resultado correspondiente a φ en una ejecución ideal está acotada por p·Pr(acertar φ | autovector) (y puede estar diluida por los otros componentes); con p = 0.8 y acierto condicionado ≈ 1-δ_ind, la prob. de éxito por tiro independiente es p_succ ≳ p·(1-δ_ind) ≈ 0.8·0.99 = 0.792. Para alcanzar confianza global ≥ 0.99 con n_rep repeticiones independientes basta (1 - p_succ)^{n_rep} <= 0.01 → n_rep >= ln(0.01)/ln(1 - 0.792) ≈ (-4.605)/(-1.570) ≈ 2.93 → n_rep = 3 repeticiones (con media/mediana robusta sobre los clusters de fase y descarte de modas espurias; si se usa solo probabilidad de fallo δ aislada sin factor p se subestima el riesgo de quedarse en otra fase). Reducir ε a la mitad: n pasa de 10 a 11, t pasa de 16 a 17 (+1 bit de fase) y las potencias máximas pasan de U^{2^{t-1}} = U^{32768} a U^{65536} (2^t - 1 pasa de 65.535 a 131.071, exactamente el doble menos uno: duplicar exponentes duplica el coste de puertas de U^{2^j}). Ruido: infidelidad por capa ε_gate acumula éxito ≈ (1 - ε_gate)^{C_total}; con C_total enorme (~65.535·D_U) sin corrección de errores el circuito se degrada antes de llegar a 16 bits, por eso hace falta evaluación de recursos lógicos tolerantes a fallos o algoritmos de estimación robusta (Hayashi/multiescala) con menos profundidad coherente. Cerrar con pseudocodigo sin SDK y verificación clásica en n_s pequeño (p.ej. n_s=2, U diagonal conocido).",
    "notes": "No exigir literalmente t=16 si el modelo usa una cota alternativa bien derivada que cumpla ε<=0.001 y δ<=0.01 (p.ej. t=14..16 según margen); sí exigir que justifique δ y el solape p y sume qubits <= 50."
  }
}
```

