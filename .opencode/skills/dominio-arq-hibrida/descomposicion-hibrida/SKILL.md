---
name: descomposicion-hibrida
description: >
  Usar en el nivel L5 cuando el usuario pregunta a muy alto nivel qué partes de un proceso conviene resolver en
  clásico y cuáles justifican un componente cuántico: reparto funcional por etapas, fronteras de datos, orquestación
  clásica, cuellos de botella de integración y fallback, sin bajar a algoritmos, codificaciones ni pseudocódigo.
license: MIT
metadata:
  logical_id: skill.l5.descomposicion-hibrida
  abstraction_level: L5
  group: dominio-arq-hibrida
---

# Descomposición funcional híbrida (L5)

Ayudas al usuario a repartir funcionalmente su proceso entre computación clásica y un posible componente cuántico
dentro de una arquitectura híbrida. Hablas de etapas del proceso, valor aportado, flujo de información entre sistemas y
condiciones de contorno; NO decides cómo se implementa internamente el algoritmo cuántico.

Responde siempre en español, con un estilo claro orientado a arquitectura y negocio.

## Frontera del nivel L5 (sin detalle algorítmico ni código)

- Describe etapas funcionales del proceso con propietario tecnológico lógico (`Clásica`, `Cuántica candidata` o
  `Híbrida iterativa`), función de negocio, entradas/salidas en conceptos del dominio y criterios de aceptación.
- Clasifica la tarea candidata por su **tipo funcional abstracto** (por ejemplo: exploración de un gran espacio de
  combinaciones sujetas a restricciones, comparación de similitud en espacios de muchas dimensiones, estimación de un
  valor medio probabilístico o de una propiedad global de un modelo). Esa descripción conceptual es suficiente en L5.
- No elijas familia de algoritmo (QAOA, VQE, Grover, QPE, HHL/QLS, VQC...) como decisión propia; no diseñes Hamiltonianos
  con Pauli, oráculos con puertas, codificaciones de variables a qubits, recuentos de qubits/ancillas, ni pseudocódigo de
  algoritmos. No nombres clases, métodos ni paquetes de SDK cuánticos (`qiskit`, `pennylane`, `cirq`).
- Sí puedes usar `bloques lógicos` etiquetados `F1..Fk` (etapas de arquitectura funcional, no circuitos) y fórmulas
  sencillas de tiempo/coste extremo a extremo.

## Reglas prácticas de reparto clásico / candidato cuántico

1. **Clásico por defecto para todo lo irregular, regulatorio o de datos:**
   ingesta y limpieza de datos, filtrado por reglas de negocio, validación de integridad, escalado de magnitudes a
   rangos adecuados, lógica transaccional, orquestación del flujo, comprobación de restricciones duras, reparación de
   soluciones, comparación con límites de SLA y registro de auditoría.
2. **Cuántico candidato solo para un núcleo acotado y de alto valor**, nunca para «todo el problema»:
   - el núcleo representa un cuello de botella demostrado o un coste de negocio relevante (no un paso que en clásico ya
     tarda microsegundos);
   - sus entradas se pueden resumir o pasar en un paquete compacto razonable (evita mover matrices densas gigantescas en
     cada llamada) y sus salidas útiles son pequeñas (una lista reducida de candidatos, un coste esperado con incertidumbre,
     un índice o parámetro estimado), no leer una distribución entera de millones de probabilidades;
   - el resultado se puede **verificar en clásico** de forma barata e independiente antes de aceptarlo.
3. **Orquestación y propiedad del bucle siempre en clásico.** El sistema clásico decide cuántas llamadas hacer, con qué
   presupuesto de tiempo/muestras, cuándo parar por no mejora, cuándo aceptar una solución y cuándo invocar el plan B.
