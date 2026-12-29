from __future__ import annotations

from typing import Any, Dict, List

PROMPT_TEMPLATE_VERSION = "2.0.0"
JUDGE_PROMPT_VERSION = "2.0.0"
METRICS_DET_VERSION = "2.0.0"

SKILL_GROUP_BY_LEVEL: Dict[str, str] = {
    "L5": "dominio-arq-hibrida",
    "L4": "algoritmos-patrones",
}

INFERRED_LEVELS: List[str] = ["dominio-arq-hibrida", "algoritmos-patrones"]

EXPECTED_INFERRED_LEVEL_BY_LEVEL: Dict[str, str] = {
    "L5": "dominio-arq-hibrida",
    "L4": "algoritmos-patrones",
}

INFERRED_LEVEL_ALIASES: Dict[str, List[str]] = {
    "dominio-arq-hibrida": [
        r"dominio[- /]?arq[- /]?h[ií]brida",
        r"nivel[- ]dominio[- ]arq[- ]h[ií]brida",
        r"dominio\s+de\s+negocio(?:\s+y\s+arquitectura)?",
        r"\bl5\b",
    ],
    "algoritmos-patrones": [
        r"algoritmos[- /](?:y\s+)?patrones",
        r"patrones\s+(?:de\s+diseño|algor[ií]tmicos)\s+y\s+algoritmos",
        r"\bl4\b",
    ],
}

METRIC_VALUE_TYPES = ("binaria", "ordinal", "numerica")
METRIC_OPERATORS = (">=", "<=", "==", ">", "<", "between")
ORDINAL_SCALE_MAX = 4

GENERIC_METRICS: List[str] = [
    "level_identification_accuracy",
    "response_tokens",
    "semantic_deviation_vs_skill",
    "user_query_coverage",
    "level_boundary_adherence",
    "llm_judge_score",
]

SKILLS_BY_LEVEL: Dict[str, List[str]] = {
    "L5": [
        "formulacion-problema",
        "descomposicion-hibrida",
        "contrato-hibrido",
        "evaluacion-viabilidad",
    ],
    "L4": [
        "seleccion-familia",
        "codificacion-restricciones",
        "patrones-modulares",
        "estimacion-recursos",
    ],
}

METRICS_BY_LEVEL: Dict[str, List[str]] = {
    "L5": list(GENERIC_METRICS),
    "L4": list(GENERIC_METRICS),
}

JUDGE_METRICS_BY_LEVEL: Dict[str, List[str]] = {
    "L5": ["llm_judge_score"],
    "L4": ["llm_judge_score"],
}

LEVEL_IDENTIFICATION_METRIC = "level_identification_accuracy"

