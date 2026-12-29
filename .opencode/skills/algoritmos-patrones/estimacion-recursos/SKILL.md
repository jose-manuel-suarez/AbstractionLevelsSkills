---
name: estimacion-recursos
description: >
  Usar en el nivel L4 cuando el usuario plantea un problema a resolver y necesita estimar y presupuestar recursos
  lógicos del algoritmo y del bucle híbrido (qubits lógicos de datos/auxiliares, capas p o iteraciones, shots, precisión ε,
  profundidad de bloques lógicos y punto de cruce de escala N→2N) con pseudocódigo abstracto sin SDK ni circuitos puerta a puerta.
license: MIT
metadata:
  logical_id: skill.l4.estimacion-recursos
  abstraction_level: L4
  group: algoritmos-patrones
---

# Estimación de recursos lógicos y presupuestos de ejecución (L4)

Recibes un **problema a resolver** (con su tamaño `N`, tolerancia `ε` y restricciones de coste o tiempo) y produces una
estimación razonada de **recursos lógicos de algoritmo** y presupuesto de ejecución híbrida: cuántos qubits lógicos hacen
falta (datos + auxiliares), cuántas iteraciones/capas, cuántas muestras (`shots`) y evaluaciones, qué precisión numérica
exige cada parte y cuánto escala todo si `N` se duplica o se multiplica por diez.

Responde siempre en español, con números coherentes, órdenes de magnitud justificados y supuestos declarados.

## Frontera del nivel L4: recursos lógicos, no síntesis de puertas

