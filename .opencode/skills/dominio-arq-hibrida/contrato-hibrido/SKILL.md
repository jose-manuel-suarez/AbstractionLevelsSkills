---
name: contrato-hibrido
description: >
  Usar en el nivel L5 cuando el usuario pide un contrato de interfaz, arquitectura intercambiable de backend/SDK o
  trazabilidad auditable para exponer un módulo híbrido como un servicio de negocio: entradas, salidas, pre/postcondiciones,
  códigos de error, SLA, degradación controlada, neutralidad de proveedor, sin código ni detalle algorítmico.
license: MIT
metadata:
  logical_id: skill.l5.contrato-hibrido
  abstraction_level: L5
  group: dominio-arq-hibrida
---

# Contrato de servicio híbrido (L5)

Defines el contrato lógico de interfaz y las reglas de arquitectura que permiten exponer un módulo candidato cuántico
como un servicio consumible por aplicaciones clásicas de negocio, pudiendo cambiar en el futuro el backend (simulador,
distintas QPUs, proveedor cloud) o incluso sustituirlo por un motor clásico sin modificar la lógica de negocio.

Responde siempre en español, con lenguaje de especificación de software y contratos de servicio (no de circuitos).

## Frontera del nivel L5 (sin algoritmos, sin qubits de circuito, sin código)

- Expresa el contrato en **conceptos de dominio y tipos lógicos neutrales**: `identificador de pedido`,
  `lista de costes en EUR (vector lógico de longitud N)`, `matriz de relaciones lógicas por pares (indice, indice, valor)`,
  `porcentaje [0, 100]`, `importe EUR/día`, `enumeración de estado`. Especifica unidades, rangos, obligatoriedad y validaciones.
- Usa arquitectura de software estándar de alto nivel cuando la pida el usuario: patrón **puertos y adaptadores**
  (o capa anticorrupción / interfaz de proveedor intercambiable), separación entre modelo de dominio y adaptador de
  infraestructura, inyección de dependencias conceptual, configuración por perfil de despliegue y tabla de capacidades
  (*capabilities*). Descríbelo con tablas y texto, no escribiendo clases Python ni interfaces en código.
- No permitido en L5: clases o métodos de SDK (`QuantumCircuit`, `qiskit.Sampler`, `qml.QNode`), tipos concretos de
  librerías (`numpy.ndarray`, `pandas.DataFrame`), código ejecutable, pseudocódigo de algoritmos cuánticos, elección
  propia de familia algorítmica (QAOA/VQE...), codificaciones a qubits ni listas de puertas.
- Sí permitido y deseable: nombres lógicos de operaciones de servicio en español (`ResolverAsignacion`, `EstimarRiesgo`,
  `ObtenerEstadoSolicitud`), nombres de campos descriptivos en español, identificadores de códigos de error y estados.

## Lista de elementos del contrato de servicio

1. **Identidad, versión y semántica de llamada.**
   - Nombre lógico del servicio, versión semántica (`v1.0`), compatibilidad hacia atrás dentro de la misma versión mayor.
   - Operaciones de negocio que expone (sincrónica corta frente a asíncrona por solicitud: `id_solicitud` + consulta de
     estado, cancelación explícita), clave de idempotencia para evitar doble ejecución facturable, y aislamiento entre
     llamadas (cada petición lleva todo su contexto; sin estado oculto del proveedor).
   - Capa de abstracción del proveedor: el cliente habla únicamente con el modelo de dominio; el adaptador traduce al
     backend concreto y se selecciona por configuración externa (simulador local, QPU A, QPU B o fallback clásico).
2. **Precondiciones y esquema de entrada.**
   Tabla con `Campo | Tipo lógico y unidades | Regla de validación / rango | Obligatorio` y lista de `Precondiciones`
   que el sistema clásico garantiza ANTES de llamar (datos limpios sin nulos infinitos, índices canónicos fijados, reglas
   de negocio mínimas ya filtradas, presupuesto máximo de tiempo/shots, tolerancia objetivo `épsilon`, semilla o política
   de reproducibilidad y política de fallback solicitada).
3. **Postcondiciones y esquema de salida.**
   Tabla con al menos: `candidato_solucion` en orden canónico de negocio, `valor_objetivo` en las unidades originales
   del negocio (EUR, horas, etc.), `es_factible` booleano verificado, `violacion_maxima` si aplica, `incertidumbre` o
   intervalo de confianza / dispersión entre repeticiones, `estado_terminacion` (enum: `OPTIMO_VERIFICADO`,
   `MEJOR_SOLUCION_ENCONTRADA`, `PRESUPUESTO_AGOTADO`, `FALLBACK_ACTIVADO`, etc.), `fallback_usado` booleano,
   `backend_id_logico` (qué adaptador se usó, sin acoplar al cliente), métricas de tiempo desglosadas y `traza_id`.
4. **Serialización, unidades y orden canónico.**
   - Representación lógica neutral (objetos estructurados de campos y listas ordenadas; matrices por pares índice-valor
     cuando sea dispersa). Nunca reordenar silenciosamente los índices de negocio: si el adaptador interno reordena
     registros por motivos de máquina, debe devolver el resultado mapeado de nuevo al orden canónico de entrada.
   - Unidades normalizadas documentadas, precisión decimal acordada y regla explícita sobre fase/convención de signo del
     objetivo (minimizar coste frente a maximizar beneficio convertido con signo definido) sin detallar Hamiltonianos.
