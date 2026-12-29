from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from experiment import analyze


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Analiza una corrida del experimento y genera RESUMEN_METRICAS.md y resultados")
    p.add_argument("run_dir_pos", nargs="?", default=None, help="Directorio de corrida (opcional; por defecto última corrida)")
    p.add_argument("--run-dir", default=None, help="Directorio de corrida explícito")
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args(argv)
    rd_arg = args.run_dir or args.run_dir_pos
    rd = analyze.resolve_run_dir(rd_arg)
    res = analyze.analyze_run(rd, seed=int(args.seed))
    counts = res.get("counts") or {}
    print("Corrida analizada: %s" % rd)
    print("Respuestas OK: %s/%s · Juicios válidos: %s" % (
        counts.get("n_responses_ok"), counts.get("n_tasks_planned"), counts.get("n_judgments_valid")
    ))
    for k, v in (res.get("paths") or {}).items():
        print("  %-22s %s" % (k, v))
    return 0


if __name__ == "__main__":
    sys.exit(main())
