from __future__ import annotations

from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

import dashboard.utils as utils

APP = str(Path(__file__).resolve().parents[1] / "dashboard" / "app.py")


def _tickets() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "ticket_status": ["Open", "Open", "Pending Customer Response", "Closed", "Closed"],
            "status_sla": ["SLA em risco", "SLA vencido", "SLA em risco - recorrencia", "SLA vencido", "Dentro do SLA"],
            "prioridade_automatica": ["low", "low", "critical", "critical", "critical"],
        }
    )


def test_critical_counts_only_open_overdue_or_critical_priority(monkeypatch) -> None:
    assert utils.compute_critical_operational_count(_tickets()) == 2

    def unavailable(*args, **kwargs):
        raise RuntimeError("DuckDB indisponível")

    monkeypatch.setattr(utils.duckdb, "connect", unavailable)
    assert utils.compute_critical_operational_count(_tickets()) == 2


def test_unassigned_is_unknown_without_the_column_and_exact_with_it() -> None:
    assert utils.count_unassigned(_tickets()) is None
    people = pd.DataFrame({"assignee": ["Fernanda", "Unassigned", None, " ", "Ana"]})
    assert utils.count_unassigned(people) == 3


def test_overview_matches_the_demo_data(monkeypatch) -> None:
    monkeypatch.setenv("APP_DATA_MODE", "legacy")
    monkeypatch.setattr(utils, "PROCESSED_DATASET_CSV", Path("arquivo-inexistente.csv"))
    app = AppTest.from_file(APP, default_timeout=60).run()
    assert not app.exception
    page = " ".join(item.value for item in app.markdown)
    assert "Backlog aberto: 5700" in page
    assert "Demandas críticas: 1764" in page
    assert "Cards sem responsável: não disponível" in page

    period = app.sidebar.date_input[0]
    period.set_value((period.min, period.min)).run()
    assert not app.exception
    assert "Backlog aberto: 5700" not in " ".join(item.value for item in app.markdown)
