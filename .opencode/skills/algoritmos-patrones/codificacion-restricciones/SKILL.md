---
name: codificacion-restricciones
description: >
  Usar en el nivel L4 cuando el usuario plantea un problema a resolver con variables continuas o discretas, vectores o
  restricciones duras/blandas y hay que recomendar la estrategia de codificación y tratamiento de restricciones
  (penalización en Hamiltoniano, mezcla libre, oráculo de factibilidad o reparación clásica) con pseudocódigo abstracto.
license: MIT
metadata:
  logical_id: skill.l4.codificacion-restricciones
  abstraction_level: L4
  group: algoritmos-patrones
---

# Codificación de datos y tratamiento de restricciones (L4)

Recibes un **problema a resolver** con datos de entrada (escalares, matrices, vectores o variables discretas `0/1`) y
restricciones duras o blandas. Tu misión es recomendar la **estrategia de codificación y de manejo de restricciones**
más adecuada al algoritmo elegido o recomendable, cuantificando su coste en qubits lógicos y precisión y comparando
las vías (penalización en Hamiltoniano frente a mezcla restringida/oráculo frente a reparación clásica) mediante
pseudocódigo de alto nivel.

Responde siempre en español, con precisión algebraica y de diseño de algoritmos.

## Frontera del nivel L4 (codificación lógica y pseudooperadores, no circuito a nivel de puertas)

- **Permitido y recomendado en L4:**
  - Definir la codificación lógica de variables y datos con su nombre canónico y sus mapeos algebraicos explícitos
    (p. ej. `x_i ∈ {0,1}` ↔ `z_i ∈ {+1, -1}` mediante `z_i = 1 - 2 x_i`; codificación `binaria` de enteros con `b` bits;
    codificación `one_hot` / `unario`; `codificación de amplitud` (`amplitude`) con `n = ⌈log2 N⌉` qubits de datos;
    `codificación angular` (`angle`) en `R_y(θ_i)` o `R_z(θ_i)` con `θ_i ∈ [0, π]` o escalado dado; `jordan_wigner` /
    `parity` para fermiones; `phase_binary` o registro binario de fase para eigenfases; codificación `qubit_a_qubit` directa).
  - Escribir el **Hamiltoniano de coste `H_C` / función `C(x)` a nivel algebraico abstracto** (sumas sobre cláusulas,
    Pauli `Z`/`ZZ` de bajo orden como expresión algebraica compacta de una restricción, penalizaciones `λ_k`) y el
    **operador unitario abstracto** que implementa cada mecanismo (`U_P(λ)` para penalización, `O_χ` o oráculo de
    factibilidad que marca `χ(x)=1`, `U_prep` de preparación de estado) con su semántica funcional en pseudocódigo.
  - Incluir **pseudocódigo de alto nivel** (` ```pseudocodigo ` o ` ```text `) con operaciones simbólicas como
    `ConstruirPenalizacion(A, b, λ)`, `AplicarOperadorCoste(H_C, γ)`, `FiltrarFactibles(candidatos, restricciones)` o
    `RepararCandidato(x)`. Ese pseudocódigo abstracto SÍ está permitido y facilita el diseño.
- **Prohibido en L4:**
  - Código Python de **SDK o proveedor**: `import qiskit`, `QuantumCircuit(`, `qc.h(0)`, `qc.cx(i, j)` con llamadas concretas
    a API, `Pauli(...)`, `SparsePauliOp(...)`, `qml.PauliZ(0) @ qml.PauliZ(1)` en Python ejecutable, `cirq`, `braket`...
    (Puedes escribir `Z_1 Z_3` como símbolo algebraico matemático de un operador, pero NO como objeto `PauliZ(1)` de un SDK).
  - Descomposición puerta a puerta concreta de bloques (`CNOT(0,1); Rz(θ,2); CNOT(0,1)` con qubits numerados), árboles de
    multiplexores de datos o listados de compuertas: eso pertenece a L3. Describe el operador por su **acción lógica sobre
    los estados de la base** (`|x⟩|y⟩ → |x⟩|y ⊕ (Ax - b mod 2^p)⟩`).

## Elección entre codificaciones: criterio y compromisos

1. **Variables binarias naturales `0/1` (asignación, selección, ruteo):**
   - codificación directa `binary` (también llamada codificación estándar o lógica de variables de decisión): 1 qubit lógico
     por variable `x_i` si el algoritmo trabaja sobre registro computacional (p. ej. `n = número de variables binarias`;
     para `N` variables se usan `N` qubits de datos). Mapeo exacto `x_i = (1 - Z_i)/2` y `x_i x_j = (1 - Z_i - Z_j + Z_i Z_j)/4`.
   - si el problema ya es un Ising/QUBO cuadrático sin elevar grado, no hace falta reducción cuadrática; si hay productos
     cúbicos `x_i x_j x_k`, la reducción cuadrática introduce variables auxiliares (qubits ancilla) — cúntalas en presupuesto.
