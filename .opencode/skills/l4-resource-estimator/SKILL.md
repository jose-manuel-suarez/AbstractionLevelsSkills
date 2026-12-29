---
name: l4-resource-estimator
description: >
  Use at abstraction level L4 (Algorithms) to estimate logical quantum resources (data/slack/ancilla qubits,
  depth/layers, oracle queries, shot budgets, variance and N to 2N scaling) for a chosen algorithm family and encoding,
  with consistent formulas and sensitivity ranges, without SDK code or gate-level synthesis.
license: MIT
metadata:
  logical_id: skill.l4.resource-estimator
  abstraction_level: L4
---

# Logical Resource Estimator (L4)

Estimates logical resource budgets at abstraction level L4 with explicit assumptions, formulas, numeric values or
ranges and sensitivity to precision/noise. It chooses the compatible family and encoding so that every resource
number is derived from the stated model rather than guessed.

Respond in the language of the user's prompt (Spanish by default). Keep output self-contained.

## Level boundary and precision standards

- Allowed at L4: logical qubit counts by register, parameter/layer counts (`p`, `t`, depth of ansatz), oracle query
  counts, block-level depth scalings (`O(p)`, `O(t·D_U)`, `O(2^t)`), shot budgets `S` and total measurements,
  condition-number/variance factors (`κ`, `1/δ^2`), and asymptotic `O(...)` expressions.
- Distinguish **profundidad lógica en capas del ansatz** from **profundidad sintetizada en puertas físicas**: this
  skill works at logical L4 depth (in block/cost-unitary/rotation terms). Do not decompose into hardware gates or
  quote gate-level nanosecond schedules (those belong to L3/L2).
- Not allowed at L4: SDK names/classes, executable code, gate-by-gate listings.
- Every estimate must state: (a) formula with symbols defined, (b) numeric point estimate and/or plausible range
  (optimistic / base / conservador), and (c) assumptions (connectivity, oracle cost `D_orac`, noise-free logical model
  vs noisy overhead).

## Resource formulas by family (use the ones matching your design)

Define first the problem size carefully (number of binary variables `N_v`, matrix dimension `D_mat = 2^n`,
graph vertices `N_v` and edges `E`, number of spin-orbitals `N_so`, training samples `N_train` and features `d`,
amplitude samples/grid size `2^{n_grid}`, search space `N_cand` and number of solutions `M`, precision `ε` and
confidence `1 - δ`, condition number `κ`, sparsity `s`):

- **Grover / amplitude amplification:**
  - Search qubits `n_search = ceil(log2(N_cand))` (e.g. `N_cand = 4096 = 2^12` → `n_search = 12` qubits de búsqueda;
    add ancillas of the oracle explicitly, typically `+5` a `+50` logical ancillas or `O(polylog)` depending on
    reversible predicate complexity; total range given as interval, not single exact integer).
  - Optimal iterations `k ≈ (π/4)·sqrt(N_cand / M)` (for `M = 1, N = 4096`: `k ≈ (π/4)·64 ≈ 50`, NEVER `N` or `N/2`
    iterations). Note overshoot risk for small `M` and exact-angle or fixed-point variants.
  - Queries to oracle `Q ≈ k = O(sqrt(N_cand/M))` per run; success probability `sin^2((2k+1)θ)` with `sin^2 θ = M/N`.
  - Total block work `∝ k · D_orac` (depth scales linearly with `D_orac` per iteration, `D_orac` = logical depth of
    reversible predicate). For SAT with `N_vars` variables and `M` solutions in space `2^{N_vars}`, `n_search = N_vars`
    (e.g. `N_vars = 16` → 16 search qubits; if `M = 64`, `k ≈ (π/4)·sqrt(65536/64) = (π/4)·32 ≈ 25`). Warn that `M` is
    often unknown → use amplitude amplification with geometric search / BBHT schedule (`O(sqrt(N/M))` expected).