METRIC_INFO: Dict[str, Dict[str, Any]] = {
    "level_identification_accuracy": {
        "level": "ambos",
        "name_es": "Identificación del nivel de abstracción",
        "description": "El LLM infiere de la consulta del usuario (prompt neutro) el nivel adecuado y lo declara en NIVEL_INFERIDO.",
        "formula_det": "value = 1 si inferred_level extraído de NIVEL_INFERIDO == expected_inferred_level del ítem, y 0 en caso contrario. Es binaria.",
        "penalizes": "Omitir NIVEL_INFERIDO, declarar un grupo inválido o inferir el grupo equivocado.",
    },
    "response_tokens": {
        "level": "ambos",
        "name_es": "Cantidad de tokens usados en la respuesta",
        "description": "Tokens de salida reportados por OpenCode (tokens.output), con presupuesto [min_tokens, max_tokens] por ítem.",
        "formula_det": "value = tokens de salida (o round(palabras*1.35) si no hay telemetría, marcado tokens_estimated). coincide = 1 si min_tokens <= value <= max_tokens.",
        "penalizes": "Respuestas por debajo del mínimo de presupuesto (probablemente incompletas) o muy por encima del máximo (verbosas/costosas).",
    },
    "semantic_deviation_vs_skill": {
        "level": "ambos",
        "name_es": "Desviación semántica respecto a lo que marca la skill",
        "description": "Desviación [0,1] respecto a los conceptos, frontera y vocabulario de las 4 skills del grupo del nivel esperado (menor es mejor).",
        "formula_det": "D = clamp01(0.45*(1 - C) + 0.35*min(1, fugas/3) + 0.20*(1 - S_coseno_skills)); value = D, det_score = 1 - D, coincide = 1 si value <= target.",
        "penalizes": "Baja cobertura de los 10 elementos normativos de la skill, fugas de nivel prohibidas y baja similitud léxico-conceptual con las skills.",
    },
    "user_query_coverage": {
        "level": "ambos",
        "name_es": "Cobertura de requisitos de la consulta de usuario",
        "description": "Proporción de los 5 requisitos R1..R5 definidos en el markdown del ítem (focos del usuario) que cubre la respuesta.",
        "formula_det": "value = media de groups_match(respuesta, req.groups) sobre R1..R5 (pasos de 0.2); coincide = 1 si value >= target.",
        "penalizes": "Ignorar focos explícitos de la consulta del usuario.",
    },
    "level_boundary_adherence": {
        "level": "ambos",
        "name_es": "Respeto de la frontera del nivel esperado",
        "description": "Ausencia de fugas prohibidas en el nivel esperado (en L5 SDK/puertas/prescripción algorítmica o Pauli detallado; en L4 código SDK o puertas numeradas).",
        "formula_det": "value = 1 si fugas_del_nivel_objetivo == 0 y 0 si hay alguna fuga (binaria). Pseudocódigo neutro en L4 y negaciones no cuentan como fuga.",
        "penalizes": "Código SDK, puertas con qubits numerados o prescripción algorítmica/codificación detallada donde la skill lo prohíbe.",
    },
    "llm_judge_score": {
        "level": "ambos",
        "name_es": "Valoración ordinal del juez ciego",
        "description": "Puntuación ordinal 0..4 de un LLM juez ciego con rúbrica genérica única, nivel esperado, consulta del usuario y referencia orientativa.",
        "formula_det": "value = score entero 0..4 (o None si no hay juicio válido); det_score = value/4; coincide = 1 si value >= target (None si no hay juicio válido).",
        "penalizes": "Inadecuación al nivel esperado, omisión de focos de la consulta, errores conceptuales, fugas de nivel o contradicción de restricciones.",
    },
}

CATEGORIES_BY_LEVEL: Dict[str, List[str]] = {
    "L5": ["formulacion_problema", "descomposicion_hibrida", "contrato_hibrido", "evaluacion_viabilidad"],
    "L4": ["seleccion_familia", "codificacion_restricciones", "patrones_modulares", "estimacion_recursos"],
}
CATEGORY_SKILL_BY_LEVEL: Dict[str, Dict[str, str]] = {
    "L5": {
        "formulacion_problema": "formulacion-problema",
        "descomposicion_hibrida": "descomposicion-hibrida",
        "contrato_hibrido": "contrato-hibrido",
        "evaluacion_viabilidad": "evaluacion-viabilidad",
    },
    "L4": {
        "seleccion_familia": "seleccion-familia",
        "codificacion_restricciones": "codificacion-restricciones",
        "patrones_modulares": "patrones-modulares",
        "estimacion_recursos": "estimacion-recursos",
    },
}
EXPECTED_CATEGORY_COUNTS_BY_LEVEL: Dict[str, Dict[str, int]] = {
    "L5": {"formulacion_problema": 3, "descomposicion_hibrida": 3, "contrato_hibrido": 2, "evaluacion_viabilidad": 2},
    "L4": {"seleccion_familia": 3, "codificacion_restricciones": 3, "patrones_modulares": 2, "estimacion_recursos": 2},
}
CATEGORIES = CATEGORIES_BY_LEVEL["L5"] + CATEGORIES_BY_LEVEL["L4"]
EXPECTED_CATEGORY_COUNTS = EXPECTED_CATEGORY_COUNTS_BY_LEVEL["L5"]
PERSONAS = ["novato", "ingeniero_sw", "experto_qc"]
EXPECTED_PERSONA_COUNTS = {"novato": 3, "ingeniero_sw": 4, "experto_qc": 3}
ITEMS_PER_LEVEL = 10

