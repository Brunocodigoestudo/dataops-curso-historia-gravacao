"""Métricas DORA do projeto, calculadas a partir das execuções do pipeline no GitHub.

Deployment frequency: quantas vezes o pipeline publicou na produção, por semana.
Lead time: quanto tempo leva do commit até a mudança estar na produção.
MTTR: quanto tempo o time leva para sair de um pipeline vermelho e voltar ao verde.
"""

import os
import re
import subprocess
from collections import Counter
from datetime import date, datetime
from statistics import median

import requests


def descobrir_repositorio() -> str:
    """Descobre o repositório sozinho: usuario/repositorio, igual ao endereço no GitHub."""
    # No Codespace, o GitHub já preenche esta variável
    if os.getenv("GITHUB_REPOSITORY"):
        return os.environ["GITHUB_REPOSITORY"]
    # Fora dele, lê o endereço do origin no Git
    origem = subprocess.run(
        ["git", "config", "--get", "remote.origin.url"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return re.search(r"github\.com[:/](.+?)(\.git)?$", origem).group(1)


REPO = descobrir_repositorio()
# O arquivo do pipeline criado na Aula 3
WORKFLOW = "pipeline.yml"


def buscar_execucoes() -> list[dict]:
    """Busca na API do GitHub as últimas 100 execuções do pipeline já terminadas."""
    url = f"https://api.github.com/repos/{REPO}/actions/workflows/{WORKFLOW}/runs"
    resposta = requests.get(
        url,
        headers={"Accept": "application/vnd.github+json"},
        params={"per_page": 100},
        timeout=30,
    )
    resposta.raise_for_status()
    execucoes = [
        e for e in resposta.json()["workflow_runs"] if e["status"] == "completed"
    ]
    # Da mais antiga para a mais nova, como uma linha do tempo
    return sorted(execucoes, key=lambda e: e["created_at"])


def minutos_entre(inicio: str, fim: str) -> float:
    """Diferença em minutos entre duas datas no formato da API (2026-12-02T17:19:51Z)."""
    i = datetime.fromisoformat(inicio)
    f = datetime.fromisoformat(fim)
    return (f - i).total_seconds() / 60


def deploys_por_semana(execucoes: list[dict]) -> dict[str, int]:
    """Deployment frequency: execuções verdes (que chegaram à produção), por semana."""
    por_semana = Counter()
    for e in execucoes:
        if e["conclusion"] == "success":
            ano, semana, _ = date.fromisoformat(e["created_at"][:10]).isocalendar()
            por_semana[f"{ano}, semana {semana:02d}"] += 1
    return dict(sorted(por_semana.items()))


def lead_time_minutos(execucoes: list[dict]) -> float | None:
    """Lead time: mediana do tempo entre o commit e o fim do pipeline verde."""
    tempos = [
        minutos_entre(e["head_commit"]["timestamp"], e["updated_at"])
        for e in execucoes
        if e["conclusion"] == "success"
    ]
    return median(tempos) if tempos else None


def recuperacao_minutos(execucoes: list[dict]) -> tuple[float | None, int]:
    """MTTR: mediana do tempo entre o primeiro vermelho e o próximo verde."""
    tempos = []
    vermelho_desde = None
    for e in execucoes:
        if e["conclusion"] == "failure" and vermelho_desde is None:
            vermelho_desde = e["updated_at"]  # o momento em que o time ficou sabendo
        elif e["conclusion"] == "success" and vermelho_desde is not None:
            tempos.append(minutos_entre(vermelho_desde, e["updated_at"]))
            vermelho_desde = None
    return (median(tempos) if tempos else None), len(tempos)


def formatar(minutos: float | None) -> str:
    """Mostra os minutos de um jeito fácil de ler."""
    if minutos is None:
        return "sem dados ainda"
    if minutos < 60:
        return f"{minutos:.0f} min"
    return f"{minutos / 60:.1f} h"


def main() -> None:
    execucoes = buscar_execucoes()
    verdes = sum(e["conclusion"] == "success" for e in execucoes)
    vermelhas = sum(e["conclusion"] == "failure" for e in execucoes)
    mttr, incidentes = recuperacao_minutos(execucoes)

    print(f"Repositório: {REPO}")
    print(
        f"Execuções do pipeline: {len(execucoes)} ({verdes} verdes, {vermelhas} vermelhas)"
    )
    print()
    print("Deployment frequency (deploys na produção por semana):")
    for semana, total in deploys_por_semana(execucoes).items():
        print(f"  {semana}: {total}")
    print(
        f"Lead time (mediana, do commit à produção): {formatar(lead_time_minutos(execucoes))}"
    )
    print(
        f"MTTR (mediana, do vermelho ao verde): {formatar(mttr)} em {incidentes} incidente(s)"
    )


if __name__ == "__main__":
    main()