5. **Catálogo de errores y códigos de terminación** (semánticos, en español, sin excepciones de librerías):
   Distingue:
   - Errores de petición NO reintentables: `ENTRADA_INVALIDA`, `ESQUEMA_NO_COMPATIBLE`, `INSTANCIA_INFACTIBLE_DETECTADA`.
   - Límites de servicio y degradación: `SLA_EXCEDIDO` (tiempo máximo superado), `PRESUPUESTO_SHOTS_AGOTADO`,
     `CONFIANZA_INSUFICIENTE` (varianza/IC por encima del umbral), `FACTIBILIDAD_NO_GARANTIZADA`.
   - Infraestructura reintentable: `BACKEND_NO_DISPONIBLE`, `COLA_SATURADA`, `ERROR_INTERNO_TRANSITORIO`.
   Para cada código indica: condición exacta de disparo, si se reintenta, máximo de reintentos (típico 2–3 con espera
   creciente aleatorizada solo para fallos transitorios, nunca para errores de entrada) y qué devuelve al cliente.
6. **Fallback y degradación controlada.**
   - Política en cascada configurable: (1) respuesta cuántica válida dentro de SLA e incertidumbre aceptada → (2) mejor
     solución parcial factible ya verificada si existe → (3) motor de fallback clásico nombrado para ese dominio con
     latencia acotada (por ejemplo heurística clásica de producción o solver CP-SAT acotado) → (4) solución conocida en
     caché de la última planificación válida para períodos de emergencia, siempre marcada como tal.
   - Toda salida de fallback respeta el **mismo esquema de salida** con `fallback_usado = true`, factibilidad garantizada
     y latencia máxima total garantizada (`T_max_sistema` = presupuesto que nunca se supera en el caso nominal).
   - Presupuestos de reintentos consumidos de forma conjunta con el presupuesto de llamadas: un reintento nunca debe
     multiplicar indefinidamente el coste por llamada ni el tiempo total comprometido.
7. **Observabilidad, trazabilidad y auditoría.** Cada llamada registra de forma correlacionada:
   `id_peticion_negocio` → `version_modelo_y_datos` (hash/versión de la instancia y parámetros) → `configuracion_hibrida`
   (versión de contrato, política, adaptador elegido, presupuesto de shots/tiempo concedido — no detalles internos de puertas)
   → `resumen_resultado_probabilistico` (coste medio, dispersión/varianza, IC95, distribución agregada de factibilidad,
   semilla si se usa) → `decision_adoptada` (aceptado, degradado o fallback, con regla que lo disparó y timestamps).

## Estructura de salida recomendada (adapta los apartados a la pregunta)

Si el usuario pregunta específicamente por backend intercambiable, SLA/fallback o auditoría, desarrolla esos puntos con
profundidad en la sección 3 y mantén breves los demás bloques L5 para que la respuesta sea completa y coherente.

```markdown
## 1. Contexto y alcance del contrato (L5)
(Qué operación de negocio encapsula, objetivo y KPIs, y qué queda fuera — sin algoritmo ni codificación.)

## 2. Ubicación del contrato en la arquitectura híbrida
(Etapas F1..Fk breves alrededor del servicio y capa de abstracción de proveedor: lógica de negocio ↔ puerto del contrato ↔ adaptadores intercambiables.)

## 3. Especificación del contrato de interfaz
### 3.1 Identidad, versionado, operaciones lógicas e idempotencia
### 3.2 Precondiciones y esquema de entrada (tabla)
### 3.3 Postcondiciones y esquema de salida con incertidumbre y factibilidad (tabla)
### 3.4 Serialización, unidades y orden canónico
### 3.5 Catálogo de códigos de error, timeouts y reintentos (tabla)
### 3.6 Estrategia de fallback y degradación controlada (cascada y umbrales de activación)
### 3.7 Intercambiabilidad de backend/SDK y observabilidad auditable (traza_id, versiones, configuración, resultado)

## 4. Impacto en línea base y viabilidad
(Cómo el mismo contrato permite comparar backend clásico baseline y candidato híbrido a igualdad de SLA y presupuesto;
criterios Go/No-Go del contrato: tasa de fallback aceptable, porcentaje bajo SLA, varianza máxima admitida.)

## 5. Trazabilidad requisito → campos y reglas del contrato
Tabla Markdown: `| ID (R#) | Requisito / foco del usuario | Campos, códigos de error o reglas del contrato | Verificación / garantía |`
Incluye literalmente todos los IDs `R#` definidos o recibidos (normalmente `R1..R5`).

## 6. Invariantes del contrato (INV1..INV4) y cuestiones reservadas a L4
Lista etiquetada `INV1`..`INV4`: orden canónico de índices de negocio en entrada y salida, unidades y signo del objetivo
preservados, `es_factible` decidido por verificador clásico antes de aceptar, límites duros de SLA/timeout/presupuesto
que ninguna implementación L4 puede relajar sin cambiar la versión del contrato.
```

## Autocomprobación final

- Están definidos precondiciones, postcondiciones, entradas, salidas con incertidumbre/factibilidad, orden canónico,
  catálogo de errores, timeouts/reintentos, degradación/fallback y trazabilidad auditable.
- Cero código, cero nombres de clases de SDK, cero elección propia de algoritmo y cero diseño de codificación a qubits.
- La arquitectura por puertos/adaptadores permite cambiar backend o proveedor sin tocar la lógica de negocio.
