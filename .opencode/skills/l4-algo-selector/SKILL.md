---
name: l4-algo-selector
description: >
  Use at abstraction level L4 (Algorithms) to select and justify a quantum algorithm family for a specified
  problem and L5 handoff, compare and discard alternatives with structural reasons, and specify conceptual
  blocks and logical resource estimates without SDK code or gate-by-gate schedules.
license: MIT
metadata:
  logical_id: skill.l4.algo-selector
  abstraction_level: L4
---

# Algorithm Family Selector (L4)

Selects the algorithm family at abstraction level L4 (Algorithms) from a problem specification and an L5
handoff packet. It chooses and justifies the family, encoding type and conceptual architecture, and estimates
logical resources, while keeping level L3 (SDK syntax) and L2 (gate-by-gate circuit schedules) out of scope.

Respond in the language of the user's prompt (Spanish by default). Keep output self-contained.

## Level boundary

- Allowed at L4: naming algorithm families (`QAOA`, `VQE`, `Grover` / amplitude amplification, `QPE`,
  `Quantum Kernel` / `QSVM`, variational classifiers, `QAE`, `HHL` / QLS), mathematical Hamiltonians/cost
  operators, encodings and constraint mechanisms, conceptual functional blocks and interfaces, qubit counts,
  parameter/layer counts (`p`, `t`), shot budgets and asymptotic scaling `O(...)`.
- Not allowed at L4: Python imports of quantum SDKs (`qiskit`, `pennylane`, `cirq`), SDK classes (`QuantumCircuit`),
  executable code cells, or listing circuits gate-by-gate (`H(0); CNOT(0,1); Rz(...)`). Describe blocks by their
  mathematical action and interface (for example "oráculo de fase de costo", "bloque de difusión").

## Family selection rules (fit and explicit discards)

1. **Match mathematical structure to family prerequisites.** Use a decision table comparing candidate families
   against the problem's mathematical signature:
   - `QAOA`: discrete/combinatorial optimization with polynomial or quadratic cost function (QUBO/Ising, Max-Cut,
     assignment, cardinality). Needs cost operator diagonal in computational basis and a mixing operator;
     suited to NISQ/heuristic regimes, approximate or sampling-based, no guaranteed optimal convergence.
   - `VQE`: ground-state eigenvalue of a Hamiltonian expressible as weighted Pauli sum (electronic structure,
     molecular energies). Needs ansatz with chemically/physically motivated structure and classical optimizer;
     suffers barren plateaus and shot-noise variance.
   - `Grover` / amplitude amplification: unstructured search over `N` candidates with `M` marked solutions where
     checking a candidate (oracle) is cheap and reversible, with no useful structure to exploit. Needs reversible
     oracle that marks target states by phase flip without measuring. Query complexity `O(sqrt(N/M))`, NOT
     exponential speedup. Does not apply when structured heuristics already prune the space efficiently.
   - `QPE` (quantum phase estimation): estimating eigenphase `phi` of unitary `U` given an input state with
     nonzero overlap with the target eigenstate and coherent controlled-`U^{2^k}` powers. Foundation for QAE and
     Hamiltonian simulation readout, NOT a general-purpose solver without oracle/unitary access.
   - `Quantum Kernel` / `QSVM`: classification/regression where geometry of similarity between feature vectors
     benefits from a quantum feature map (non-linear inner products in Hilbert space). Requires classical dataset
     manageable for kernel matrix construction `O(N_train^2)` or sampling; advantage is geometry-specific, not
     guaranteed for every tabular dataset.
   - `VQC` / variational quantum classifier: supervised learning with trainable parameterized circuit on encoded
     features; requires small datasets or structured features to avoid data-loading and optimization bottlenecks.
   - `QAE` (quantum amplitude estimation): estimating a bounded probability or expectation `a = <psi|Pi|psi>` of a
     state-preparation operator `A` and Grover-like operator `Q` that can be repeated coherently `O(1/epsilon)`
     times without intermediate collapse. Quadratic improvement in precision (`1/epsilon` vs Monte Carlo
     `1/epsilon^2`), never exponential; loading `A` classically can dominate cost.
   - `HHL` / QLS (quantum linear systems): solving sparse linear system `A x = b` with well-conditioned matrix
     (condition number `kappa` small/moderate) when only a compact quantum observable of `x` is needed, not all
     `N` entries. Data qubits scale as `log2(N)`; success probability and condition number dominate runtime.
