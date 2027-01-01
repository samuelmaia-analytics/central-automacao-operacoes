from __future__ import annotations

import pandas as pd

from dashboard.utils import build_alerts
from src.automation.alert_generator import generate_alerts
from src.automation.pipefy_rules import apply_pipefy_automation_rules
from src.automation.sla_rules import classify_sla_status

NOW = pd.Timestamp("2026-06-15")


def _card(**changes) -> dict:
    card = {
        "ticket_id": "1",
        "title": "Card",
        "priority": "Média",
        "status": "open",
        "current_phase": "Em execução",
        "assignee": "Ana",
        "created_at": "2026-06-01",
        "updated_at": "2026-06-14",
        "due_date": "2026-06-30",
        "closed_at": None,
    }
    return {**card, **changes}


def _apply(*cards: dict) -> pd.DataFrame:
    return apply_pipefy_automation_rules(pd.DataFrame(cards), reference_ts=NOW)


def test_open_ticket_past_deadline_is_overdue() -> None:
    assert classify_sla_status(None, 24, True, age_hours=25) == "SLA vencido"
    assert classify_sla_status(None, 24, True, age_hours=24) == "SLA em risco"
    assert classify_sla_status(None, 24, True, age_hours=None) == "SLA em risco"
    assert classify_sla_status(None, 24, False, age_hours=500) == "Sem dados"


def test_card_closed_late_counts_as_overdue_without_urgent_alert() -> None:
    late = _card(status="closed", current_phase="Resolvido", due_date="2026-06-05", closed_at="2026-06-14")
    on_time = _card(status="closed", current_phase="Resolvido", due_date="2026-06-14", closed_at="2026-06-14")
    result = _apply(late, on_time)
    assert result["sla_status"].tolist() == ["SLA vencido", "Dentro do SLA"]
    assert result["automation_alert"].tolist() == ["Monitoramento", "Monitoramento"]
    assert result["recommended_action"].tolist() == ["Encerrar ou atualizar status"] * 2


def test_bottleneck_never_hides_a_more_urgent_alert() -> None:
    result = _apply(
        _card(due_date="2026-06-05", priority="Crítica", assignee=None),
        _card(priority="Crítica", assignee=None),
        _card(assignee=None, updated_at="2026-06-02"),
        _card(updated_at="2026-06-02"),
        _card(due_date="2026-06-16"),
        _card(),
    )
    assert result["automation_alert"].tolist() == [
        "SLA vencido",
        "Prioridade crítica",
        "Sem responsável",
        "Card parado",
        "SLA em risco",
        "Gargalo de workflow",
    ]


def _tickets() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "ticket_id": [1, 2, 3],
            "customer_email": ["a@example.com"] * 3,
            "ticket_status": ["Open"] * 3,
            "ticket_priority": ["critical", "critical", "low"],
            "prioridade_automatica": ["critical", "critical", "low"],
            "status_sla": ["SLA vencido", "SLA em risco - recorrencia", "SLA em risco - recorrencia"],
            "flag_demanda_critica": [True, True, False],
            "cliente_recorrente": [True] * 3,
            "idade_ticket_horas": [30.0, 20.0, 10.0],
            "sla_horas": [24, 24, 96],
        }
    )


def test_recurrence_never_hides_overdue_or_critical_tickets() -> None:
    assert generate_alerts(_tickets())["tipo_alerta"].tolist() == [
        "SLA vencido",
        "Demanda critica",
        "Recorrencia cliente",
    ]
    assert build_alerts(_tickets())["tipo_alerta"].tolist() == ["SLA vencido", "Prioridade crítica", "Recorrência"]
