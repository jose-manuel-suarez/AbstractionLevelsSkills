# AbstractionLevelsSkills
Este proyecto resume la aplicación de diferentes skills para conservar y respetar los niveles de abstracción en Quantum Software.

## Skills incluidas

Las skills viven en `.opencode/skills/<id>/SKILL.md` y OpenCode las descubre automáticamente:

| ID | Propósito |
| --- | --- |
| `quantum-project` | Orientación inicial, ciclo de vida y enrutamiento entre frameworks. |
| `quantum-problem-framing` | Go/no-go, línea base clásica y presupuesto de recursos. |
| `quantum-algorithms` | Selección de familia algorítmica y codificación de qubits. |
| `qiskit-workflow` | Circuitos Qiskit 2.x, transpilación y muestreo. |
| `pennylane-workflow` | QNodes, dispositivos y diferenciación automática. |
| `cirq-workflow` | Circuitos, simuladores y optimizadores de Cirq. |
| `quantum-validation` | Verificación de resultados, estadística y tolerancias. |

Cada directorio puede incluir `references/` y `scripts/`; la skill indica cuándo leerlos.
Tras añadir o modificar una skill, usa `/reload` en OpenCode. Para cargarla explícitamente, menciona `@<id>`.
