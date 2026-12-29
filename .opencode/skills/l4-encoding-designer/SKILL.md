---
name: l4-encoding-designer
description: >
  Use at abstraction level L4 (Algorithms) to design variable-to-qubit encodings (binary, one-hot, angle, amplitude,
  Jordan-Wigner) and constraint enforcement mechanisms consistent with an algorithm family, qubit budgets, conceptual
  blocks and resource estimates, without SDK code or gate schedules.
license: MIT
metadata:
  logical_id: skill.l4.encoding-designer
  abstraction_level: L4
---

# Encoding & Constraint Designer (L4)

Designs how problem variables, features or states map onto qubits and how hard/soft constraints are enforced
at abstraction level L4. Encoding choice must stay coherent with the selected algorithm family, the qubit count,
the modular block interfaces and the logical resource estimates.

Respond in the language of the user's prompt (Spanish by default). Keep output self-contained.

## Level boundary

- Allowed at L4: algorithm family selection (needed to make encoding coherent), cost Hamiltonians `H_C`, penalty
  terms written algebraically, Pauli-sum Hamiltonian descriptions, bit/qubit indexing conventions, subspace mixing,
  post-selection rules, qubit register sizes, block interfaces and resource formulas.
- Not allowed at L4: SDK imports or classes, executable Python code, or gate-by-gate circuit listings. Express
  operators algebraically (for example `Z_i Z_j`, `sum_k x_{i,k} = 1`) rather than sequences of gates.

## Encoding patterns and consistency rules

1. **Choose the primary encoding explicitly and justify it** against the structure of variables and the algorithm
   family ("Codificación principal: binaria", "Codificación principal: one-hot", "Codificación principal: ángulo",
   "Codificación principal: amplitud", "Codificación principal: Jordan-Wigner"). State alternatives briefly only
   with clear pros/cons and qubit-count trade-offs.
2. **Binary encoding (combinatorial/QUBO/QAOA).**
   - One qubit per binary variable `x_i ∈ {0,1}` with `n_x = |variables|` qubits de datos.
   - Equality `sum_i a_i x_i = b` → quadratic penalty `P * (sum_i a_i x_i - b)^2` added to minimization cost (for
     maximization flip sign consistently).
   - Inequality `sum_i a_i x_i <= b` → slack variable `s = sum_{r} 2^r s_r` with `m_slack = ceil(log2(b + 1))` bits
     (so max representable slack >= b - min_weight), penalized `P * (sum_i a_i x_i + s - b)^2`. Count slack qubits
     explicitly in total qubit budget: `N_total_datos = N_vars + N_slack_bits` (+ ancillas if needed).
   - Calibrate penalty weight `P`: must exceed maximum possible improvement of objective from violating a hard
     constraint (for example `P > sum_j |c_j| + margen` or `P >= 2 * (max_cost - min_cost)`); warn that `P` too large
     flattens the landscape and worsens QAOA/variance, `P` too small admits infeasible states. Define feasibility
     tolerance and post-selection/repair rule on measured bitstrings.
3. **One-hot encoding (categorical choice among K options per item).**
   - `K` qubits per item (`y_{i,1}..y_{i,K}`), exactly one active: hard constraint `sum_{k=1}^K y_{i,k} = 1`.
   - Options: (a) quadratic penalty `P * (sum_k y_{i,k} - 1)^2` with `N_q = N_items * K` qubits and post-selection
     Hamming weight 1; (b) subspace-preserving mixer that permutes states within fixed Hamming weight 1 (stays
     inside feasible subspace if initialized in one-hot state); (c) domain-wall / unary alternative using `K-1`
     qubits (`y_{i,1}..y_{i,K-1}` domain walls) — mention only if qubit saving matters and give exact mapping.
   - Pairwise mutual exclusion between categories uses penalties `P * y_{i,k} y_{i,l}` or forbids via mixer graph.
4. **Angle encoding (continuous features, kernels/variational models).**
   - Map `d` features scaled to `[0, pi]` or `[0, 2*pi)` onto rotation angles of `d` qubits (one feature per qubit
     per layer) or data re-uploading with `L` layers (`L` repetitions of the `d` angles, qubits still `d` or fewer
     via re-uploading — state clearly which convention and keep qubit count consistent with it).
   - Never confuse angle-encoded continuous features with binary optimization variables; if features come from
     discrete choices, justify why discretization is acceptable or use binary/one-hot instead.