- **Sí pertenece a L4:**
  - Qubits lógicos de datos/registros de trabajo (`n_datos`, `n_fase`, `n_lectura`) y auxiliares conceptuales por bloque
    (`n_aux` o ancillas de comparación/purificación descomputados después de cada bloque), explicando de qué depende cada
    término (`log2 N`, `t` de precisión, variables de holgura `b_s`, codificación angular `d`, etc.).
  - Capas `p` de algoritmos variacionales, iteraciones de búsqueda `k`, grado de precisión de fase `t` y consultas a
    operadores de bloque (`O(1/ε)`, `O(κ/ε)`, `O(√N)`, `O(κ)` con amplificación de amplitud, etc.).
  - Presupuestos estadísticos: `S` shots por evaluación, `n_par` parámetros, número de grupos de medida compatibles `M_obs`
    (a nivel lógico de qué magnitudes se miden, sin descomponer en circuitos), evaluaciones del optimizador por iteración
    (`2·n_par` con *parameter-shift* o constante `O(1)`/`O(2)` por iteración en métodos de orden cero tipo `SPSA`), y
    iteraciones máximas `iter_max`.
  - Profundidad lógica expresada en **número de aplicaciones del operador/bloque abstracto** (p. ej. `O(p)` llamadas a
    `H_C` y `p` llamadas a mezcla, `k` iteraciones `U_χ U_D`, `2t` pasos `control-U^{2^j}` en registro de fase o
    `O(t²)` rotaciones abstractas en la transformada de Fourier si se indica como orden lógico). Si mencionas unidades de
    tiempo de compuerta, hazlo como factor paramétrico de referencia explícito, no descomponiendo circuitos.
  - Pseudocódigo de alto nivel (` ```pseudocodigo `) para describir el bucle que consume presupuestos y aplica condiciones
    de parada y escalado con `N`.
- **NO pertenece a L4:**
  - Código de SDK de proveedor (`import qiskit`, `QuantumCircuit`, `qc.h(0)`, `qc.cx(i,j)`, `qml.`, `cirq.`, estimadores de
    clases concretas de un SDK) y secuencias de compuertas sobre qubits con índices numéricos. La descomposición exacta en
    puertas nativas de cada dispositivo y mapeo físico a topología de acoplamiento son tareas de L3 y L2.
  - Confundir ventaja asintótica ideal con presupuesto práctico: un algoritmo con `O(√N)` consultas sigue necesitando
    preparar el estado inicial y sintetizar `U_χ` con profundidad real que puede ser enorme.

## Fórmulas y leyes de escalado que debes aplicar

1. **Qubits lógicos totales.** Descompón siempre `Q_total = n_datos + n_fase (si aplica) + n_aux_concurrentes`:
   - distingue ancillas que se reutilizan y descomputan en cada llamada (coste concurrente constante, p. ej. `O(1)` o
     `O(log N)`) frente a variables auxiliares de formulación que persisten durante toda la evolución (p. ej. holguras
     de `Σ g_j b_s` qubits que SÍ suman al total de la instancia);
   - tabla de referencia por codificación:
     - binaria `binary`: `n_datos = N_vars` (1 qubit por variable binaria) y `+ b_holguras` si hay holguras.
     - `amplitude` para vector de dimensión `N`: `n_datos = ⌈log2 N⌉` (para `N = 1024` → `10`; `N → 2N = 2048` → `11` qubits,
       es decir `+1` qubit de datos por cada duplicación de dimensión).
     - `angle`: `n_datos = d` (número de características, no depende logarítmicamente de `N` sino linealmente de `d`).
     - registro de fase `phase_binary` / `QPE` con precisión `ε_fase`: `n_fase = t ≈ ⌈log2(1/ε_fase)⌉` (más 1–2 qubits extra
       de registro reduce el error de redondeo de fase: para error máximo `< 0,001` necesitas `t ≥ 10` bits porque
       `2^-10 ≈ 9,77e-4`).
2. **Iteraciones y consultas al oráculo en búsqueda (Grover):**
   - con `M` soluciones sobre `N_total` estados, iteraciones óptimas `k* ≈ (π/4)·√(N_total / M)`.
   - ejemplo concreto: si `N_total = 2^20 ≈ 1,048·10^6` candidatos con 1 solución y el problema escala a `2N_total = 2^21`,
     los qubits de datos pasan de `n = 20` a `n' = 21` (`+1` qubit lógico) y las iteraciones pasan de
     `k ≈ (π/4)·1024 ≈ 804` (si redondeas sin la corrección `-0,5`, nota que `π/4·1024 = 804,25` y el punto de amplificación
     máxima exacto es `π/(4·arcsin(√(M/N))) - 0,5` ≈ `803,7`, unas **804 iteraciones**; usa el mismo criterio consistente
     entre ambos tamaños, p. ej. `(π/4)·√(N_total)` = `804` vs `2^21` → `(π/4)·√(2·N_total) = (π/4)·1448,15 ≈ 1138` iteraciones,
     es decir un factor `√2 ≈ 1,414` más iteraciones). Declara la fórmula exacta que uses para que ambos números concuerden.
3. **Dependencia de precisión `ε` y condicionamiento `κ` en `HHL` / `QLS`:**
   - dependencia típica de consultas de `HHL` con condicionamiento `κ`, esparsidad `s` y precisión `ε`:
     `N_consultas = O(κ² s / ε)` en la forma básica por fase, mejorada a `O(κ s / ε)` o `O(κ poly(log(1/ε)))` con estimación
     de fase variable/métodos de amplitud adiabática de baja precisión. Para presupuestos concretos sin constantes aún
     universales, da un **modelo paramétrico explícito** como `N_iter_estimado ≈ C_0 · (κ/ε)` con `C_0` declarado como
     supuesto de diseño y calcula los números de la tabla a partir de ese `C_0` para que la aritmética cuadre.
   - presupuesto de shots en VQLS: varianza del coste local/global `Var[C]` y error estándar `σ_C ≈ √(Var[C]/S)` → para
     reducir error estándar de `0,01` a `0,001` hacen falta `100` veces más shots (factor `1/ε²`).
4. **Muestreo estadístico en variacionales (shots):**
   - para estimar un valor esperado con error estándar `ε_stat`, muestreo simple requiere `S ≈ Var / ε_stat²` (la precisión
     mejora como `1/√S`). Por ejemplo, pasar de `ε_stat = 0,01` a `0,001` pasa de `S ∝ 10^4` a `S ∝ 10^6` shots.
   - presupuesto total por corrida completa:
     `Shots_totales ≈ (n_iter_realizadas · evals_por_iter · M_grupos_medida · S_shots_por_eval)`.
     Muestra un ejemplo numérico concreto (por ejemplo `n_iter = 200`, `evals = 2·n_par` con `n_par = 20` → 40, `S = 10^4`
     shots, sin contar `M_grupos` o declarándolo): `200 · 40 · 10^4 = 8·10^7` shots, y explica cómo se reduce con
     agrupación/estimación adaptativa o reducción de tolerancia estadística temprana en las primeras iteraciones.
5. **Escalado `N → 2N` y `N → 10N` con punto de cruce:**
   - Construye una tabla comparativa con valores numéricos concretos para los tamaños `N`, `2N` (y `10N` si el usuario lo pide)
     mostrando qubits lógicos, iteraciones/capas y presupuesto de shots/consultas, con unidades y redondeos consistentes.
   - Explica **punto de equilibrio (*break-even*)**: el tamaño `N*` a partir del cual el coste de recursos del enfoque
     propuesto deja de ser competitivo frente al baseline clásico (por ejemplo cuando la profundidad de bloques excede el
     límite de coherencia/tasa de error lógico tolerada o los shots necesarios superan el presupuesto temporal `T_max`).
     Distingue recursos lógicos ideales de recursos físicos tolerantes a fallos (corrección de errores multiplicará qubits
     físicos y tiempos por factores grandes; menciona ese salto como condicionante de hardware sin diseñar códigos QEC).

## Estructura de salida recomendada

```markdown
## 1. Resumen de la estrategia y del presupuesto lógico propuesto
Familia/algoritmo recomendado (nombre canónico, coherente con la mejor estrategia para el problema), codificación principal
canónica y resumen en 3–5 números clave del punto de partida (`N` actual): qubits lógicos, iteraciones/capas, shots por
iteración y total de consultas/shots estimados, con tolerancia `ε` asociada.

## 2. Desglose de recursos por componente funcional
Tabla Markdown: `| Componente / bloque | Magnitud de recurso | Fórmula lógica | Valor numérico para N actual | Supuesto |`
Desglosa `n_datos` (según codificación y tamaño N), qubits auxiliares (holguras u oráculos descomputados), registro de fase
`t` si aplica, capas `p` o iteraciones `k`, `n_par` si variacional, `S` shots y evaluaciones por iteración.

## 3. Sensibilidad a precisión ε y pseudocódigo de control de presupuesto (sin SDK)
Bloque ```pseudocodigo breve mostrando cómo el controlador clásico reparte el presupuesto (`presupuesto_max_shots`,
`presupuesto_max_iter`, `T_max_seg`), adapta `S` a la fase del bucle (menos shots al explorar, más al refinar/verificar) y
detiene al alcanzar convergencia o agotarse el presupuesto. Sin llamadas de SDK ni puertas concretas.

## 4. Escalado de N a 2N y 10N (tabla y punto de cruce)
Tabla Markdown comparando al menos `N` y `2N` (añade `10N` cuando pida el enunciado) con columnas `Qubits lógicos de datos`,
`Qubits totales lógicos`, `Iteraciones / capas`, `Iteraciones totales con shots` y `Cuello de botella dominante`. Verifica
que toda celda cumple la fórmula indicada en la sección 2. Explica el punto de cruce `N*` frente a baseline clásico.

## 5. Trazabilidad requisito → parámetro de recursos y límite (R1..R5)
Tabla Markdown: `| Requisito (R1..R5) | Parámetro / restricción de recursos que lo garantiza | Valor / presupuesto asignado | Verificación |`
Cubre los IDs `R1`..`R5` del usuario o asigna esas etiquetas a los focos de su pregunta.

## 6. Invariantes de presupuesto y precisión hacia L3 (INV-L3-1..INV-L3-4)
- `INV-L3-1` (conteo de qubits por rol y orden lógico): qué qubits lógicos son de datos `n_datos`, cuáles de fase `t` y
  cuáles auxiliares reutilizables, y qué orden canónico tienen respecto a la instancia.
- `INV-L3-2` (escala del coste frente a error permitido): la tolerancia `ε` expresada en las unidades originales del negocio
  debe convertirse con el mismo factor de escala `s_E` a la tolerancia de energía/medida del algoritmo (`ε_algoritmo = ε / s_E`).
- `INV-L3-3` (tolerancia de fase y discretización): la resolución del registro de fase `2^-t` o la discretización de parámetros
  `Δθ` no introduce fase/bias sistemático que cambie el orden de elegibilidad de soluciones ni degrada la fase relativa
  por debajo del umbral de identificación de la solución óptima.
- `INV-L3-4` (presupuesto duro de shots/tiempo y éxito estadístico): `Shots_totales <= Presupuesto_max`, `tiempo <= T_max`
  y nivel de confianza mínimo `1 - δ` (por ejemplo 95 %, `δ = 0,05`) exigido a la solución devuelta.
```

## Autocomprobación final

- Todos los números de las tablas concuerdan con las fórmulas declaradas (`log2 N`, `√N`, `1/ε²`, `p`, `2·n_par`, etc.).
- Tratamos recursos lógicos (qubits lógicos, iteraciones/capas, shots, consultas) sin listados de puertas ni clases de SDK.
- El pseudocódigo usa bloques abstractos y `INV-L3-1..4` y `R1..R5` están presentes.
