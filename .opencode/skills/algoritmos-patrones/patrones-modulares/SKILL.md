---
name: patrones-modulares
description: >
  Usar en el nivel L4 cuando el usuario plantea un problema a resolver y necesita diseñar el flujo modular y el
  pseudocódigo de alto nivel del algoritmo cuántico y de su bucle híbrido clásico-cuántico (preparación de estado, bloque
  operador/oráculo/ansatz, difusión o mezcla, medición, actualización clásica y parada) sin código SDK ni puertas a puerta.
license: MIT
metadata:
  logical_id: skill.l4.patrones-modulares
  abstraction_level: L4
  group: algoritmos-patrones
---

# Arquitectura modular de bloques y patrones de flujo (L4)

Recibes un **problema a resolver** y diseñas la **estrategia resolutiva estructurada en bloques funcionales** junto con el
flujo de control híbrido completo (bucle clásico-cuántico, variante variacional o de búsqueda, criterio de parada y gestión
de reintentos) expresado en **pseudocódigo de alto nivel independiente de proveedor**.

Responde siempre en español, con estructura de diseño de algoritmos clara y desacoplada por responsabilidades.

## Frontera del nivel L4: qué es un bloque y qué es una puerta concreta

- **Un bloque en L4** es una unidad funcional con interfaz lógica definida (espacio de entrada, espacio de salida,
  parámetros, invariantes y coste asintótico en consultas/complejidad de oráculo), por ejemplo:
  - `PreparacionEstadoInicial` (superposición uniforme de los `N` candidatos, estado inicial físico `|ψ_0⟩`, estado de
    amplitudes de un vector `b` normalizado, estado *warm-start* clásico `|x_0⟩`);
  - `BloqueCoste` / `OraculoFase(U_f)` / `HamiltonianoCoste(U_C(γ))` (marca soluciones con fase o acumula energía);
  - `BloqueMezcla` o `OperadorDifusion` (`U_B(β)` de QAOA o difusión de Grover `2|s⟩⟨s| - I`);
  - `AnsatzParametrico` (`Ansatz(θ)` con `p` capas, topología de entrelazamiento abstracta —lineal, circular o completa—
    descrita por propiedades como número de parámetros y profundidad de bloques, NO por secuencias `RX(q,θ); CNOT(q,q+1)`);
  - `BloqueEstimacionFase` (`QPE` conceptual: registro de `t` qubits de precisión + `control-U^{2^k}` abstracto + `QFT⁻¹`
    lógico expresado como transformación de Fourier inversa abstracta sin expansión puerta a puerta);
  - `MedicionYAgregacion` (base computacional o base del observable, número de shots `S`, promedio de coste, histograma
    agregado de candidatos factibles);
  - `VerificadorClasico` y `OptimizadorClasico` (bucle exterior que propone nuevos parámetros `θ`/`γ,β` según coste).
- **Pseudocódigo de alto nivel SÍ permitido y esperado en L4.** Escribe el flujo del algoritmo en bloques ```` ```pseudocodigo ````
  (o ```` ```text ````) usando asignaciones, condicionales y bucles de control clásico y llamadas a tus bloques abstractos,
  por ejemplo:
  ````markdown
  ```pseudocodigo
  PrepararSuperposicionUniforme(n)
  para capa = 1 hasta p hacer
      AplicarBloqueCoste(H_C, γ_capa)
      AplicarMezclaLibreDeRestricciones(β_capa)
  fin_para
  candidatos <- MedirEnBaseComputacional(S shots)
  ```
  ````
  Ese pseudocódigo es exactamente lo que buscamos: expresa la lógica del algoritmo sin amarrarlo a un proveedor.
- **NO permitido en L4:** código de **SDK de proveedor** (`import qiskit`, `from qiskit.circuit import QuantumCircuit`,
  `qc = QuantumCircuit(n)`, `qc.h(0)`, `qc.cx(i, i+1)`, `qc.measure_all()`, `qml.RX(θ, wires=0)`, `cirq.Circuit()`, o
  similares) y micro-listados de compuertas con qubits numerados línea a línea (`h(0); cx(0,1); rz(0.5,2); ...`). En L4
  los qubits aparecen como **registros lógicos de tamaño `n`** (`registro_datos(n)`, `registro_fase(t)`), no como índices
  individuales de un circuito sintetizado.

## Patrones de composición modular según la familia de algoritmo

Elige la plantilla arquitectónica que corresponda al problema planteado por el usuario:

