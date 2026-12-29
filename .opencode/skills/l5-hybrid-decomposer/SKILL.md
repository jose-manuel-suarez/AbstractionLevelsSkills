---
name: l5-hybrid-decomposer
description: >
  Use when decomposing an L5 workflow into classical, quantum-candidate and hybrid stages at abstraction
  level L5: functional stages F1..Fk, classical vs quantum boundary, hybrid loop, data-transfer risks and baseline fallback.
license: MIT
metadata:
  logical_id: skill.l5.hybrid-decomposer
  abstraction_level: L5
---

# Hybrid Decomposer (L5)

Decides which subproblems belong to classical computing (preprocessing, heuristics, postprocessing,
validation, orchestration) and which functional subproblems are candidates for a quantum module at
abstraction level L5. It assigns functional roles and interfaces, not concrete quantum algorithms or gates.

Respond in the language of the user's prompt (Spanish by default). Keep output self-contained.

## Level boundary

- Speak in terms of computational task structure (combinatorial optimization over structured constraints,
  unstructured search with witness verification, spectral/phase estimation, high-dimensional similarity
  geometry, expectation estimation of bounded quantities) and data-flow shape.
- Do NOT choose the concrete L4 algorithm (QAOA, VQE, Grover, QPE, HHL, etc.), do NOT write SDK calls, and
  do NOT list quantum gates. Name the selected module logically (for example `M_Q: modulo_candidato_optimizacion`)
  and leave family selection open for L4.

## Structural assignment rules

1. **Classical by default when** there is branching-heavy irregular control flow, data ingestion/cleaning,
   matrix sparsification/pruning by classical rules, feature scaling/normalization, business-rule filtering,
   constraint validation and feasibility repair, solution formatting to ERP/MES, monitoring or classical fallback.
2. **Quantum-candidate only when** all three hold:
   - the core stage is a genuine bottleneck or high-value kernel with mathematical structure compatible with a
     quantum primitive (combinatorial landscape, oracle-queryable search space, Hamiltonian spectral structure,
     feature map geometry or bounded probability amplitude);
   - inputs to that core can be passed compactly and coherently with the required precision (avoid sending huge
     dense classical matrices back and forth per iteration);
   - outputs needed downstream are compact (an objective value, a candidate bitstring/sample, an expectation or
     estimated parameter) rather than requiring full quantum-state tomography of exponentially many amplitudes.
3. **Amdahl / interface sanity check.** Never claim end-to-end speedup from core acceleration alone. Account
   explicitly for the non-accelerated fraction `f_clasica`, data loading/transfer overhead and classical outer
   loop iterations: conceptual balance `Costo_total = T_clasico_pre_post + N_iter * (T_IO + T_modulo + T_validacion)`.
   State conditions under which classical-only execution wins.
4. **Decomposition coverage.** Number stages `F1..Fk` (typically 6–10 stages covering intake, preprocessing,
   core candidate task, outer-loop parameter/threshold control, verification, fallback and reporting). Every
   stage has an explicit owner (`Clásica`, `Cuántica candidata` or `Híbrida iterativa`), input → output and boundary.
5. **Outer loop ownership.** The classical orchestrator always owns stopping criteria, feasibility acceptance,
   budget enforcement and fallback triggering; the quantum candidate module is stateless between logical calls
   or exposes explicit state reset.

## Output structure (complete L5 package, emphasising decomposition)

Use clear Spanish headings and cover all items below (deep detail in section 2, concise and concrete in the
other L5 elements so all five L5 dimensions are addressed):

```markdown
## 1. Formulación resumida del problema (L5)
(Variables y dominios, restricciones duras/blandas, objetivo con dirección, KPI de éxito medible y escala N.)

## 2. Partición híbrida y flujo de etapas
Tabla Markdown obligatoria:
`| Etapa | Función concreta | Asignación (Clásica / Cuántica candidata / Híbrida iterativa) | Justificación estructural | Entrada → Salida |`
### Bucle híbrido, convergencia y criterios de parada
(Orden de etapas F1..Fk, quién actualiza parámetros umbrales/pesos, criterio de parada por calidad y presupuesto.)
### Riesgos de frontera (carga de datos, ancho de banda, normalización)
(Volumen y forma de datos cruzando la frontera en cada llamada; por qué no se cruza información redundante.)

## 3. Contrato lógico entre orquestador y módulo candidato
(Operación lógica, entradas tipadas lógicamente, salidas con incertidumbre, serialización/orden de índices,
errores, timeouts/reintentos y fallback clásico, neutro a SDK.)

## 4. Baseline clásico y viabilidad
(Baseline concreto con complejidad, supuestos de escalado de la partición propuesta, Go/No-Go y veredicto explícito.)

## 5. Trazabilidad requisito → etapa y decisión
Tabla Markdown: `ID requisito | Requisito | Etapa(s) F# responsable(s) | Asignación clásica/cuántica | Criterio de verificación`
Todos los IDs de requisito del prompt (R1..Rk) deben aparecer y mapear a etapas de la tabla de la sección 2.

## 6. Invariantes de handoff a L4
(4–6 invariantes del reparto: qué queda fijo en clásico, formato y orden de variables esperado, definición del
objetivo/costo que el módulo debe respetar, criterio de factibilidad aceptado por el verificador clásico.)
```

## Final self-check

- Pre/postprocessing, validation, orchestration and fallback are classical and explicitly named.
- Every quantum-candidate stage has both a structural justification and a compact I/O justification.
- All requirement IDs map to specific stage IDs (`F#`) that exist in the partition table.
- Zero named L4 algorithm families, SDK APIs or gates.