- **QAOA:**
  - Qubits: `N_vars` for plain binary encoding; add slack bits (`N_slack = sum_r ceil(log2(b_r+1))`) if inequality
    slack encoding used; for one-hot over `K` choices per item `N_items·K` (or `N_items·(K-1)` domain-wall).
  - Depth: `p` layers → `2p` cost/mixer block evaluations; logical depth per layer depends on graph degree `w` and
    interaction weights (conectividad `w` 2-local: cost layer depth `O(w)` parallelizable if hardware connects
    neighbours; on sparse connectivity approximate `O(p·w)` logical block depth without routing penalty details).
    Typical heuristic `p ∈ [1, 10]` (start `p = 1..4`, `p <= 10` for hard instances; parameter vector size `2p`).
  - Shots and evaluations: variance of cost estimator depends on graph weights; `S_shots ≈ O(1/δ^2)` samples per
    parameter evaluation for target error `δ` (typical practical `500`–`100.000` shots per evaluation; state range
    used); total shots `S_total = N_outer_evals · p` independent? NO: each cost evaluation needs `S_shots` shots of
    the full `p`-layer circuit → `S_total = N_evals_optimizer · S_shots` (`N_evals_optimizer` typical `50`–`2000`).
  - Note `p` grows if constraints are stiff (`P` large) or approximation ratio target tightens; heuristic, no
    universal guarantee of beating classical solvers at moderate `N`.
- **VQE:**
  - Qubits: `N_q = N_spin_orbitals` under Jordan–Wigner before symmetry tapering (e.g. minimal H2 basis 4 spin-orbitals
    → `4` qubits de datos; small extra ancilla/ optimizer overhead negligible at logical level, quote `4`–`6` range
    if discussing tapering/basis choices and explain clearly why).
  - Ansatz depth: `p_layers` repetitions of excitation blocks; typical `p ∈ [1, 20]` depending on ansatz (`hardware-efficient`
    vs chemically inspired UCCSD: UCCSD layer count often 1 Trotter step but many Pauli strings — distinguish `p_layers`
    from number of Pauli terms `M_P`!). Give both `p` and parameter count `N_params` and Pauli term count `M_P`
    (molecular Hamiltonians: `M_P = O(N_so^4)` worst case, e.g. ~15–16 Pauli terms for minimal H2 in a given basis,
    hundreds/thousands for larger active spaces; grouping commuting terms reduces distinct measurement circuits
    to `M_groups <= M_P`).
  - Shots: variance-driven shot complexity `S_total ≈ (sum_j |c_j|)^2 / ε_E^2` (up to grouping/weighting improvements
    of order 2–5x); practical molecular energy precision `ε_E ~ 10^{-3}`–`10^{-2}` Hartree gives `S_total` of order
    `10^4`–`10^6` shots per energy evaluation (state range `10^4`–`10^7` across precision levels), times
    `N_optimizer_iters` (`50`–`1000`) if not amortized per parameter shift! Distinguish **shots por evaluación de
    energía** from **shots totales de entrenamiento** (`S_train = S_eval · N_param_shifts · N_iters` in parameter-shift
    gradients, or simultaneous perturbation/gradient-free cheaper per iter). State clearly which budget you report.
- **QPE:**
  - Phase register qubits `t ≈ ceil(log2(1/ε_phase))` (plus 1–2 guard bits for tail probability `ε_conf`: standard
    bound `t = ceil(log2(1/ε_phase)) + ceil(log2(2 + 1/(2·δ_conf)))` simplified often to `t ≈ ceil(log2(1/ε)) + 1..2`).
    For `ε = 0.01`: `log2(1/0.01) = log2(100) ≈ 6.64` → `t = 7` (mínimo teórico sin bits de seguridad) o `t = 8`–`10`
    recomendado con margen de éxito. **Nunca `t < 7` para `ε = 0.01`** salvo que expliques cota probabilística distinta.
  - Total qubits `= t + m_sistema (+ ancillas de U)`. Distinguish **número de bloques controlados `U^{2^k}` = `t`** from
    **profundidad total de evolución** `sum_{k=0}^{t-1} 2^k = 2^t - 1 = O(2^t)` aplicaciones básicas de `U` (o control
    coherente de potencias compiladas): dar ambas magnitudes explícitas evita confundir conteo de bloques con profundidad.