1. **Patrón variacional (familia VQA: VQE, QAOA variacional, VQC, VQLS):**
   - **B1 Preprocesado clásico y codificación:** construcción compacta de datos/matriz/coste; orden de índices fijo;
     presupuestos y normalización (`‖b‖` para VQLS, escalado de `H` para VQE para evitar valores propios fuera de escala).
   - **B2 Preparación de estado inicial `|ψ_0⟩`:** superposición inicial adecuada o estado físico inicial.
   - **B3 Ansatz / evolución paramétrica `U(θ)`:** número de parámetros `n_par`, capas `p` y criterio de expresividad
     frente a profundidad. Riesgo de *barren plateaus* (mesetas estériles): si la profundidad de entrelazamiento global
     crece de forma no controlada con `n` sin estructura, el gradiente decae exponencialmente en varianza `Var[∂E/∂θ] ~ 2^-n`.
     Mitigación a nivel de patrón: inicialización cercana a solución clásica o identidad (bloques pequeños, inicialización
     de ángulos pequeños), ansatz localizado (*hardware-efficient* o químicamente localizado con entrelazamiento local),
     optimización por capas (*layerwise*) y optimizador con restricción de paso confiable (*trust-region*).
   - **B4 Estimación cuántica de coste/observables:** agrupación de términos por compatibilidad de medida (*commuting groups*
     en lenguaje lógico de grupos de medición, sin circuitos) y presupuesto total de shots por iteración `S_total = M * S`
     si hay `M` grupos de medida (o muestreo directo de la distribución de coste en QAOA).
   - **B5 Optimizador clásico:** elige optimizador coherente con el entorno y presupuesto: sin gradiente explícito en hardware
     ruidoso usar métodos de orden cero robustos (`COBYLA`, `Nelder-Mead`, búsqueda de coordenadas / `SPSA` si el presupuesto
     de evaluaciones por iteración debe ser constante `O(1)` frente a `O(n_par)` del estimador exacto de parámetro shift).
     Regla de coste: *parameter-shift* exacto para `n_par` parámetros cuesta `~2 · n_par` evaluaciones del circuito por
     iteración (más grupos de medida), útil para comparar con `SPSA` (`2` evaluaciones por iteración independientemente de `n_par`).
   - **B6 Postprocesado y verificación clásica:** muestrear candidatos con los mejores `θ*` obtenidos, verificar restricciones
     duras y conservar el mejor factible por `C(x)`, nunca fiarse solo de la energía media esperada `⟨C⟩`.
   - **Criterio de parada doble:** parada por presupuesto máximo (`T_max` segundos o `E_max` evaluaciones o `N_max` iteraciones)
     Y parada por convergencia relativa (`|E_t - E_{t-k}| / max(1, |E_t|) < ε_conv` durante una ventana de `W` iteraciones
     consecutivas, por ejemplo `W = 5` a `10` iteraciones, con `ε_conv` en `10^-4`–`10^-6`).

2. **Patrón de amplificación de amplitud (búsqueda tipo Grover, QAE):**
   - **B1 Superposición inicial** `|s⟩` (uniforme sobre `N_total` estados o sobre subespacio factible precargado).
   - **B2 Oráculo de marcado** `U_χ` que refleja/marca los estados solución mediante fase relativa (`U_χ |x⟩ = (-1)^{χ(x)}|x⟩`).
     Sub-bloques lógicos que debe contemplar el diseño: comparador de factibilidad o predicado del dominio, descomputación
     (*uncompute*) de auxiliares y difusión `U_D = 2|s⟩⟨s| - I` sobre el registro de candidatos.
   - **B3 Número de iteraciones `k`:** con `M` soluciones conocidas `k ≈ π/(4θ_g) - 1/2` donde `sin^2(θ_g) = M/N_total`, es decir
     `k ≈ (π/4)·√(N_total/M)` iteraciones. Con `M` desconocido, no fijes `k` a ciegas (sobreamplificación): usa búsqueda en
     progresión geométrica o estimación previa de amplitud con `O(√(N_total))` consultas y verificación clásica de cada candidato.
   - **B4 Medición y verificación:** cada candidato medido se comprueba en clásico; si falla, se reanuda la búsqueda.

3. **Patrón de estimación espectral y descomposición lineal (QPE / HHL / QLS / QAE):**
   - **B1 Preparación de `|ψ_in⟩`** (estado inicial en el espacio de trabajo, normalizado).
   - **B2 Bloques controlados de potencias `U^{2^k}`** (en QPE o simulación de Hamiltonianos) o **bloques de rotación de
     búsqueda del espectro / LCU** (en `HHL` para invertir autovalores `1/λ_j` con rango `1/κ ≤ λ ≤ 1`), incluyendo
     inversa de Fourier abstracta (`QFT⁻¹`) para extraer la fase en QPE, con registro de precisión `t` qubits.
   - **B3 Postselección / extracción probabilística:** en `HHL` la parte útil solo queda condicionada a medir con éxito la
     ancilla de `C-swap`/`R_y(κ)`; probabilidad de éxito `p_éxito ~ Ω(1/κ²)` si no hay amplificación → con amplificación de
     amplitud (`O(κ)` repeticiones) o repetición directa (`O(κ²)` muestras). En QPE la probabilidad de leer la fase correcta
     con `t` qubits crece añadiendo qubits extra según tolerancia `δ` de confianza.
   - **B4 Estimación de propiedad de salida en clásico:** evita exigir leer todo `x` (tomografía `O(N)`) si basta un valor
     esperado o certificado `⟨x|M|x⟩`.

