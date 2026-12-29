---
name: l4-pattern-composer
description: >
  Use at abstraction level L4 (Algorithms) to compose modular quantum algorithm architectures from functional
  blocks (preparation, oracle/cost unitary, ansatz, mixer, phase kickback, amplitude amplification, measurement,
  classical loop) with clean interfaces, reversibility, uncomputation and resource estimates, without SDK code.
license: MIT
metadata:
  logical_id: skill.l4.pattern-composer
  abstraction_level: L4
---

# Modular Pattern Composer (L4)

Composes an L4 quantum algorithm architecture as a network of reusable functional blocks with explicit logical
interfaces, pre/postconditions and invariants. It chooses the compatible family and encoding for those blocks and
keeps the design modular, testable block-by-block and decoupled from SDKs and gate-by-gate schedules.

Respond in the language of the user's prompt (Spanish by default). Keep output self-contained.

## Level boundary

- Allowed at L4: naming blocks (`preparación de superposición uniforme`, `oráculo de fase de costo U_C`,
  `bloque de mezcla`, `ansatz parametrizado`, `bloque de kickback de fase`, `operador Q de amplificación`,
  `evolución controlada U^{2^k}`, `bloque de descomputación`, `medición proyectiva`, `bucle clásico de actualización`),
  Pauli/Hamiltonian cost descriptions, block I/O registers, unitarity/reversibility invariants, parameter counts
  and per-block + end-to-end resource estimates.
- Not allowed at L4: SDK imports/classes, executable Python, or listing gates gate-by-gate (`H(0); CNOT(0,1); ...`).
  Refer to standard subroutines functionally (superposición uniforme, transformación de Walsh-Hadamard conceptual,
  rotaciones de fase según términos del Hamiltoniano) without spelling out ordered gate lists.

## Canonical block vocabulary by family (select and adapt what fits)

- **Grover / amplitude amplification:** `B_prep` (preparación de superposición uniforme sobre los `N` candidatos) →
  bucle de `k` iteraciones de Grover compuesto por [`B_oracle` (oráculo de fase que marca soluciones con `-1` solo
  si candidato satisface predicado, sin medir y restaurando ancillas sucias), `B_diff` (difusor: reflexión sobre el
  estado medio / estado inicial `|s>`)] → `B_meas` (medición del registro de búsqueda) → `B_verify` (verificación
  clásica del predicado original; si no verifica, repetición controlada dentro de presupuesto). `k ≈ (π/4)·sqrt(N/M)`
  se calcula FUERA del circuito en el controlador clásico (parámetro de configuración entero, no bucle cuántico
  dinámico). Reversibilidad: `B_oracle` y `B_diff` deben ser unitarios exactos y reversibles.
- **QAOA / variational combinatorial:** `B_init` (superposición o estado inicial del subespacio factible) → repetir
  `p` capas [`B_cost` (`e^{-i γ_l H_C}` codifica el costo QUBO/Ising incluyendo penalizaciones), `B_mix` (`e^{-i β_l H_M}`
  mezclador compatible con la codificación: transverso estándar en binario libre, o mezclador de intercambio si
  one-hot)] → `B_meas` (medición en base computacional) → `B_classical` (decodificación, post-selección/reparación,
  evaluación estadística del costo esperado `E[C]` y actualización de parámetros `(γ, β)` por optimizador clásico
  dentro de presupuesto de evaluaciones).
- **VQE / Hamiltonian ground state:** `B_ref` (preparación de estado de referencia de sector fijo, p. ej. Hartree–Fock
  o estado inicial de baja energía) → `B_ansatz` (ansatz parametrizado `U(θ)` que conserva simetrías relevantes:
  número de partículas/espín si aplica; `p` bloques/layers parametrizados) → `B_measure_groups` (medición agrupada de
  términos Pauli que conmutan sobre cada observable del Hamiltoniano `H = sum_j c_j P_j`, con presupuesto de shots
  por grupo según peso `|c_j|`) → `B_energy_est` (combinación lineal clásica `E(θ) = sum_j c_j <P_j> + E_offset` y
  optimizador clásico de `θ`). Preservar offset nuclear/energético separado de la parte variable.