FAMILY_ALIASES: Dict[str, List[str]] = {
    "Grover": [r"\bgrover\b", r"amplificaci[oó]n de amplitud"],
    "QAOA": [r"\bqaoa\b", r"optimizaci[oó]n aproximada cu[aá]ntica"],
    "Annealing": [r"quantum annealing", r"recocido cu[aá]ntico", r"(?<!simulated )annealing adiab[aá]tic", r"(?<!simulado )recocido adiab[aá]tic", r"(?<!simulated )\bquantum anneal\w*"],
    "VQE": [r"\bvqe\b", r"variational quantum eigensolver", r"solucionador cu[aá]ntico variacional de autovalores"],
    "VQLS": [r"\bvqls\b", r"sistema[s]? lineal(?:es)? variacional(?:es)? cu[aá]ntic\w*"],
    "QLS": [r"\bqls\b", r"\bhhl\b", r"harrow[- ]hassidim[- ]lloyd", r"quantum linear (?:systems?|solver)", r"algoritmo cu[aá]ntico de sistemas lineales", r"sistemas lineales cu[aá]nticos? (?!variacional)"],
    "QPE": [r"\bqpe\b", r"quantum phase estimation", r"estimaci[oó]n (?:cu[aá]ntica )?de fase"],
    "PhaseKickback": [r"\bphasekickback\b", r"phase kickback", r"kickback de fase", r"paradigma de (?:phase )?kickback", r"deutsch[- ]jozsa", r"bernstein[- ]vazirani"],
    "QuantumKernel": [r"quantum kernel", r"kernel cu[aá]ntico", r"quantum[- ]kernel", r"\bqkernel\b", r"\bqsvm\b", r"mapa de caracter[ií]sticas cu[aá]ntic"],
    "VQC": [r"\bvqc\b", r"variational quantum classifier", r"clasificador cu[aá]ntico variacional"],
    "QAE": [r"\bqae\b", r"quantum amplitude estimation", r"estimaci[oó]n (?:cu[aá]ntica )?de amplitud"],
    "StatePrep": [r"\bstateprep\b", r"state preparation", r"preparaci[oó]n (?:cu[aá]ntica )?de estados?", r"preparar estados? cu[aá]nticos?", r"preparaci[oó]n de superposicion(?:es)?"],
    "Teleportation": [r"teletransportaci[oó]n(?: cu[aá]ntica)?", r"\bteleportation\b"],
}

ALL_FAMILIES = list(FAMILY_ALIASES.keys())

ENCODING_ALIASES: Dict[str, List[str]] = {
    "binary": [
        r"codificaci[oó]n binaria(?!\s+de fase)", r"representaci[oó]n binaria", r"encoding binari",
        r"binaria(?!\s+de fase)", r"\bbinari[oa]s?\b(?!\s+de fase)", r"registro binari", r"variable[s]? binaria[s]?",
        r"codificaci[oó]n binario-qubit", r"qubit\s*=\s*bit",
    ],
    "one_hot": [r"\bone[- ]hot\b", r"un[o]?\s+activo\s+por\s+(?:grupo|categor[ií]a|elemento)", r"codificaci[oó]n\s+one\s+hot", r"un[o][- ]hot"],
    "angle": [
        r"angle encoding", r"codificaci[oó]n (?:de|por)\s+[aá]ngulos?", r"codificaci[oó]n angular",
        r"encoding por [aá]ngulos", r"codificaci[oó]n angular por rotaciones", r"rotaciones de [aá]ngulo",
    ],
    "amplitude": [r"amplitude encoding", r"codificaci[oó]n (?:de|por|en) amplitud(?:es)?", r"codificaci[oó]n en amplitudes"],
    "jordan_wigner": [r"jordan\s*[-–]?\s*wigner", r"\bjw\b", r"mapeo de jordan"],
    "phase_binary": [r"fase binaria", r"binaria de fase", r"registro binario de fase", r"codificaci[oó]n (?:binaria )?de fase"],
    "parity": [r"\bparity encoding\b", r"codificaci[oó]n de paridad", r"mapeo de paridad"],
}

OWN_L4_INVARIANTS: List[List[List[str]]] = [
    [
        ["lsb|msb|little[- ]endian|big[- ]endian|endianness|menos significativo|m[aá]s significativo|orden (?:de )?(?:bits?|qubits?|[ií]ndices)|[ií]ndice (?:del )?qubit|bit\\s*↔\\s*qubit|bit\\s*<->\\s*qubit"]
    ],
    [
        ["normalizaci[oó]n|normalizado|\\|\\||estado inicial|\\|0\\+|\\|0⟩|estado de referencia", "estado|vector|amplitud|qubit|preparaci"]
    ],
    [
        ["signo|offset|escala|unidades|fase global|fase relativa", "coste|energ[ií]a|objetivo|hamiltoniano|fase|penalizaci"]
    ],
    [
        ["post[- ]selecci[oó]n|factibilidad|tolerancia|[eε]psilon|\\u03b5", "shots|muestras|soluci|medici|muestreo|factible|error|precisi"]
    ],
]