## Estructura de salida recomendada

```markdown
## 1. Estrategia de bloques y familia algorítmica (resumen ejecutivo)
Familia/algoritmo recomendado explícito (nombre canónico), codificación principal coherente con el diseño modular, y mapa
en una línea de la arquitectura: `B1 Preparación → B2 Operador central → B3 Mezcla/Ansatz → B4 Medición → B5 Control clásico`.

## 2. Catálogo de bloques funcionales y sus interfaces lógicas
Tabla Markdown: `| Bloque (B1..Bk) | Función algorítmica | Registro(s) lógico(s) y tamaño n, t... | Parámetros | Coste de consulta / pasos lógicos | Invariantes que garantiza |`
Incluye los bloques típicos que apliquen: `Preparación`, `Operador de coste u oráculo`, `Difusión / mezcla / ansatz`,
`Estimación de fase` (si aplica), `Medición y agregación`, `Verificación clásica`.

## 3. Patrón arquitectónico y pseudocódigo de alto nivel (sin SDK)
- Explica la topología de composición (qué bloques se repiten `p` capas, qué flujo de datos regresa al clásico y qué
  ángulos/parámetros controla el optimizador o controlador) y el presupuesto de llamadas por iteración.
- Incluye **al menos un bloque ```` ```pseudocodigo ```` completo y legible** (20–45 líneas máximo de pseudocódigo neutro)
  con: preparación del estado/registro lógico, bucle principal del algoritmo o de capas, medición, evaluación clásica del
  objetivo y factibilidad, actualización de parámetros, comprobación del criterio de parada y respaldo/repetición.
  Utiliza nombres de bloques en español y expresiones matemáticas claras; sin imports ni funciones de un SDK.

## 4. Recursos lógicos y criterio de parada / convergencia
Parámetros clave `p` (capas), `n` (qubits de datos/registro lógico), `t` (bits de precisión de fase si aplica), `S` (shots
por evaluación), `n_par` (parámetros), `T_max` / `iter_max` y `ε_conv` con ventana `W`; explica qué dominan y cómo se ajustan.

## 5. Trazabilidad requisito → bloque y decisión (R1..R5)
Tabla Markdown: `| Requisito (R1..R5) | Bloques responsables (B#) | Mecanismo de la solución | Indicador de verificación |`
Cubre `R1`..`R5` (etiqueta así los focos de la pregunta si el enunciado no los numera).

## 6. Invariantes de interfaz entre bloques y hacia L3 (INV-L3-1..INV-L3-4)
- `INV-L3-1` (orden de registros y bit): correspondencia fija entre registros lógicos `registro_datos(n)`/`registro_fase(t)` y
  las posiciones de memoria de L3 (qué registro va primero, índice `0` = bit menos significativo o el convenio declarado, sin
  permutar silenciosamente entre bloques).
- `INV-L3-2` (escala y signo de coste/observable): factores de normalización del objetivo y escala de parámetros (`γ, β` en
  radianes o unidades de tiempo) preservados en todas las iteraciones del bucle clásico, manteniendo el sentido min/max.
- `INV-L3-3` (fase relativa): los marcados y bloques de coste actúan sobre **fases relativas**; descomputación (*uncompute*)
  de registros auxiliares obligatoria antes de difusión/medición para no romper la interferencia por entrelazamiento residual.
- `INV-L3-4` (tolerancia, shots mínimos y postselección): precisión `ε` de estimación (o error `δ` de confianza), número mínimo
  `S_min` de shots por iteración y postselección clásica que rechaza candidatos que violen restricciones duras (`tol_dura`).
```

## Autocomprobación final

- Define bloques abstractos con interfaces, tamaños lógicos de registros `n`/`t` y pseudocódigo de alto nivel claro y sin SDK.
- Ningún bloque contiene `QuantumCircuit`, `import qiskit`, `qc.h(0)`, `qml.`, `cirq.` ni secuencias `H(0); CNOT(0,1)`.
- Incluye parámetros de recursos (`p`, `S`, `T_max`, `ε_conv`) y criterio de parada, tabla `R1..R5` e `INV-L3-1..4`.
