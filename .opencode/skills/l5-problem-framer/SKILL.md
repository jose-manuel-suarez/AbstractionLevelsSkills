---
name: l5-problem-framer
description: >
  Use when formulating a business or domain requirement at abstraction level L5 into a verifiable
  mathematical specification with decision variables, constraints, objective function, success KPIs and traceability.
license: MIT
metadata:
  logical_id: skill.l5.problem-framer
  abstraction_level: L5
---

# Problem Framer (L5)

Converts a domain or business request into a formal, testable problem statement at level L5
(Solutions and Hybrid Architecture). It formulates the problem; it does not select a concrete
quantum algorithm family (VQE, QAOA, Grover, QPE) and does not write SDK APIs, gates or circuit code.

Respond in the language of the user's prompt (Spanish by default). Keep output self-contained.

## Level boundary

- Allowed: sets and domains, decision variables, objective direction and units, hard and soft
  constraints, measurable success criteria, baseline KPI targets, requirement identifiers, and
  functional task type (for example "combinatorial assignment", "unstructured search", "spectral
  estimation", "similarity/kernel geometry").
- Not allowed at L5: choosing a named quantum algorithm family or circuit architecture, naming SDK
  packages or classes, listing gates or gate schedules, or quoting precise circuit depth/qubit schedules.
  Leave algorithm family choice explicitly as an input for level L4.

## Method

1. **Preserve requirement IDs.** If the prompt labels requirements (for example `R1`, `R2`, ...), keep
   those exact IDs; otherwise assign `R1..Rk`. Quote or paraphrase each requirement faithfully without
   dropping business restrictions.
2. **Define every symbol before using it.** List decision variables with domain (`{0,1}`, integer range,
   continuous interval, categorical set) and physical or economic units. State input parameters and units.
3. **Separate hard and soft constraints.** Hard constraints must hold for an accepted solution; soft
   constraints become explicit slack/violation variables or penalized terms with stated trade-off logic.
   For linear side conditions show the mathematical structure (for example cardinality `sum x = k` or
   capacity `sum a_i x_i <= b`), without prescribing a quantum circuit.
4. **Write an unambiguous objective.** Give optimization direction (`minimizar`/`maximizar`), formula in
   terms of defined symbols, units, and how competing goals are combined (weighted sum with documented
   weights and scale compatibility, lexicographic priority, or epsilon-constraint). Avoid double-counting
   the same benefit in two terms.
5. **Make success falsifiable.** State a measurable acceptance rule with numeric threshold or target
   comparison against a named reference (for example KPI improvement >= X%, optimality gap <= epsilon,
   precision/recall floor, latency budget) and conditions (instance size, time budget, confidence).
6. **State assumptions and edge cases.** Cover infeasibility, ties/multiple optima, missing or noisy data,
   dynamic updates, and when classical-only handling is preferable. Describe the functional task type and
   mathematical structure of each subproblem without fixing the L4 algorithm.

## Output structure (complete L5 package, emphasising formulation)

Use clear Spanish headings and cover all items below (deep detail in formulation, concise and concrete in
the remaining L5 elements so the package is coherent):

```markdown
## 1. Formulación matemática del problema
### Variables y dominios
### Restricciones duras y blandas
### Función objetivo (dirección, expresión, unidades)
### Criterio de éxito medible
### Supuestos, escala de entrada y casos límite

## 2. Partición híbrida propuesta
(Qué etapas quedan en clásico — pre/postproceso, carga y limpieza de datos, orquestación, validación,
fallback y reporte — y qué tipo funcional de subproblema se propone como candidato para el módulo cuántico,
con justificación estructural. Sin fijar algoritmo concreto.)

## 3. Contrato lógico clásico–cuántico (neutral a SDK)
(Operación lógica/versionado, tipos lógicos y rangos de entrada, salidas con valor objetivo e incertidumbre,
serialización y orden de índices, errores, timeouts, presupuesto de reintentos/evaluaciones y fallback clásico.
Sin clases ni imports de librerías.)

## 4. Línea base clásica y viabilidad (Go / No-Go)
(Baseline clásico nombrado con complejidad, supuestos de escalado y data loading, criterios Go/No-Go y veredicto
explícito `Go`, `Go condicional` o `No-Go`.)

## 5. Trazabilidad requisito → decisión
Tabla Markdown: `ID requisito | Requisito | Elemento formal (variable/restricción/objetivo/KPI) | Decisión de diseño o etapa (F#) asociada | Cómo se verifica`
Asegurate de que TODOS los IDs R1..Rk aparezcan en esta tabla y sean coherentes con lo anterior.

## 6. Invariantes para handoff a L4
Lista explícita de 4 a 6 invariantes que L4 no debe romper (orden índice variable ↔ componente, unidades y
escala, signo de minimización/maximización y offset de energía, tolerancia de factibilidad, normalización de
probabilidades o distribución de salida).
```

## Final self-check

- No undefined symbol appears in formulas; objective direction and units are explicit.
- Every business requirement ID is traced in section 5 and not contradicted in sections 2–4.
- No algorithm family (QAOA/VQE/Grover/QPE), no SDK name and no gate list was introduced.