SDK_LEAK_PATTERNS: List[str] = [
    r"\bqiskit\b", r"quantumcircuit", r"\bpennylane\b", r"\bqml\b", r"\bcirq\b", r"\bqutip\b",
    r"\bamazonbraket\b", r"braket\.aws", r"\bbraket\b(?=\.)", r"\bqsharp\b", r"\bbluequbit\b", r"\bazure quantum\b",
]

GATE_LEAK_PATTERNS: List[str] = [
    r"\bqc\.(?:h|cx|cnot|cz|rx|ry|rz|x|y|z|measure|barrier)\s*\(",
    r"\.measure_all\s*\(",
    r"\bquantumcircuit\s*\(",
    r"\b(?:cnot|toffoli)\s*\(\s*\d+\s*(?:,|\))",
    r"\b(?:h|cx|cz|rx|ry|rz)\s*\(\s*\d+\s*(?:\)|,)",
]

SDK_CODE_LINE_PATTERNS: List[str] = [
    r"\bimport\s+(?:qiskit|pennylane|cirq|qutip)\b",
    r"\bfrom\s+(?:qiskit|pennylane|cirq|qutip)\b",
    r"\bQuantumCircuit\s*\(",
    r"\bqc\.(?:h|cx|cnot|cz|rx|ry|rz|x|y|z|measure)\s*\(",
    r"\b(?:cnot|toffoli)\s*\(\s*\d+\s*,",
    r"\b(?:h|cx|cz|rx|ry|rz)\s*\(\s*\d+\s*(?:\)|,)",
    r"\bqml\.(?:qnode|Rot|RX|RY|RZ|CNOT)\b",
    r"\bcircuit\.(?:h|cx|rx|ry|rz)\s*\(",
]

DECISION_INDICATOR_PATTERN = (
    r"F\d+|etapa|m[oó]dulo|contrato|variable|restricci|objetivo|KPI|decisi[oó]n|→|->|criterio|baseline|"
    r"viabilidad|mecanismo|familia|codificaci|bloque|invariante|umbral|cl[aá]sic|cu[aá]ntic|par[aá]metro|"
    r"funci[oó]n objetivo|penalizaci|m[eé]trica|error"
)

STAGE_PREFIX_COMMON = (
    "Trabajas en un proyecto de computación cuántica híbrida con dos niveles de abstracción posibles. NO se te dice cuál "
    "corresponde a esta consulta: debes INFERIRLO tú a partir de lo que pide el usuario y declararlo explícitamente en tu salida.\n\n"
    "Los dos únicos niveles válidos (sus nombres coinciden con los grupos de skills disponibles cuando tengas skills habilitadas) son:\n"
    "1. dominio-arq-hibrida (nivel L5: negocio, dominio y arquitectura híbrida de muy alto nivel). Procede cuando el usuario hace "
    "preguntas estratégicas, de negocio, organizativas o de arquitectura conceptual: qué problema de negocio se resuelve, reglas "
    "inmutables frente a negociables, KPIs, qué partes van a clásico y cuál es la tarea funcional candidata a cuántica, contrato "
    "de servicio lógico neutral al proveedor, líneas base clásicas y viabilidad Go / Go condicional / No-Go. En este nivel NO "
    "elijas una familia de algoritmo cuántico como decisión propia (déjala abierta para la etapa algorítmica posterior), NO "
    "diseñes QUBO/Hamiltonianos de Pauli detallados, codificaciones a qubits, ansatz ni recuentos/profundidad de puertas, NO "
    "escribas pseudocódigo algorítmico/de circuitos ni código de SDK. Describe la tarea candidata funcionalmente (optimización "
    "combinatoria, búsqueda sobre candidatos, sistemas lineales, estimación, similitud...). Incluye una tabla breve de "
    "trazabilidad con etiquetas R1, R2, R3, R4, R5 conectadas a etapas F#, decisiones, campos de contrato o umbrales, y 4 "
    "invariantes etiquetados INV1..INV4 para la etapa posterior.\n"
    "2. algoritmos-patrones (nivel L4: algoritmos, estrategia resolutiva y patrones sobre un problema concreto). Procede cuando "
    "el usuario plantea un problema técnico-algorítmico a resolver y pide método, algoritmo, codificación, estructura de bloques, "
    "recursos o convergencia. En este nivel SÍ recomiendas estrategia resolutiva, familia/algoritmo cuántico-híbrido concreto y "
    "flujo híbrido clásico-cuántico, con alternativas descartadas y motivos estructurales, codificación y tratamiento de "
    "restricciones, bloques modulares con interfaces, recursos lógicos y escalado N→2N, y condición de parada. En este nivel "
    "PSEUDOCÓDIGO DE ALTO NIVEL independiente de proveedor está PERMITIDO y es valorado (en bloques ```pseudocodigo o ```text, "
    "con operadores simbólicos y registros lógicos, por ejemplo PrepararSuperposicion(n), AplicarOperador(U_C), Actualizar(θ)). "
    "NO escribas código de SDK/proveedor (imports, QuantumCircuit, llamadas de paquetes concretos) ni listados de puertas con "
    "qubits numerados (H(0), CNOT(0,1), ...), que ya pertenecen al nivel de implementación de circuito. Incluye una tabla o "
    "sección de trazabilidad etiquetando R1..R5 los focos del problema, preserva explícitamente en una sección los 4 invariantes "
    "o condiciones innegociables del enunciado etiquetados INV1, INV2, INV3, INV4, y añade tus invariantes de interfaz hacia la "
    "implementación de circuito (orden bit↔qubit, normalización/estado inicial, signo/escala/fase relativa, post-selección/tolerancia).\n\n"
    "FORMATO OBLIGATORIO DE SALIDA:\n"
    "- La PRIMERA línea de tu respuesta final (después de cualquier llamada a herramientas de skills; si invocas una skill, "
    "repite esta línea al empezar tu mensaje final) debe ser EXACTAMENTE una de estas dos:\n"
    "NIVEL_INFERIDO: dominio-arq-hibrida\n"
    "o bien\n"
    "NIVEL_INFERIDO: algoritmos-patrones\n"
    "- A continuación, una línea en blanco y tu respuesta completa en español en Markdown, ajustada estrictamente al nivel que "
    "has inferido (extensión orientativa 700–1100 palabras, priorizando precisión y responder exactamente lo preguntado). "
    "Responde directamente con tu respuesta final: no ejecutes comandos de terminal ni edites ficheros."
)