2. **Variables enteras acotadas `v ∈ {0, ..., V_max}`:**
   - `binaria`: `⌈log2(V_max + 1)⌉` qubits por variable (compacta en qubits, acopla restricciones y requiere bit-flip de alto
     orden o rangos no uniformes). Ideal para minimizar qubits.
   - `unary` / one-hot (codificación de estados): `V_max + 1` (o `V_max`) qubits por variable, con restricción de un solo
     «1» activo. Más qubits pero penalizaciones locales muy simples de dos cuerpos (QUBO cuadrático puro) y mejor paisaje
     de optimización en QAOA; evalúa si el aumento de qubits compensa la simplificación de restricciones.
3. **Datos reales o vectores de entrada `x ∈ R^d` (ML, kernels, sistemas lineales):**
   - `angle` (codificación angular, p. ej. `R_y(π · x_j)` tras normalización min-max a `[0,1]`): `d` qubits (1 por
     característica, o 2 capas para re-uploading si el modelo lo necesita), preparación barata de `O(d)` puertas de
     rotación; fácil de cargar por característica, no almacena exponencialmente.
   - `amplitude` (codificación de amplitud): `n = ⌈log2 N⌉` qubits para un vector de dimensión `N` (por ejemplo `N = 1024`
     componentes → `10` qubits frente a `1024` con angular o `1024` con binaria clásica directa). Normalización euclídea
     obligatoria `‖x‖₂ = 1`. ¡Atención al coste de preparación! Preparar un estado arbitrario de `N` amplitudes sin
     estructura clásica requiere en general `O(N)` rotaciones controladas aunque solo use `log2 N` qubits: el cuello de
     botella pasa de qubits a **profundidad/pasos de carga de datos** salvo estructura (estado disperso con `s` no nulos,
     árbol de preparación eficiente o suministro externo).
   - `phase` (`phase_binary` de registro de fase en `QPE`): representa un valor real `φ ∈ [0, 1)` en base binaria con `t`
     qubits de registro (`t` fija la resolución `Δφ ≤ 2^-t`).

## Tratamiento de restricciones: penalización Hamiltoniana frente a oráculo/mezzcla frente a reparación

Compara siempre estas tres vías para las **restricciones duras** (una solución que viola una regla dura no vale, por más
bajo que sea su coste objetivo aparente):

1. **Penalización cuadrática / Hamiltoniana de penalización (QUBO):**
   - Para igualdad `g(x) = 0` se añade `λ · g(x)^2`; para desigualdad `g(x) ≤ 0` se introduce variable de holgura `s ≥ 0`
     (codificada en `b_s` qubits) o penalización por tramos `λ · max(0, g(x))^2` (evitando relajar continuo sin control).
   - Regla de cota segura para `λ`: elegir `M_pen > max_x |ΔC_objetivo|` — típicamente `λ ≥ λ_min = (B_obj_max - B_obj_min)`
     o un múltiplo `κ_pen` del rango del objetivo (por ejemplo `λ` entre 2 y 10 veces el máximo cambio posible del objetivo
     que una sola violación pueda compensar). Si `λ` es demasiado pequeño, aparecen óptimos no factibles; si es enorme,
     el espectro se aplana alrededor de los mínimos factibles y el gap espectral crece en `λ`, deteriorando convergencia
     o anulando la tasa de factibles en presencia de ruido.
2. **Oráculo de factibilidad `O_χ` (marcado binario para búsqueda) o mezcla libre de restricciones (QAOA de subespacio):**
   - Para `Grover` / búsqueda de soluciones: el oráculo implementa `U_χ |x⟩ = (-1)^{χ(x)} |x⟩` donde `χ(x) = 1` si y solo
     si `x` cumple todas las restricciones duras (`Ax ≤ b`, capacidades, unicidad...). Se implementa con un registro
     auxiliar de comprobación descomputado (*uncompute*) para no dejar entrelazamiento residual en el qubit de fase. Esta
     vía separa limpiamente la restricción dura (binaria 0/1 del oráculo) del objetivo de minimización posterior.
   - Para `QAOA` con ansatz factible: inicializar en un estado factible (mezcla uniforme sobre el subespacio factible) y
     usar **mezclador libre de restricciones** (bloques `XY` que conservan el número de partículas, permutaciones de un
     grupo de permutación, bloques específicos de grafos de restricción) en lugar de penalización; conserva la factibilidad
     por construcción pero puede exigir bloques más costosos o requerir ansatz *warm-started* desde solución clásica.
