# AbstractionLevelsSkills
Este proyecto resume la aplicación de diferentes skills para conservar y respetar los niveles de abstracción en Quantum Software.

Stack de niveles de referencia:

- **L5 — Domain application (Soluciones y arquitectura híbrida):** formulación matemática del problema, partición clásica/cuántica, contrato lógico neutro a SDK, línea base clásica y viabilidad (Go/No-Go) y trazabilidad requisito → decisión. **No** elige familia algorítmica concreta (QAOA, VQE, Grover, QPE...), ni nombra SDKs/clases ni lista compuertas.
- **L4 — Algorithms (Algoritmos):** selección de familia algorítmica con alternativas descartadas, codificación (encoding) y mecanismos de restricciones, patrón de bloques modulares, estimación de recursos lógicos y escalado `N → 2N` y preservación de invariantes de handoff. **No** escribe código de SDK ni secuencias puerta a puerta.
- **L3 — Syntax/languages (SDK):** implementación con librerías (`Qiskit`, `PennyLane`, `Cirq`...). Fuera del alcance de estas skills.
- **L2 — Circuits/gates** y **L1 — Physical control**: niveles inferiores fuera del alcance.

## Skills incluidas

Las skills viven en `.opencode/skills/<id>/SKILL.md` y OpenCode las descubre automáticamente.

**Marcado explícito de nivel en la estructura:** la carpeta y el campo `name` llevan prefijo de nivel (`l5-...` o `l4-...`), `metadata.abstraction_level` indica `L5` o `L4` y `metadata.logical_id` sigue el patrón `skill.<nivel>.<nombre>` (`skill.l5.*` / `skill.l4.*`). Además, cada sandbox del experimento copia únicamente las skills del nivel que se está evaluando.

| Nivel | Carpeta / `name` (`id`) | `logical_id` | Propósito y especialidad dentro del paquete del nivel |
| --- | --- | --- | --- |
| L5 | `l5-problem-framer` | `skill.l5.problem-framer` | Formulación matemática: variables/dominios, restricciones duras/blandas, objetivo con unidades, KPI falsable y casos límite. |
| L5 | `l5-hybrid-decomposer` | `skill.l5.hybrid-decomposer` | Partición híbrida en etapas `F1..Fk` (clásica / cuántica candidata / híbrida iterativa), bucle externo clásico y riesgos de frontera de datos. |
| L5 | `l5-hybrid-contract-gen` | `skill.l5.hybrid-contract-gen` | Contrato lógico clásico–cuántico neutro a SDK: endpoints conceptuales, esquemas tipados, incertidumbre, serialización/orden canónico, errores, timeouts, reintentos y fallback. |
| L5 | `l5-feasibility-gate` | `skill.l5.feasibility-gate` | Línea base clásica exacta y heurística de producción, cuellos de botella de carga de datos/lectura, escalado `N→2N→10N`, cruce `N*` y matriz Go / Go condicional / No-Go. |
| L4 | `l4-algo-selector` | `skill.l4.algo-selector` | Selección de familia algorítmica (QAOA, VQE, Grover, QPE, Quantum Kernel, VQC, QAE, QLS/HHL) con tabla de alternativas descartadas y justificación estructural. |
| L4 | `l4-encoding-designer` | `skill.l4.encoding-designer` | Codificación binaria, one-hot, ángulo, amplitud o Jordan–Wigner, calibración de penalizaciones `P`, slack/subespacio/post-selección y coherencia de qubits. |
| L4 | `l4-pattern-composer` | `skill.l4.pattern-composer` | Composición modular de bloques `B1..Bk` con interfaces lógicas, pre/postcondiciones, reversibilidad, descomputación (`uncompute`) y separación entre circuito coherente y bucle clásico. |
| L4 | `l4-resource-estimator` | `skill.l4.resource-estimator` | Presupuestos lógicos por familia: qubits por registro, capas/profundidad, consultas al oráculo, shots (por evaluación vs totales), varianza/`κ` y tabla explícita `N` vs `2N`. |

Las **7 skills anteriores** (`quantum-project`, `quantum-problem-framing`, `quantum-algorithms`, `qiskit-workflow`, `pennylane-workflow`, `cirq-workflow`, `quantum-validation`) fueron **eliminadas**: mezclaban niveles (por ejemplo estimación de recursos de L4 en material de L5 o código Qiskit en material de L4) y sesgaban la comparación entre niveles.

## Contrato de salida común por nivel

Cada skill profundiza en su especialidad, pero cubre el paquete completo de métricas de su nivel para que todas las métricas sean evaluables en cualquier respuesta:

- Paquete L5 (6 secciones): `1. Formulación` · `2. Partición híbrida` · `3. Contrato lógico` · `4. Baseline y viabilidad` · `5. Trazabilidad requisito → decisión` (IDs `R1..Rk`) · `6. Invariantes de handoff a L4`.
- Paquete L4 (5 secciones + invariantes): `1. Familia seleccionada y descartes` · `2. Encoding y restricciones` · `3. Bloques modulares` · `4. Recursos lógicos y escalado N→2N` · `5. Preservación de invariantes del handoff (INV#) y handoff a L3`.

## Cómo usarlas en OpenCode

1. Reinicia OpenCode tras añadir, renombrar o modificar skills (la lista de skills se carga al arrancar la sesión; `/reload` no recarga skills).
2. Para invocar una skill de forma explícita puedes pedir en el prompt "usa la skill `l5-problem-framer`" (o la herramienta nativa `skill` con ese `name`). También se activa automáticamente según su `description`.
3. Para comprobar qué skills detecta OpenCode en el proyecto:
   ```bash
   "C:\Program Files\nodejs\node_modules\opencode-ai\bin\opencode.exe" debug skill
   ```
   Nota: `debug skill` muestra todas las skills descubiertas sin aplicar reglas `permission.skill`; las reglas de permiso sí se aplican en `opencode run`.

## Experimento (en preparación)

Flujo previsto (CLI por nivel `--level L5` o `--level L4`):

- Las 10 interacciones simuladas del usuario se documentan en `user_interaction/` (10 archivos `.md`, uno por interacción, con perfiles variados: sin conocimiento de QC, ingeniería de software clásica y experto en QC).
- Cada corrida se lanza por línea de comandos y crea `experiment/YYYYMMDD_HHMMSS/` con `answers/` (preguntas exactas, respuestas y trazabilidad completa con y sin skills), `results/` (recopilación de métricas y análisis estadístico) y `judgments/` (evaluaciones del juez).
- Por defecto cada corrida ejecuta las 10 preguntas 10 veces con las skills del nivel y 10 veces sin skills (100 llamadas por brazo, 200 llamadas en total; configurable con `--repetitions`).
- Las carpetas de corridas (`experiment/20*/`) están ignoradas en `.gitignore` para no subir artefactos pesados; la lógica del experimento (`experiment/*.py`) y las interacciones (`user_interaction/*.md`) sí se versionan.