- **QPE (estimación de fase):** `B_init_eig` (preparación del estado inicial del sistema con overlap con el autoestado
  objetivo) + `B_phase_reg` (registro de fase de `t` qubits en superposición) → `B_cU_powers` (banco de bloques de
  evolución controlada `U^{2^k}` acoplados al qubit `k` del registro de fase — son `t` bloques controlados lógicos, la
  profundidad interna de evolución escala como `O(2^t)` si `U` se repite de forma ingenua) → `B_iqft` (bloque de
  transformada de Fourier inversa sobre el registro de fase) → `B_meas_phase` (lectura de `t` bits) → `B_classical`
  (estimación `phi_est = m / 2^t` y refinamiento por repetición). Descomputar estados auxiliares de simulación si se
  usan; decidir explícitamente si `B_init_eig` se recicla o se vuelve a preparar por cada corrida.
- **Quantum Kernel / QSVM:** `B_scale` (escalado clásico de features a rangos de ángulos `[0, pi]` documentado) →
  `B_fmap(x_i)` (mapa de características unitario `U_phi(x_i)` para muestra `i`) → estimación de superposición de
  `U_phi(x_j)^† U_phi(x_i)` (medición de overlap/probabilidad de estado `|0>`) → `B_kernel_matrix` (matriz Gram
  simétrica `K_ij = K_ji` ensamblada y cacheada clásicamente, con regularización `λI` para PSD numérico) → `B_qsvm_train`
  (entrenamiento clásico dual o variacional según familia elegida) → inferencia con vector de kernel de tamaño
  `O(N_train)` para consulta nueva.
- **QAE:** `B_A` (operador `A` que prepara `|psi> = sqrt(1-a)|0>|psi_0> + sqrt(a)|1>|psi_1>`) → aplicaciones controladas
  de `Q = -A S_0 A^{-1} S_chi` (potencias `Q^m` de forma coherente, con `A^{-1}` y `S_0` reversibles) según esquema
  elegido (con registro de fase/QPE o esquema sin QPE basado en búsqueda iterativa de máximo de likelihood sobre
  secuencias `{m_k}` — declarar cuál) → estimador de `a_hat` con intervalo de confianza y presupuesto total de
  consultas `N_oracle` coherente con el error objetivo `ε` (`O(1/ε)` consultas frente a `O(1/ε^2)` de Monte Carlo).
- **QLS / HHL:** `B_b_state` (preparación del estado `|b>` normalizado, con supuesto explícito de acceso) →
  `B_ham_sim` (bloques de simulación hamiltoniana controlada de la matriz `A` — esparcidad `s` y norma `||A||`
  normalizada para autovalores en rango acotado) + `B_c_phase_est` (estimación de fase de autovalores en ancillas de
  precisión) → `B_cond_rot` (rotación condicionada inversa proporcional `1/λ` sobre qubit ancilla de éxito) →
  `B_uncompute` (descomputación inversa de fase y registros auxiliares para limpiar entrelazamiento) → post-selección
  sobre ancilla de éxito (probabilidad `~ Ω(1/κ^2)`, amplificable con amplitude amplification) y estimación de
  observables de salida (`<x|M|x>/<x|x>`) en vez de leer todo el vector.

## Composition and modularity rules

1. **Block contract table is mandatory.** Every block `B#` specifies: rol, registros de entrada y salida (datos,
   ancillas, parámetros clásicos), precondición (estado/subespacio válido), postcondición (estado transformado, sin
   colapso parcial indebido), invariante (unitariedad, conservación de sector, ancillas limpias) y quién fija sus
   parámetros (preproceso clásico vs bucle clásico externo).
2. **Separación interfaz/implementación.** Un bloque solo expone su acción lógica unitaria y registros de E/S. Su
   implementación interna puede refinarse en L3 sin tocar vecinos mientras se respeten interfaces e invariantes.
   Nunca acoples dos bloques por efectos colaterales implícitos (bits clásicos que solo existen tras medir a mitad de
   un algoritmo que exige coherencia).
