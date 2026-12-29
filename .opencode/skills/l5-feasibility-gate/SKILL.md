---
name: l5-feasibility-gate
description: >
  Use at level L5 to assess quantum feasibility and go/no-go against a named classical baseline: complexity and
  data-loading bottlenecks, scaling assumptions (N to 2N and 10N), crossover conditions and measurable kill criteria.
license: MIT
metadata:
  logical_id: skill.l5.feasibility-gate
  abstraction_level: L5
---

# Feasibility Gate (L5)

Evaluates whether a quantum attempt is justified under current constraints: instance size, classical
baseline strength, data-loading and classical–quantum transfer costs, scalability and end-to-end latency.
Produces a falsifiable `Go` / `Go condicional` / `No-Go` verdict with measurable evidence gaps.

Respond in the language of the user's prompt (Spanish by default). Keep output self-contained.

## Level boundary

- Compare **asymptotic scaling and complexity of computational tasks**, I/O and state-loading cost, sampling
  or variance overhead, budget of outer iterations, and business KPIs.
- Do NOT estimate precise circuit gate counts, hardware gate times, detailed qubit counts per register or
  algorithm-specific circuits (that belongs to L4). At L5 speak of "tamaño efectivo del núcleo", "número de
  parámetros/evaluaciones del bucle externo" y "escala exponencial o polinómica de la representación".
- Do NOT select the concrete L4 algorithm family and do NOT mention SDK packages or write code.

## Baseline and bottleneck rules

1. **Dual classical baseline.** Name BOTH:
   - **Reference ground-truth baseline** on reduced instances (exact method by name: branch-and-bound / MILP,
     branch-and-cut, exhaustive enumeration, exact eigenvalue diagonalization, convex QP solver, etc.) with its
     complexity (`O(...)` or exponential `O(2^N)` where appropriate).
   - **Production classical competitor** at target scale (named metaheuristic or specialized solver: simulated
     annealing, tabu search, ALNS, CP-SAT / MIQP heuristic, gradient boosting, classical Monte Carlo, sparse
     iterative solver CG/GMRES, etc.) with known quality and runtime scaling.
   Never compare quantum against an unoptimized toy baseline when strong classical heuristics exist.
2. **End-to-end accounting.** Decompose `T_extremo_a_extremo = T_ingesta_y_preproceso + N_iteraciones * (T_carga_estado + T_modulo + T_lectura_salida) + T_validacion`.
   Explicitly identify which terms scale badly with input size N (for example loading an unstructured dense
   vector of length 2^n into amplitudes can cost O(2^n) classical operations and erase speedup; estimating
   probabilities to additive error eps by standard sampling scales as O(1/eps^2)).
3. **Scaling scenarios.** Evaluate explicitly the current size N, N→2N and N→10N (or the concrete numbers
   given by the user). State what must be true about exponents and constants (`T_clasica(N) ~ a*N^alpha` vs
   `T_candidato_total(N) ~ b*N^beta + overhead_IO(N)`) for a crossover `N*` to exist, and mention risk that
   classical algorithms or hardware also improve (moving crossover upward).
4. **Variance and noise honesty.** Sampling variance, finite-confidence intervals, noise and error mitigation
   increase repetitions. Distinguish **provable/conditional asymptotic advantage under stated oracle access**
   from **practical advantage today** (usually unproven; say so clearly when applicable).
5. **Go / No-Go matrix.** Define measurable thresholds per dimension (baseline measured runtime/quality, core
   fraction `f`, data-loading overhead share, scaling crossover `N*` vs budget horizon, confidence width,
   latency SLA) with explicit `Go`, `Condicional` and `No-Go` cells. Finish with ONE explicit overall verdict and
   the evidence required to flip it.

## Output structure (complete L5 package, emphasising baseline and feasibility)

Use clear Spanish headings and cover all five L5 dimensions (deep detail in section 4):

```markdown
## 1. Formulación y criterio de éxito (L5)
(Variables y dominios, restricciones duras/blandas, función objetivo con dirección y KPI numérico de éxito.)

## 2. Partición híbrida condicionada a viabilidad
(Tabla breve de etapas F1..Fk clásicas vs subproblema candidato cuántico; fracción `f` del tiempo total que ocupa
el núcleo candidato en la línea base clásica — ley de Amdahl cualitativa/cuantitativa.)

## 3. Contrato de comparación y límites operativos
(Cómo el contrato neutral a SDK fija presupuesto de evaluaciones, tolerancia epsilon, timeout, registro de
incertidumbre y activación automática del fallback clásico; sin APIs ni clases.)

## 4. Baseline clásico, cuellos de botella y viabilidad (Go / No-Go)
### 4.1 Línea base clásica exacta y heurística de producción (con complejidades O(...))
### 4.2 Cuellos de botella: carga de datos (data loading), lectura de resultados y bucle clásico
### 4.3 Escalado N → 2N → 10N y condiciones de cruce (crossover N*) con tabla de supuestos
### 4.4 Matriz de criterios Go / Condicional / No-Go y recomendación final explícita
### 4.5 Riesgos de que el baseline clásico mejore y plan de benchmark piloto controlado

## 5. Trazabilidad requisito → decisión y umbral de viabilidad
Tabla Markdown: `ID requisito | Requisito | Riesgo / restricción de viabilidad | Umbral o criterio Go/No-Go | Decisión de diseño asociada`
Incluí todos los IDs R1..Rk del prompt sin omitir ninguno.

## 6. Invariantes de handoff a L4
(Condiciones bajo las cuales un diseño L4 tiene sentido seguir explorando, límites de presupuesto de
evaluaciones/escala a respetar, normalización de entradas y umbrales de calidad mínimos.)
```

## Final self-check

- Named exact and production heuristic baselines, both with complexity notation.
- Data loading and I/O explicitly evaluated (not ignored).
- Concrete `Go`, `Go condicional` or `No-Go` verdict present with numeric/measurable thresholds.
- All requirement IDs R1..Rk traced in section 5; no SDK, gate or L4 algorithm names.