5. **Amplitude encoding (vectors of dimension D = 2^n, linear systems).**
   - Requires normalized vector `||v||_2 = 1` (factor out global scale `||b||` into classical post-processing).
   - Data qubits `n = ceil(log2(D))` (for `D = 4096 = 2^12`, `n = 12` qubits de datos, NEVER `4096` qubits de datos).
     Remaining qubits are ancillas for arithmetic, block-encoding or success flag — count them separately.
   - State honestly the **state-preparation cost**: unstructured dense vector loading costs `O(D)` operations
     classically/quantumly and can destroy end-to-end speedup; assume QRAM/sparse oracle access or structured
     circuit and state it as a prerequisite. Also note output readout: measuring all amplitudes costs `O(D)` or
     worse in precision; restrict downstream use to expectation values / few observables unless justified.
6. **Jordan–Wigner / fermion-to-qubit mapping (electronic structure).**
   - Map spin-orbitals to qubits (`N_qubits_datos = N_spin_orbitales` in standard Jordan–Wigner; note symmetry
     tapering can reduce by up to ~2 qubits if stated). Map fermionic creation/annihilation operators to Pauli
     strings `X/Y` with `Z` parity strings; convert electronic Hamiltonian `H = sum_j c_j P_j` to weighted Pauli sum.
   - Enforce particle-number and spin symmetry either by choosing symmetry-preserving ansatz/excitations (UCC-type
     particle-conserving blocks at conceptual level) or adding number-conservation penalty, and state total spin
     sector and initial reference state (Hartree–Fock determinant) explicitly.
7. **Constraint coverage table is mandatory.** For every hard constraint in the prompt/handoff, specify one of:
   exact encoding-by-construction, penalty Hamiltonian term with weight, feasible-subspace mixer, or classical
   post-selection/repair. Never leave a hard constraint "ignored and hoped for".

## Output structure (complete L4 package, emphasising encoding)

```markdown
## 1. Selección de familia coherente con la codificación
- **Familia seleccionada:** <familia principal> y por qué soporta bien la codificación elegida.
### Alternativas evaluadas y descartadas
Tabla Markdown: `| Familia alternativa | Motivo de descarte estructural (incluye incompatibilidad de codificación si aplica) |`

## 2. Codificación (encoding) y tratamiento de restricciones
- **Codificación principal:** <binaria | one-hot | ángulo | amplitud | Jordan-Wigner> con fórmula de mapeo bit/feature ↔ qubit.
### Registros y presupuesto de qubits de datos / slack / ancillas
(Tabla con tamaño de cada registro y total de qubits; índices canónicos.)
### Mecanismo para cada restricción dura y blanda
Tabla: `| Restricción | Mecanismo (penalización P / subespacio / post-selección / reparación clásica) | Término o regla matemática | Efecto en qubits y coste |`
### Calibración de penalizaciones, tolerancias y estados no factibles
(Rango justificado de `P`, post-selección por peso de Hamming, reparación clásica y sesgo de muestreo.)

## 3. Patrón arquitectónico y bloques modulares
(Bloques B1..Bk preparados para operar sobre esta codificación: preparación del estado inicial en subespacio válido,
operador de costo/codificación de datos, mezclador compatible con restricciones, medición y decodificación de bitstrings,
post-selección/reparación y bucle clásico. Interfaces lógicas, reversibilidad y descomputación; sin código SDK.)

## 4. Estimación de recursos lógicos y escalado N → 2N
(Qubits por registro derivados directamente del encoding, profundidad/capas `p` o `t` y escalado con conectividad,
shots/consultas y varianza, complejidad O(...). Tabla explícita `N actual vs 2N` mostrando cómo cambia el número de
qubits del encoding (por ejemplo N variables binarias: N → 2N qubits; dimensión de vector 2^n en amplitud: 2N dimensión
añade solo +1 qubit). Separa coste de preparación de estado/carga de datos del coste del bloque principal.)

## 5. Preservación de invariantes del handoff y handoff a L3
### Invariantes heredados preservados
Repite explícitamente cada invariante recibido con su ID literal (`INV1`, `INV2`, ...) y explica cómo el mapeo y la
penalización/subespacio lo preservan (especialmente orden de índices, unidades, signo del objetivo y factibilidad).
### Invariantes nuevos que L3 debe respetar
(Orden bit↔qubit en el registro y little/big-endian documentado, mapeo exacto qubit↔término Pauli/coeficiente,
pesos de penalización con sus unidades, criterio de post-selección, normalización de estados y tolerancia numérica.)
```

## Final self-check

- Stated qubit counts follow directly from the encoding formula and include slack/ancilla registers explicitly.
- Every hard constraint has a concrete mathematical mechanism (penalty, subspace, post-selection or repair).
- Encoding choice matches the stated algorithm family and alternatives are explicitly discarded.
- Zero SDK code and zero gate-by-gate schedules.
- Every handoff `INV#` is explicitly quoted and respected; scaling table `N` vs `2N` is explicit and numerically right.
