from __future__ import annotations

import pytest

from integrations.pipefy import pipefy_pipeline
from integrations.pipefy.pipefy_client import PipefyClient, PipefyConnectionError, PipefyGraphQLError


def _page(ids: list[str], cursor: str | None) -> dict:
    return {
        "data": {
            "cards": {
                "edges": [{"node": {"id": card_id, "title": "Card"}} for card_id in ids],
                "pageInfo": {"hasNextPage": cursor is not None, "endCursor": cursor},
            }
        }
    }


@pytest.fixture
def api(monkeypatch, tmp_path):
    monkeypatch.setattr(pipefy_pipeline, "load_dotenv", lambda: False)
    monkeypatch.setattr(pipefy_pipeline, "PIPEFY_OUTPUT_FILE", tmp_path / "cards.csv")
    monkeypatch.setenv("PIPEFY_TOKEN", "token-de-teste")
    monkeypatch.setenv("PIPEFY_PIPE_ID", "1")
    monkeypatch.setenv("USE_PIPEFY_MOCK", "false")

    def respond(pages: dict):
        calls = []

        def execute(self, query, variables=None):
            calls.append(variables["after"])
            page = pages[variables["after"]]
            if isinstance(page, Exception):
                raise page
            return page

        monkeypatch.setattr(PipefyClient, "_execute_api_query", execute)
        return calls

    return respond


def test_reads_every_page(api) -> None:
    calls = api({None: _page(["1", "2"], "a"), "a": _page(["3"], "b"), "b": _page(["4"], None)})
    result = pipefy_pipeline.load_pipefy_cards()
    assert calls == [None, "a", "b"]
    assert result.cards["ticket_id"].tolist() == ["1", "2", "3", "4"]
    assert result.is_demo is False


def test_failure_in_any_page_is_reported_as_demo_data(api) -> None:
    api({None: _page(["1"], "a"), "a": PipefyConnectionError("fora do ar")})
    result = pipefy_pipeline.load_pipefy_cards()
    assert result.is_demo is True
    assert "falhou" in result.reason
    assert "token-de-teste" not in result.reason
    assert "1" not in result.cards["ticket_id"].tolist()


def test_repeated_cursor_stops_instead_of_looping(api) -> None:
    api({None: _page(["1"], "a"), "a": _page(["2"], "a")})
    with pytest.raises(PipefyGraphQLError, match="cursor"):
        PipefyClient(token="token-de-teste").fetch_all_cards("1")


def test_demo_uses_the_date_of_its_own_data(api, monkeypatch) -> None:
    monkeypatch.setenv("PIPEFY_PIPE_ID", "")
    result = pipefy_pipeline.load_pipefy_cards()
    assert result.is_demo is True
    assert "PIPEFY_PIPE_ID" in result.reason
    assert result.reference_ts == result.cards["updated_at"].max()
    assert result.cards["sla_status"].nunique() == 3