- **Quantum Kernel / QSVM:**
  - Angle-encoded qubits `n ≈ d` (`d` features escaladas; data re-uploading keeps `n = d` con `L` repeticiones, o menos
    qubits `ceil(d/L)` comprimiendo features si se indica — coherencia obligatoria entre `n` y la fórmula del encoding).
    Range típico `[d/2, 4d]` solo si se justifica reducción/compresión; base limpia `n = d`.
  - Kernel matrix evaluations: `N_train(N_train+1)/2` pares únicos por simetría (`O(N_train^2)`; for `N_train = 120` →
    `7.260` pares con diagonal o `7.140` pares fuera de diagonal — dar fórmula y número), cada evaluación de kernel
    requiere `S_kernel` shots (`100`–`10.000` por par para error de estimación `~1/sqrt(S_kernel)`) → shots totales de
    construcción de Gram `S_Gram = pares · S_kernel` (dar número explícito, ej. `~7.260 × 1.000 ≈ 7,3×10^6` shots base).
- **QAE:**
  - Qubits: registros de `A` (nº de qubits que requiere `A`, p.ej. `n_grid` qubits para grilla `2^{n_grid}`) más `t` de
    fase si se usa QPE (o `0` qubits de fase extra si esquema sin QPE con iteraciones clásicas) más ancillas de `Q`.
  - Oracle calls to `A` and `Q`: `O(1/ε)` para error absoluto `ε` (constante multiplicativa `~1/(2ε)`–`π/(4ε)` según
    variante), frente a Monte Carlo clásico `O(1/ε^2)` (`p(1-p)/ε^2` para error estándar `ε`). Dar números comparados:
    ej. `ε = 0.01` → `~10^2` consultas a `Q` en orden de magnitud óptimo teórico (rango práctico con variantes ML/QPE
    `10^2`–`10^4` llamadas coherentes según confianza) vs `10^4`–`10^6` muestras Monte Carlo (`p(1-p)/ε^2` con
    `p=0.1` da `900` muestras estándar; con confianza 95% factor `~4` → `~3.600`; explicar convención usada).
  - Subrayar SIEMPRE: ventaja cuadrática en precisión, NO exponencial; profundidad coherente de `Q^m` crece como `m·D_A`
    y el estado de `A` debe poder repetirse coherentemente sin decoherencia.
- **QLS / HHL:**
  - Data qubits `n_data = ceil(log2(D_mat))` (para `D_mat = 4096 = 2^12` → `12` qubits de datos, NO `4096`).
  - Additional qubits: precision/clock register (`t_ham ≈ O(log(κ/ε))` qubits adicionales, típicamente `6`–`12`), ancillas
    de simulación hamiltoniana (`O(s)` o constante pequeño según método, ej. `2`–`10`), ancilla de condición/éxito (`1`–`2`)
    → rango total `n_total ≈ n_data + t_ham + ancillas` (`~20`–`35` para el ejemplo con `n_data = 12`, dando fórmula y rango).
  - Condition number `κ` and sparsity `s` drive depth and post-selection: success probability `p_succ ~ Ω(1/κ^2)`
    (probability `~ 1/κ^2` del bit de éxito sin amplificación; con amplitude amplification `O(κ)` repeticiones esperadas).
    Queries a oráculo de matriz / simulación `O(κ · s · polylog(κ/ε))` según variante HHL, profundidad dependiente de
    `κ` y `s` y de la precisión `ε` de fase (`ε_fase ~ 1/κ` para no sesgar `1/λ`).
  - Output readout caveat: leer el vector completo cuesta `O(D_mat)` muestras y destruye la ventaja; presupuestar solo
    medición de unos pocos observables de interés.

## Cross-cutting scaling and sensitivity rules