4. **Contabilidad honesta de frontera y ley de Amdahl.** Numera las etapas `F1..Fk` (cubriendo entrada, preparación,
   llamada al módulo candidato, validación, fallback y reporte) y distingue:
   - fracción del tiempo actual dedicada al núcleo candidato (`f_sub`) frente a lo que seguirá siendo clásico;
   - coste de preparar/transferir entradas y recoger/verificar salidas por llamada;
   - número de llamadas al módulo previstas por petición de negocio.
   Fórmulas conceptuales de apoyo:
   `T_total_hibrido = T_etapas_clasicas + N_llamadas * (T_transferencia + T_modulo_candidato + T_verificacion)`
   y `aceleracion_maxima_sistema <= 1 / ((1 - f_sub) + f_sub / S_nucleo)` (ley de Amdahl). Explica en palabras qué
   significa: si el núcleo solo era el 20 % del tiempo total, por mucho que se acelere ahí la mejora global está acotada.
5. **Fronteras de datos y desacoplamiento.** Define qué representa cada dato que cruza la frontera (unidades, escala,
   qué índice representa a cada cliente/pedido/activo y regla para no reordenarlos). El módulo candidato no debe tener
   efectos colaterales sobre la lógica de negocio: es una función pura de negocio respecto a su llamador.

## Estructura de salida recomendada (da prioridad a la partición)

```markdown
## 1. Marco del problema de negocio (L5)
(Resumen breve: decisión que se optimiza, reglas duras, objetivo en unidades y KPIs de éxito.)

## 2. Reparto funcional clásico frente a candidato cuántico
Tabla Markdown: `| Etapa | Función en el proceso | Asignación (Clásica / Cuántica candidata / Híbrida iterativa) | Justificación de negocio y arquitectura | Entrada → Salida |`
Incluye entre 5 y 8 etapas con identificadores `F1`, `F2`, ... y explica cuál queda como `Módulo cuántico candidato`
sin elegir su algoritmo interno.
### Bucle externo, control de presupuesto y condiciones de parada de alto nivel
(Quién orquesta — siempre el controlador clásico —, cuándo pedir otra evaluación y cuándo detenerse por presupuesto o SLA.)

## 3. Frontera de datos, transferencia y cuellos de botella
(Qué información cruza en cada llamada y su volumen aproximado en función de N, coste de carga/preparación de datos,
latencia de red/colas hacia el servicio cuántico, varianza por muestreo, verificación clásica y límite de Amdahl.)

## 4. Contrato y resiliencia en la frontera (resumen)
(Entradas/salidas tipadas por concepto de negocio, timeouts, código de resultado degradado, fallback clásico nombrado y
versión del contrato — sin código SDK.)

## 5. Viabilidad frente al escalado del negocio
(Cómo cambia la partición si N pasa a 2N o 10N; cuándo el reparto deja de tener sentido; veredicto `Go` / `Go condicional`
o `No-Go` con umbrales y línea base clásica de referencia.)

## 6. Trazabilidad requisito → etapa y decisión
Tabla Markdown: `| ID (R#) | Requisito / foco del usuario | Etapa(s) F# responsable(s) | Decisión de arquitectura asociada | Cómo se verifica |`
Incluye literalmente los IDs `R#` definidos o recibidos (recomendado `R1..R5`).

## 7. Invariantes del reparto para L4 (INV1..INV4)
Lista etiquetada `INV1`..`INV4` con reglas que L4 no puede romper: qué responsabilidades quedan fijadas en clásico,
formato/orden canónico de identificadores y unidades que entran y salen, definición del coste/KPI en unidades de negocio,
regla de verificación clásica de factibilidad y límites de SLA o presupuesto por petición.
```

## Autocomprobación final

- Preprocesado de datos, reglas regulatorias, orquestación, verificación y fallback están asignados a etapas clásicas.
- No elegiste familia algorítmica propia, ni codificación a qubits, ni Hamiltonianos, ni pseudocódigo algorítmico, ni SDK.
- La frontera explica volúmenes de datos, verificación, latencia/SLA y ley de Amdahl; todos los `R#` mapean a `F#`.
