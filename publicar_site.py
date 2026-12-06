"""Monta e (opcionalmente) publica o site do estudo no GitHub Pages.

  uv run --with-requirements requirements.txt python -I publicar_site.py              # só monta outputs/site/
  uv run --with-requirements requirements.txt python -I publicar_site.py --publicar   # monta, confere e envia (preliminar)
  uv run --with-requirements requirements.txt python -I publicar_site.py --final --publicar

Rode antes run_pipeline.py. Ver src/publicacao.py para as travas.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.publicacao import ativar_pages, checar, montar, publicar, varrer  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", action="store_true", help="sem faixa de preliminar e indexável por buscadores")
    ap.add_argument("--publicar", action="store_true", help="envia para a branch gh-pages e ativa o Pages")
    a = ap.parse_args()
    modo = "final" if a.final else "preliminar"
    print(f"[1/3] travas ({modo}) ...")
    erros = checar(modo)
    if erros:
        print("BLOQUEADO:\n  - " + "\n  - ".join(erros)); return 1
    print("[2/3] montando outputs/site/ ...")
    site = montar(modo)
    erros = varrer(site)
    if erros:
        print("BLOQUEADO (varredura):\n  - " + "\n  - ".join(erros)); return 1
    print("      ", ", ".join(sorted(p.name for p in site.iterdir())))
    if not a.publicar:
        print("[3/3] não publicado (use --publicar). Para ver localmente, sirva outputs/site/.")
        return 0
    print("[3/3] publicando na branch gh-pages ...")
    print("      ", publicar(site, modo))
    print("       URL:", ativar_pages())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
