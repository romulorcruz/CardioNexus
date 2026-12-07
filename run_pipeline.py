"""Pipeline completo CardioNexus (METODO + dashboard/README.md).

    uv run --with-requirements requirements.txt python -I run_pipeline.py

Camadas: coorte (data/processed) -> métricas + supressão (outputs/agregados) -> QA -> dashboard (outputs/dashboard).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.cohort.build import construir as coorte  # noqa: E402
from src.dashboard.build import construir as dashboard  # noqa: E402
from src.metrics.paineis import gerar  # noqa: E402
from src.qa import relatorio  # noqa: E402
from src.dashboard.validar import main as validar_dashboard  # noqa: E402
from src.poster.build import construir as poster  # noqa: E402
from src.poster.validar import main as validar_poster  # noqa: E402


def main() -> int:
    print("[1/6] coorte ...")
    coorte()
    print("[2/6] métricas + supressão ...")
    r = gerar()
    print("[3/6] QA ...")
    ok = relatorio(r)
    print("[4/6] dashboard ...")
    print("     ", dashboard())
    print("[5/6] validação do dashboard contra os agregados ...")
    falhas = validar_dashboard()
    print("[6/6] pôster A0 + validação ...")
    falhas_poster = validar_poster() if poster() else 0
    print("QA:", "OK" if ok else "FALHAS — ver outputs/qa_relatorio.md", "| Dashboard:", "OK" if not falhas else f"{falhas} falha(s)",
          "| Pôster:", "OK" if not falhas_poster else f"{falhas_poster} falha(s)")
    return 0 if ok and not falhas and not falhas_poster else 1


if __name__ == "__main__":
    raise SystemExit(main())
