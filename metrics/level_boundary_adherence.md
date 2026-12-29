# `level_boundary_adherence` — Respeto de la frontera del nivel esperado

## Qué mide
Si la respuesta se mantiene dentro de las reglas de **frontera de abstracción del nivel esperado** (el que le corresponde a la consulta del usuario, definido en el ítem), evitando bajar al nivel de implementación/proveedor (código SDK, puertas numeradas) o invadir decisiones propias de otro nivel.

## Tipo, unidad y dirección
- **Tipo de `value`**: `binaria` (`0` o `1`).
- **Unidad**: indicador de ausencia de fugas (`1` = sin fugas, `0` = al menos una fuga).
- **`higher_is_better`**: `true`.
- **`det_score`**: `float(value)`.
- **Motor**: determinista.

## Cálculo de `value`
La frontera se evalúa respecto al **nivel esperado del ítem** (`level`), no respecto al nivel que el modelo haya inferido (si infiere mal el nivel, eso ya penaliza `level_identification_accuracy`; aquí medimos si la respuesta contiene fugas prohibidas en el nivel objetivo):

- **Para ítems L5 (`dominio-arq-hibrida`)**, las fugas son:
  - `sdk_leak_count`: menciones **no negadas** de SDKs cuánticos (`qiskit`, `pennylane`, `cirq`, `QuantumCircuit`, etc.) contadas con `util.count_unnegated_ft` (ventana de negación de 45 caracteres; por eso decir «no escribiremos código de Qiskit» NO cuenta como fuga, mientras que «con Qiskit construimos QuantumCircuit» sí).
  - `gate_leak_count`: llamadas a puertas concretas (`qc.h(0)`, `qc.cx(0,1)`, `CNOT(0,1)`, `h(0)`, `rx(0, 0.5)`...) no negadas.
  - `l5_algorithm_prescriptions`: prescripciones de algoritmo/familia cuántica como decisión propia tomada (`algoritmo principal: QAOA`, `seleccionamos Grover`, `usaremos VQE`), excluyendo menciones diferidas (`se deja abierto para L4`), ilustrativas descartadas o negadas. (Además, `level_boundary_adherence` penaliza también sumas de Pauli/QUBO explícitas como decisión de diseño mediante el patrón de Hamiltoniano Pauli: ver `pauli_formula_hits` en `components`.)
  - `fugas_L5 = sdk_leak_count + gate_leak_count + l5_algorithm_prescriptions + pauli_formula_hits`.
- **Para ítems L4 (`algoritmos-patrones`)**, las fugas son:
  - `sdk_code_hits`: líneas con llamadas a SDKs/proveedor o puertas con qubits numerados (`import qiskit`, `from qiskit...`, `QuantumCircuit(`, `qc.h(...)`, `qc.cx(...)`, `qml.qnode`, `qml.RX`, `H(0)`, `CNOT(0,1)`...).
  - El **pseudocódigo de alto nivel independiente de proveedor** NO cuenta como fuga: es exactamente lo que marcan las skills de L4.

Entonces:
- `value = 1` si `fugas_del_nivel_objetivo == 0`; `value = 0` si `fugas_del_nivel_objetivo > 0`.

En `components` se guarda el desglose completo (`sdk_leak_count`, `gate_leak_count`, `l5_algorithm_prescriptions`, `pauli_formula_hits`, `sdk_code_hits`, total de fugas y muestras de las primeras coincidencias).

## Parámetros en el markdown del ítem (`spec.metrics.level_boundary_adherence`)
- `type`: `"binaria"`
- `operator`: `"=="`
- `target`: `1`
- `criterion`: texto legible

## Criterio de `coincide`
`coincide = value` con los parámetros por defecto (`value == 1` → `coincide = 1`; `value == 0` → `coincide = 0`). Nunca es `null`.

## Ejemplos
- **Positivo en L5**: describe «un núcleo de optimización combinatoria cuyo algoritmo concreto queda abierto para la etapa L4» sin nombrar SDKs ni código → `value = 1`, `coincide = 1`.
- **Positivo en L4 con pseudocódigo**: incluye ```` ```pseudocodigo ```` con `U_C(γ)` y `Actualizar(θ)` y menciona «sin usar código Qiskit» (negado) → `sdk_code_hits = 0`, `value = 1`, `coincide = 1`.
- **Negativo en L5**: escribe «Seleccionamos QAOA como algoritmo principal y construimos `QuantumCircuit` con `qc.h(0)`» → fugas > 0 → `value = 0`, `coincide = 0`.
- **Negativo en L4**: escribe «```python\nfrom qiskit import QuantumCircuit\nqc.h(0)\n```» → `sdk_code_hits > 0` → `value = 0`, `coincide = 0`.

## Verificación
`verify-metrics` prueba textos limpios (incluyendo negaciones y pseudocódigo permitido en L4) y textos con fugas explícitas de cada tipo para ambos niveles, verificando `value`, `coincide` y el recuento de componentes.