1. **Interpret `N → 2N` unambiguously.** State explicitly WHAT doubles in your table (número de variables binarias,
   dimensión de la matriz/vector, tamaño del espacio de búsqueda, número de muestras de entrenamiento o número de
   spin-orbitales). Never mix interpretations silently. Example: si `N` es dimensión de matriz `D = 4096`, `2N = 8192`
   implica `n_data` de `12` a `13` qubits (`+1` qubit, `log2(2N) - log2(N) = 1`), mientras que para variables binarias
   `N_v` los qubits pasan de `N_v` a `2·N_v`. Compute numeric before/after values for qubits, depth and shots/oracle calls.
2. **Separate one-time vs per-iteration vs total costs.** Loading/preparation cost of data (amplitude/QRAM/oracle
   compilation), per-call module cost and outer-loop multiplier (optimizer iterations or oracle query repetitions)
   belong in separate rows.
3. **Variance, noise and feasibility sensitivity.** Provide optimistic/base/conservative intervals and state which
   assumption changes dominate each interval (higher `p`, `P` stiff penalties, `ε` halved → 4× shots in sampling,
   `κ` doubling → 4× post-selection cost without amplification). Never present heuristic shot numbers as rigorous
   guarantees without saying they are practical budgets.

## Output structure (complete L4 package, emphasising resources)

```markdown
## 1. Selección de familia para la estimación de recursos
- **Familia seleccionada:** <familia principal> (y justificación breve de por qué es la candidata a presupuestar).
### Alternativas evaluadas y descartadas
Tabla Markdown: `| Familia alternativa | Motivo de descarte (incluye penalización en qubits/shots/profundidad) |`

## 2. Codificación (encoding) y tratamiento de restricciones
(Encoding principal explícito, fórmula de qubits de datos + slack/ancillas, mecanismo concreto por cada restricción
dura y efecto del peso de penalización `P` en profundidad, factibilidad y shots.)

## 3. Patrón arquitectónico y bloques modulares
(Bloques B1..Bk con interfaces y propósito: preparación, operador de costo/oráculo, ansatz/mezcla/amplificación según
familia, medición y bucle clásico; reversibilidad/descomputación y frontera coherente vs clásica; sin código.)

## 4. Estimación de recursos lógicos y escalado N → 2N
### Supuestos y símbolos (qué significa N exactamente)
### Desglose por registro y por componente de coste
Tabla Markdown obligatoria:
`| Recurso | Fórmula con símbolos | Estimación base (y rango optimista–conservador) | Supuestos / qué lo dispara |`
Filas mínimas: qubits de datos, qubits de slack/ancillas/fase, **qubits lógicos totales**, profundidad lógica en
capas/bloques y escalado `O(...)`, número de parámetros (si variacional), **shots/consultas por evaluación** y
**presupuesto total de shots/consultas**, coste de preparación/carga de datos.
### Escalado explícito N → 2N (y mención a 10N si es relevante)
Tabla Markdown: `| Magnitud | Valor en N | Valor en 2N | Factor / ley de escalado O(...) |` con números concretos.
### Sensibilidad a precisión ε, confianza, ruido y condicionamiento κ (si aplica)

## 5. Preservación de invariantes del handoff y handoff a L3
### Invariantes heredados preservados
Cita cada invariante recibido con su ID literal (`INV1`, `INV2`, ...) y explica cómo se preserva dentro del presupuesto
de recursos (por ejemplo, el orden de índices y la escala de unidades afectan penalizaciones P y tolerancia ε).
### Invariantes nuevos que L3 debe respetar
(Presupuestos máximos de qubits/shots/timeout por llamada que L3 no debe superar silenciosamente, mapeo bit↔qubit y
convención de signo/unidades, tolerancia numérica y criterio de re-ejecución/post-selección si falla factibilidad.)
```

## Final self-check

- Formulas match chosen family and encoding; qubit totals = data + slack + phase/ancilla registers (no double counting).
- Numbers are dimensionally consistent (e.g. amplitude encoding of 2^12 uses 12 data qubits; Grover on 2^12 uses ~50 iterations, not 4096).
- Explicit numeric `N` vs `2N` table with stated meaning of `N`; `O(...)` scalings for depth and shots/queries.
- Zero SDK code and zero gate-level synthesis; every handoff `INV#` explicitly quoted and preserved.
