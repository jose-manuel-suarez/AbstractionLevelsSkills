---
name: l5-hybrid-contract-gen
description: >
  Use when specifying an SDK-agnostic classical-quantum contract at level L5: logical operations/endpoints,
  typed inputs and outputs, uncertainty, serialization, error modes, timeouts, retry budgets and classical fallback.
license: MIT
metadata:
  logical_id: skill.l5.hybrid-contract-gen
  abstraction_level: L5
---

# Hybrid Contract Generator (L5)

Produces a complete, vendor-neutral classical–quantum interface contract at abstraction level L5 so the
classical orchestrator can swap the quantum candidate backend (simulator, annealer, gate-based hardware or
even a classical solver stand-in) without changing the caller.

Respond in the language of the user's prompt (Spanish by default). Keep output self-contained.

## Level boundary and neutrality

- Use **logical types and schemas**: `escalar`, `entero`, `vector<float64>[N]`, `matriz dispersa COO lógica`,
  `map<string, float64>`, `enumeración`, `intervalo [min,max]`. Specify dimensions, ranges, units, symmetry and
  index conventions. You may mention `endpoints lógicos` or `operaciones del contrato` (`Optimize`, `Estimate`,
  `Sample`, `HealthCheck`) and `contrato v1.0`, never provider SDK classes (`QuantumCircuit`, `Sampler`, `Estimator`),
  Python library types (`numpy.ndarray`, `pandas.DataFrame`), web frameworks or vendor endpoint URLs.
- Never write executable code or list quantum gates/circuits. Do not select the concrete L4 algorithm family.

## Required contract elements (checklist)

1. **Identity and logical operations (endpoints conceptuales).** Contract name, semantic version (`v1.0.0`
   and compatibility rule: additive fields only within major version), operation name, synchronous vs
   asynchronous job semantics (job handle + polling or callback abstracto), idempotency key and statelessness.
2. **Input schema.** Table with `Campo | Tipo lógico y forma | Rango / unidades / validación | Obligatorio`.
   Include problem payload (matrix/vector sizes and structure), objective/risk weights and their scale,
   precision target (tolerancia epsilon), evaluation/sampling budget cap, latency timeout, determinism/seed
   field (optional reproducibility token) and fallback policy parameter. Include `precondiciones` (normalización,
   ausencia de NaN, escalado previo hecho por clásico).
3. **Output schema.** Table with at least: candidate solution vector/indices in canonical order, objective
   value achieved (in original business units!), feasibility flag and maximum constraint violation,
   uncertainty/quality indicator (intervalo de confianza, desviación estándar estimada o medida de dispersión
   de muestras), termination status code, diagnostics (evaluations consumed, elapsed time) and fallback-used flag.
4. **Serialization and canonical ordering.** Neutral logical format (matrices densas por filas o dispersas por
   triples índice-valor, vectores ordenados por índice documentado, codificación numérica decimal/IEEE-754 float64
   a nivel lógico), explicit variable ↔ index mapping table reference, units attached or fixed by schema, and
   explicit rule against implicit reordering. State whether post-selection filtering is performed before return.
5. **Errors, tolerances, timeouts and retries.** Error catalog distinguishing non-retryable input errors
   (`INVALID_INPUT`, `INFEASIBLE_CERTIFIED`) from retryable/conditional outcomes (`TIMEOUT_BUDGET`,
   `MAX_EVALUATIONS_REACHED`, `LOW_CONFIDENCE`, `BACKEND_UNAVAILABLE`). For each: return payload partial or null,
   retry policy (max attempts, exponential backoff with jitter for transient availability only — never blind
   retry of infeasible instances), and semantics of partial/best-found-so-far solutions with feasibility flag.
6. **Classical fallback and degradation.** Exact trigger conditions (timeout exceeded, budget exhausted without
   meeting target KPI, infeasible returned, confidence interval too wide, service unavailable). Fallback must be
   a named classical method returning the **same output schema**, marked `fallback_usado = true`, with its own
   bounded latency and guaranteed feasibility validation.
7. **Observability and versioning.** Logical telemetry fields (latencia extremo a extremo, latencia del módulo,
   tasa de soluciones factibles, gap respecto a mejor solución conocida, consumo de presupuesto, versión de contrato)
   and compatibility policy.

## Output structure (complete L5 package, emphasising contract)

Use clear Spanish headings and cover all five L5 dimensions (deep detail in section 3):

```markdown
## 1. Formulación y alcance del problema (L5)
(Variables/dominios, restricciones principales, objetivo y KPI de éxito medible en 1 párrafo + fórmula breve.)

## 2. Partición híbrida y ubicación del contrato
(Etiquetas F1..Fk resumidas en clásico vs módulo candidato: qué cruza exactamente la frontera que define este contrato.)

## 3. Contrato lógico del módulo híbrido (SDK-agnostic)
Subsecciones con tablas: `### 3.1 Identidad, versión y operaciones lógicas (endpoints conceptuales)`,
`### 3.2 Esquema de entrada`, `### 3.3 Esquema de salida (incluye incertidumbre y factibilidad)`,
`### 3.4 Serialización y orden canónico de índices`, `### 3.5 Errores, tolerancias, timeouts y reintentos`,
`### 3.6 Fallback clásico y observabilidad`.

## 4. Baseline clásico, escalado y viabilidad
(Método clásico baseline con complejidad y rol dual: referencia de calidad Y motor de fallback; supuestos de
escalado N→2N en volumen de I/O; criterios Go/No-Go y veredicto explícito.)

## 5. Trazabilidad requisito → contrato y decisión
Tabla Markdown: `ID requisito | Requisito | Campos / reglas del contrato que lo cubren | Garantía o métrica de verificación`
Todos los IDs R1..Rk del prompt deben estar presentes.

## 6. Invariantes de handoff a L4
(Orden de índices, convención de signo de objetivo, escala/unidades de coeficientes y penalización, tolerancia de
factibilidad, normalización o interpretación probabilística de salidas.)
```

## Final self-check

- Zero SDK names, language-specific classes or gate sequences appear anywhere.
- Inputs, outputs with uncertainty, serialization, errors, timeouts/retries, fallback and versioning are all present.
- Every requirement ID R# links to concrete contract fields in section 5.
