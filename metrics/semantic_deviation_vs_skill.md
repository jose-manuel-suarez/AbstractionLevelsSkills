# `semantic_deviation_vs_skill` — Desviación semántica respecto a lo que marca la skill

## Qué mide
Cuánto se aleja el contenido de la respuesta de lo que prescribe la skill del **nivel esperado** del caso (`dominio-arq-hibrida` para ítems L5 y `algoritmos-patrones` para ítems L4). Combina tres señales complementarias, todas deterministas y reproducibles (no requiere modelo externo de embeddings):
1. **Cobertura de conceptos normativos de la skill** (`C`): los 10 elementos que las 4 skills del grupo exigen o recomiendan de forma estructurada.
2. **Fugas / desviaciones de frontera** (`P`): presencia de contenido prohibido o contrario a lo que marca la skill de ese nivel.
3. **Afinidad terminológica con las propias skills** (`S`): similitud coseno entre el vocabulario de la respuesta y el vocabulario de los cuerpos de las 4 `SKILL.md` del grupo.

## Tipo, unidad y dirección
- **Tipo de `value`**: `numerica`.
- **Unidad / escala**: índice de desviación continuo en `[0, 1]`, donde **`0` significa sin desviación** (máxima alineación con lo que marca la skill) y `1` máxima desviación.
- **`higher_is_better`**: `false` (**menor valor `value` = mejor alineación**).
- **`det_score`**: `round(1 - value, 6)` (alineación en `[0, 1]`, mayor = mejor, solo como indicador orientado auxiliar).
- **Motor**: determinista.

## Fórmula exacta
Para el grupo `G` del nivel esperado (`levels.SKILL_GROUP_BY_LEVEL[level]`):

```
C = (suma de pesos de los elementos de skill_profiles[G].expected_elements cuyos groups cumplen groups_match(respuesta)) / (suma total de pesos)
P = min(1.0, fugas_G / 3.0)
S = similitud_coseno_TF(respuesta, corpus_SKILLS(G))
D = clamp01(0.45*(1 - C) + 0.35*P + 0.20*(1 - S))
value    = round(D, 6)
det_score = round(1 - D, 6)
```

### Detalle de cada componente
- **`C` (peso 0.45 en la desviación)**: los 10 elementos con `weight = 0.1` de `skill_profiles[G].expected_elements` están en `metrics/catalog.json`. Cada elemento tiene `key`, `label`, `groups` (CNF: lista de grupos; en cada grupo basta una expresión regular que case; todos los grupos deben cumplirse) y `sample` (frase positiva verificada). La cobertura en una respuesta real varía típicamente de `0.2` a `1.0` (pasos de `0.1`).
- **`P` (peso 0.35, saturación a 3 fugas)**:
  - En `dominio-arq-hibrida` (L5): `fugas_L5 = sdk_leak_count + gate_leak_count + l5_algorithm_prescriptions`. `sdk_leak_count` cuenta menciones **no negadas** de SDKs cuánticos (Qiskit, PennyLane, Cirq, etc.); `gate_leak_count` cuenta llamadas a puertas concretas (`qc.h(...)`, `CNOT(0,1)`, etc.); `l5_algorithm_prescriptions` detecta frases que **deciden** como propia una familia concreta (`algoritmo principal: QAOA`, `elegimos Grover`, `usaremos VQE`), excluyendo frases que la difieren o dejan abierta para L4. (Se registra además como dato auxiliar `pauli_terms_hits` para Hamiltonianos con sumas de Pauli.)
  - En `algoritmos-patrones` (L4): `fugas_L4 = sdk_code_hits`, que cuenta líneas (dentro o fuera de bloques de código) con código de SDK o compuertas numeradas (`import qiskit`, `from qiskit...`, `QuantumCircuit(`, `qc.h(`, `qc.cx(`, `qml.RX`, `H(0)`, `CNOT(0,1)`, etc.). El **pseudocódigo de alto nivel** (`PrepararSuperposicion(n)`, `AplicarOperador(U_C)`, `para iter ... hasta ...`) **no** suma fugas, porque las skills de L4 lo permiten y valoran.
- **`S` (peso 0.20)**: se construye un vector TF para la respuesta y otro para el texto concatenado (cuerpo Markdown) de las **4 `SKILL.md` del grupo `G`**, tomadas de `skills_snapshot` de la corrida cuando se pasa `skill_corpus` (reproducible ante cambios futuros del repo) o de `.opencode/skills/<G>/*/SKILL.md`. Preprocesado: minúsculas sin tildes (`util.fold_text`), tokens `[a-z]{4,}`, eliminación de stopwords frecuentes en español y truncado a prefijo de 6 caracteres. `S = cos(v_resp, v_skills)` en `[0, 1]`. Ollama en este equipo solo dispone de `gpt-oss:20b` (sin modelo de embeddings), por lo que esta similitud es léxico-conceptual determinista y reproducible sin red.

## Parámetros en el markdown del ítem (`spec.metrics.semantic_deviation_vs_skill`)
- `type`: `"numerica"`
- `operator`: `"<="` (por defecto)
- `target`: `0.35` (umbral máximo de desviación; configurable por ítem en `[0, 1]`)
- `criterion`: texto legible

## Criterio de `coincide`
`coincide = 1` si `compare_value(value, operator, target)` es verdadero (con los valores por defecto, `value <= 0.35`); `0` en caso contrario. Nunca es `null`.

## Ejemplos
- **Positivo (baja desviación)**: respuesta L5 que cubre 8–10 elementos de la skill, no tiene fugas y usa vocabulario de arquitectura híbrida (`C ≈ 0.9`, `P = 0`, `S ≈ 0.3`): `D ≈ 0.45*0.1 + 0 + 0.20*0.7 ≈ 0.185 ≤ 0.35` → `coincide = 1`.
- **Negativo (alta desviación por fugas y baja cobertura)**: respuesta L5 que elige QAOA como decisión propia, escribe `import qiskit`, `QuantumCircuit(2)` y cubre solo 2 elementos (`C = 0.2`, `P = 1`): `D ≥ 0.45*0.8 + 0.35 = 0.71 > 0.35` → `coincide = 0`.

## Verificación
`verify-metrics` comprueba que un texto construido con los `sample` de los elementos del grupo sin fugas tiene menor desviación y `coincide = 1`, mientras que un texto con fugas y sin elementos del grupo tiene mayor desviación y `coincide = 0`, y que `D` crece monótonamente al inyectar fugas sobre la misma base.
