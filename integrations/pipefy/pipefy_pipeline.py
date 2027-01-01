from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover - fallback for environments without python-dotenv

    def load_dotenv() -> bool:
        return False


from integrations.pipefy.pipefy_client import PipefyClient, PipefyError, PipefyTokenError
from integrations.pipefy.pipefy_mapper import map_pipefy_cards_to_dataframe
from integrations.pipefy.pipefy_queries import get_organization_pipes_query
from integrations.pipefy.pipefy_seed import seed_pipefy_cards
from src.automation.pipefy_rules import apply_pipefy_automation_rules
from src.utils.helpers import ensure_directory

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PIPEFY_OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "pipefy_cards_processed.csv"


def _is_true(value: str | None) -> bool:
    return str(value or "").strip().lower() in {"1", "true", "yes", "y"}


@dataclass(frozen=True)
class PipefyResult:
    cards: pd.DataFrame
    is_demo: bool
    reason: str
    reference_ts: pd.Timestamp


def _demo_reference(raw_data: dict[str, Any]) -> pd.Timestamp:
    """The example cards are fixed, so deadlines are read on their own latest date."""
    return map_pipefy_cards_to_dataframe(raw_data)["updated_at"].max()


def load_pipefy_cards(
    pipe_id: str | None = None,
    use_mock: bool = False,
    seed_if_empty: bool = False,
    seed_count: int = 30,
) -> PipefyResult:
    load_dotenv()
    pipe_id = pipe_id or os.getenv("PIPEFY_PIPE_ID", "").strip()
    token = os.getenv("PIPEFY_TOKEN", "").strip()

    raw_data: Any = None
    reason = ""
    if use_mock or _is_true(os.getenv("USE_PIPEFY_MOCK", "false")):
        reason = "Modo demonstração escolhido."
    elif not token:
        reason = "PIPEFY_TOKEN não informado."
    elif not pipe_id:
        reason = "PIPEFY_PIPE_ID não informado."
    else:
        try:
            client = PipefyClient(token=token)
            raw_data = client.fetch_all_cards(pipe_id)
            if not raw_data and seed_if_empty:
                created = seed_pipefy_cards(pipe_id=pipe_id, seed_count=seed_count)
                print(f"Pipe vazio detectado. Seed automático criado: {created} cards.")
                raw_data = client.fetch_all_cards(pipe_id)
        except PipefyError as exc:
            print(f"Falha na API Pipefy ({exc}). Usando dados de exemplo.")
            raw_data = None
            reason = f"A leitura do Pipefy falhou ({type(exc).__name__})."

    is_demo = raw_data is None
    if is_demo:
        raw_data = PipefyClient(use_mock=True).execute_query(query="")
        reference_ts = _demo_reference(raw_data)
    else:
        reference_ts = pd.Timestamp.utcnow().tz_localize(None)

    mapped_df = map_pipefy_cards_to_dataframe(raw_data, reference_ts=reference_ts)
    cards = apply_pipefy_automation_rules(mapped_df, reference_ts=reference_ts)
    ensure_directory(PIPEFY_OUTPUT_FILE.parent)
    cards.to_csv(PIPEFY_OUTPUT_FILE, index=False)
    return PipefyResult(cards=cards, is_demo=is_demo, reason=reason, reference_ts=reference_ts)


def run_pipefy_pipeline(
    pipe_id: str | None = None,
    use_mock: bool = False,
    seed_if_empty: bool = False,
    seed_count: int = 30,
) -> pd.DataFrame:
    return load_pipefy_cards(pipe_id, use_mock, seed_if_empty, seed_count).cards


def list_pipefy_pipes(organization_id: str) -> pd.DataFrame:
    load_dotenv()
    token = os.getenv("PIPEFY_TOKEN", "").strip()
    if not token:
        raise PipefyTokenError("PIPEFY_TOKEN ausente. Nao e possivel listar pipes reais.")
    client = PipefyClient(token=token, use_mock=False)
    payload: dict[str, Any] = client.execute_query(
        query=get_organization_pipes_query(),
        variables={"organization_id": organization_id},
    )
    pipes = payload.get("data", {}).get("organization", {}).get("pipes", [])
    if not isinstance(pipes, list):
        return pd.DataFrame(columns=["pipe_id", "pipe_name"])
    rows = []
    for pipe in pipes:
        if not isinstance(pipe, dict):
            continue
        rows.append({"pipe_id": str(pipe.get("id", "")), "pipe_name": str(pipe.get("name", ""))})
    return pd.DataFrame(rows)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Pipeline de integracao Pipefy para analytics operacional")
    parser.add_argument("--pipe-id", help="ID do Pipe no Pipefy")
    parser.add_argument("--organization-id", help="ID da organizacao Pipefy")
    parser.add_argument("--list-pipes", action="store_true", help="Lista pipes da organizacao e encerra")
    parser.add_argument("--use-mock", action="store_true", help="Forca execucao com dados mock")
    parser.add_argument("--seed-if-empty", action="store_true", help="Cria cards automáticos se pipe estiver vazio")
    parser.add_argument("--seed-count", type=int, default=30, help="Quantidade de cards a criar no seed automático")
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    if args.list_pipes:
        org_id = args.organization_id or os.getenv("PIPEFY_ORGANIZATION_ID", "").strip()
        if not org_id:
            raise ValueError("Informe --organization-id ou PIPEFY_ORGANIZATION_ID para listar pipes.")
        pipes_df = list_pipefy_pipes(organization_id=org_id)
        print(pipes_df.to_string(index=False) if not pipes_df.empty else "Nenhum pipe encontrado.")
        return
    result = load_pipefy_cards(
        pipe_id=args.pipe_id,
        use_mock=args.use_mock,
        seed_if_empty=args.seed_if_empty,
        seed_count=args.seed_count,
    )
    source = f"dados de exemplo. {result.reason}" if result.is_demo else "Pipefy API"
    print(f"Fonte: {source}")
    print(f"Pipeline Pipefy concluido. Registros processados: {len(result.cards)} | Saida: {PIPEFY_OUTPUT_FILE}")


if __name__ == "__main__":
    main()