2. **One clear primary choice.** State explicitly "Familia seleccionada: <Familia>" with its variant (for example
   `QAOA` con mezclador estándar y penalización cuadrática) in the first lines of section 1. Never leave the reader
   unsure which family is proposed.
3. **Justify on four axes:** structural fit, data-loading/I/O fit, resource feasibility at target scale, and
   alignment with the L5 success KPI and handoff constraints.
4. **Explicit discard table.** Compare at least 3 relevant alternative families with specific reasons for
   rejection tied to this problem (oracle unavailable, exponential amplitude preparation, dense Hamiltonian /
   `kappa` too large, unstructured search without oracle advantage, variance too high for latency budget, etc.).

## Output structure (complete L4 package, emphasising family fit)

Use clear Spanish headings and cover all five L4 dimensions plus handoff:

```markdown
## 1. Selección y justificación de la familia algorítmica
- **Familia seleccionada:** <nombre canónico>
- **Por qué encaja:** estructura matemática, prerrequisitos (oráculo, estado inicial, operador A/Q, conectividad), KPI.
### Alternativas evaluadas y descartadas
Tabla Markdown: `| Familia alternativa | Por qué se descarta en este caso (motivo estructural) |`

## 2. Codificación (encoding) y tratamiento de restricciones
(Espacio de variables → qubits: binario, one-hot, ángulo, amplitud, Jordan-Wigner según proceda; número de qubits
de datos y qubits adicionales de slack/ancillas; mecanismo concreto para CADA restricción dura del handoff:
penalización cuadrática con peso P justificado, mezclador en subespacio factible, post-selección o normalización;
rangos de parámetros y límites de validez.)

## 3. Patrón arquitectónico y bloques modulares
(Tabla de bloques conceptuales B1..Bk: `Bloque | Rol | Entrada lógica | Salida lógica | Pre/postcondición o invariante`;
flujo y acoplamiento con el bucle clásico; reversibilidad y descomputación de ancillas; sin código ni puertas una a una.)

## 4. Estimación de recursos lógicos y escalado N → 2N
(Tabla con qubits de datos, slack y ancillas, qubits totales, capas/profundidad en función de p, t o κ, complejidad
O(...), presupuesto de shots o consultas al oráculo con supuestos explícitos y sensibilidad a precisión ε/ruido.
Tabla explícita comparando N actual vs 2N indicando qué se duplica (tamaño de matriz, número de variables, etc.),
cuántos qubits se añaden y cómo escala el coste total. Aclara qué supuestos son conservadores u optimistas.)

## 5. Preservación de invariantes del handoff y handoff a L3
### Invariantes heredados preservados
Repite explícitamente CADA invariante recibido con su identificador literal (`INV1`, `INV2`, ...) y explica en una
línea cómo tu familia/encoding/diseño lo respeta sin contradecirlo. No omitas ninguno ni cambies su sentido.
### Invariantes nuevos que L3 debe respetar
(4 a 6 invariantes concretos del diseño L4 hacia implementación: orden bit↔qubit y endianness, convención de signo
del Hamiltoniano/costo y offset de energía, normalización en subespacio factible y post-selección, fase global vs
fase relativa, tolerancia ε y número de shots, mapeo de parámetros del ansatz a etiquetas documentadas.)
```

## Final self-check

- Primary family is stated unambiguously in section 1 and alternatives are explicitly discarded with reasons.
- Encoding, hard-constraint mechanisms and qubit counts are mutually consistent (no 4096 qubits for an amplitude-encoded 2^12 space).
- Blocks are described functionally, with zero SDK code and zero gate-by-gate listings.
- Resource table gives numeric values or explicit ranges plus `O(...)` scaling and an explicit `N` vs `2N` comparison.
- Every `INV#` identifier from the handoff is explicitly preserved and quoted.