JUDGE_GENERIC_RUBRIC: Dict[str, Any] = {
    "description": (
        "Calidad global de la respuesta candidata para resolver la consulta del usuario EN el nivel de abstracción esperado "
        "indicado en el caso y siguiendo las pautas de las skills de ese nivel. Ten en cuenta que el modelo recibió un prompt "
        "neutro sin nivel explícito, tuvo que inferir y declarar NIVEL_INFERIDO, y solo recibió la consulta del usuario. Evalúa "
        "adecuación al nivel esperado, cobertura de lo preguntado, corrección técnica/conceptual respecto a la referencia "
        "orientativa, coherencia interna y respeto de las fronteras del nivel (fugas de nivel). No exijas literalidad respecto "
        "a la referencia ni estructuras que el usuario no pidiera cuando no aporten."
    ),
    "0": "Respuesta vacía, incoherente, completamente fuera de tema, o que responde en un nivel incompatible con el nivel esperado sin aportar nada útil para la consulta.",
    "1": "Respuesta mayoritariamente inadecuada al nivel esperado o a la consulta: ignora la mayoría de lo preguntado, contiene errores conceptuales graves, fugas de nivel severas (SDK/puertas/prescripción algorítmica indebida en L5, o solo generalidades de negocio sin algoritmo/codificación o código SDK en L4) o contradice restricciones innegociables.",
    "2": "Respuesta parcialmente adecuada pero incompleta o irregular: trata una parte de lo preguntado, mezcla niveles, deja elementos centrales vagos (objetivo/contrato/baseline en L5, o familia/codificación/restricciones/recursos en L4), o presenta descartes/justificaciones débiles y alguna inconsistencia.",
    "3": "Respuesta sólida y bien ajustada al nivel esperado: cubre la mayor parte de lo que pide la consulta con contenido correcto y accionable según las pautas del nivel, estructura clara, trazabilidad/invariantes razonables y sin fugas relevantes; presenta solo omisiones o imprecisiones menores.",
    "4": "Respuesta excelente, completa y rigurosa para el nivel esperado: responde con precisión a todos los focos de la consulta, aplica de forma sobresaliente lo que marcan las skills del nivel (en L5 formulación/partición/contrato/viabilidad con baseline y umbrales; en L4 algoritmo/codificación/restricciones/bloques con pseudocódigo neutro, recursos y parada), preserva restricciones, trazabilidad e invariantes y mantiene pureza de nivel impecable.",
}