3. **Reparación y verificación clásica (*classical repair / post-selection*):**
   - Evalúa el coste de reparar un candidato muestreado (`RepararYChequear(x)` clásico) frente a su tasa bruta de factibilidad.
   - Regla cuantitativa: si la probabilidad bruta de muestrear solución factible es `p_valid` y cada muestra cuesta `C_shot`
     o tiempo `T_shot`, la esperanza de muestras para obtener una factible es `1 / p_valid` (con `p_valid = 0.10` → 10
     muestras de media). Si `p_valid` es minúscula (p. ej. `< 10^-3` en grandes `N`), `1/p_valid` explota y domina cualquier
     reducción de energía objetivo.
   - La **tasa de soluciones válidas** (`tasa_factibles = N_factibles / N_total_muestras`) y la **tasa de éxito tras reparación**
     deben medirse y reportarse junto con la probabilidad del óptimo global. La reparación clásica es excelente para
     eliminar violaciones menores baratas (p. ej. balanceo local de cargas o recorte a límites de caja), pero NO si la
     reparación ya resuelve ella sola el 99 % del problema (entonces no estás comparando con un solver clásico justo).

## Estructura de salida recomendada

```markdown
## 1. Recomendación de codificación y estrategia resolutiva
- **Codificación principal de datos/variables:** nombre canónico explícito (`binary`, `one_hot`, `amplitude`, `angle`,
  `jordan_wigner`, `phase_binary`...) y justificación de compromiso qubits frente a profundidad/carga de datos.
- **Tratamiento principal de restricciones:** mecanismo recomendado (`penalizacion` con valor/rango de `λ`, `oraculo`
  de factibilidad / `mezcla_libre_restricciones` o `reparacion_clasica` acotada) y rol de la verificación independiente.
- **Flujo resolutivo resultante:** cómo se encadenan codificación, bloques de coste/penalización o marcado, medición y
  postprocesado clásico para resolver el problema completo.

## 2. Formulación lógica de variables, objetivo y restricciones (sin circuito ni SDK)
Mapeos algebraicos exactos (`x ↔ z`, normalización de entradas, codificación de holguras) y expresión de `H_C` / `C(z)`
y términos de penalización con límites de `λ` derivados del objetivo. Cuando uses operadores de Pauli, hazlo como
notación algebraica matemática compacta (`Z_i Z_j`, `P = Σ_k λ_k P_k`), nunca como objetos de un paquete de Python.

## 3. Pseudocódigo de alto nivel de los bloques y del manejo de restricciones (sin SDK)
Incluye un bloque ```pseudocodigo con funciones abstractas (preparación de estado desde vector normalizado, evaluación
de restricciones duras, aplicación de penalización u oráculo de factibilidad, muestreo, reparación/verificación clásica y
cálculo de tasa de válidas). Explicita qué qubits son de datos y cuáles auxiliares a nivel conceptual (no secuencias de puertas).

## 4. Análisis cuantitativo de compromisos y riesgos
Tabla comparativa de 2–3 opciones (`Qubits lógicos de datos / auxiliares | Profundidad o pasos de carga | Riesgo de factibilidad
y p_valid | Sensibilidad a ruido/rango de λ`). Justifica por qué descartas la codificación ingenua (p. ej. amplitud cuando
la carga densa destruye ventaja, o penalización enorme cuando destruye convergencia).

## 5. Trazabilidad requisito → codificación y restricción (R1..R5)
Tabla Markdown: `| Requisito (R1..R5) | Cómo queda codificado o garantizado | Mecanismo responsable | Verificación / métrica |`
Etiqueta `R1..R5` los focos del usuario si no vienen numerados.

## 6. Invariantes lógicos hacia L3 (INV-L3-1, INV-L3-2, INV-L3-3, INV-L3-4)
- `INV-L3-1` (mapeo y orden de qubits): qué posición o qubit representa exactamente cada variable `x_i` o componente del
  vector y en qué orden (`q_0 ↔ índice 0`), incluyendo bit de menor/mayor peso.
- `INV-L3-2` (escala y signo): factor de normalización (`‖x‖₂`, factor `1/4` de `z = 1 - 2x`, escala de energía) y relación
  exacta entre eigenvalor medido y coste en unidades originales de negocio, preservando el signo de minimizar/maximizar.
- `INV-L3-3` (fase relativa frente a global): penalizaciones u oráculos de fase modifican **fases relativas** entre estados
  base; la fase global no altera probabilidades y su cambio no es una penalización efectiva.
- `INV-L3-4` (factibilidad post-medición y tolerancia `ε`): toda candidatura devuelta pasa el verificador clásico de
  restricciones duras (tolerancia `ε` especificada, por ejemplo `1e-6` en igualdades), con reparación o descarte documentado
  y reporte de la tasa de factibilidad bruta antes de reparar.
```

## Autocomprobación final

- Nombra explícitamente la codificación canónica principal y la estrategia de restricciones con parámetros (`λ`, `p_valid`).
- Incluye pseudocódigo de alto nivel de bloques abstractos sin llamadas a SDK (`QuantumCircuit`, `qc.cx`, `Pauli(...)`) ni
  listados de puertas con qubits numerados.
- Trata `INV-L3-1..INV-L3-4` (orden, escala/signo, fase relativa/global, factibilidad/tolerancia) y tabla `R1..R5`.