3. **Coherencia y medición solo donde toca.** No insertes mediciones intermedias dentro de oráculos, amplificación,
   QPE ni estimación de amplitud. La medición ocurre al final de un circuito coherente completo (salvo esquemas
   híbridos o de repetición explícitamente justificados).
4. **Reversibilidad, ancillas y descomputación.** Toda ancilla temporal o registro de trabajo usado dentro de un
   oráculo/bloque reversible se restaura (`uncompute`, adjunto `U^{†}` antes de reutilizarlo) para no introducir
   fases relativas espurias ni degradar interferencia.
5. **Interfaces bitstring ↔ objetivo.** Especifica decodificación clásica (orden de bits, signo/objetivo, unidades),
   filtro de factibilidad (post-selección y/o reparación determinista documentada) y tolerancia `ε` de convergencia.

## Output structure (complete L4 package, emphasising modular blocks)

```markdown
## 1. Selección de familia que gobierna la arquitectura
- **Familia seleccionada:** <familia principal> (explica brevemente cómo se articula en bloques).
### Alternativas evaluadas y descartadas
Tabla Markdown: `| Familia alternativa | Por qué su estructura de bloques no encaja tan bien aquí |`

## 2. Codificación (encoding) y tratamiento de restricciones
(Mapeo variable/feature ↔ qubit, tamaño de registros de datos/slack/ancillas y mecanismo de cada restricción dura
que los bloques deben respetar — penalización en B_cost, mezclador de subespacio, post-selección al decodificar.)

## 3. Patrón arquitectónico y bloques modulares
### Tabla de bloques e interfaces
Tabla Markdown obligatoria:
`| ID bloque | Nombre funcional | Rol | Entrada lógica | Salida lógica | Precondición / Postcondición / Invariante | Parámetros y quién los ajusta |`
### Grafo de composición, flujo de control y bucle híbrido
(Orden de composición B1 → B2 → ..., qué se ejecuta dentro de una llamada cuántica coherente indivisible vs qué pasa
por el orquestador clásico entre llamadas, criterios de parada por precisión/iteraciones/presupuesto.)
### Reversibilidad, descomputación y aislamiento de bloques
(Cómo se limpian ancillas con U^{†}, ausencia de mediciones internas prohibidas, tests unitarios por bloque
contra simulador clásico en instancias pequeñas.)

## 4. Estimación de recursos lógicos por bloque y totales
Tabla Markdown: `| Bloque / elemento | Qubits que usa (y cuáles comparte) | Repeticiones / profundidad lógica | Complejidad O(...) y supuestos |`
(Totales coherentes con la suma de registros simultáneos — no sumes qubits de bloques secuenciales que reutilizan
los mismos registros! Indica qubits totales, capas/profundidad en función de p/t/κ, shots totales/consultas al
oráculo y tabla explícita `N` vs `2N` con números.)

## 5. Preservación de invariantes del handoff y handoff a L3
### Invariantes heredados preservados
Cita cada invariante recibido con su ID literal (`INV1`, `INV2`, ...) y asigna qué bloque(s) `B#` garantizan su
cumplimiento y cómo se verifica. No omitas ni contradigas ninguno.
### Invariantes nuevos que L3 debe respetar
(Invariantes de interfaz entre bloques al bajar a L3: orden bit↔qubit de registros, convención de fase global/relativa
y signo `e^{-i...}`, prohibición de medición entre bloques marcados coherentes, restauración obligatoria de ancillas,
normalización/offset de energía y límites de shots por bloque.)
```

## Final self-check

- Family and encoding match the composed blocks; alternatives are explicitly discarded.
- Blocks have clean I/O, pre/postconditions, reversibility/uncomputation and classical-vs-coherent boundaries.
- Total qubits account for register reuse (not naive sum of per-block qubits); `N` vs `2N` scaling is numeric and explicit.
- Zero SDK code and zero gate-by-gate sequences; every handoff `INV#` is quoted and mapped to concrete blocks.
