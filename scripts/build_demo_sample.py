"""Rebuild the demo dataset from its own original columns: python -m scripts.build_demo_sample

Ages and deadlines use the latest date found in the data, so the result does not
change with the day the script runs.
"""

from __future__ import annotations

import json
from dataclasses import asdict

import pandas as pd

from src.analytics.kpis import compute_kpis
from src.automation.report_generator import generate_markdown_report
from src.config.settings import PROJECT_ROOT, REPORT_OUTPUT_FILE
from src.quality.data_quality import build_quality_summary, require_publishable_data, split_inconsistent_dates
from src.transformation.transform_data import transform_tickets

SAMPLES = PROJECT_ROOT / "data" / "samples"
SAMPLE_FILE = SAMPLES / "tickets_enriched_portfolio.csv"
SEPARATED_FILE = SAMPLES / "tickets_separated_portfolio.csv"
SUMMARY_FILE = SAMPLES / "tickets_portfolio_summary.json"
FIRST_DERIVED_COLUMN = "tempo_de_resolucao"


def load_original() -> pd.DataFrame:
    current = pd.read_csv(SAMPLE_FILE)
    original = current.loc[:, : current.columns[current.columns.get_loc(FIRST_DERIVED_COLUMN) - 1]]
    if SEPARATED_FILE.exists():
        original = pd.concat([original, pd.read_csv(SEPARATED_FILE)], ignore_index=True)
    return original.sort_values("ticket_id", ignore_index=True)


def main() -> None:
    original = load_original()
    dates = original[["first_response_time", "time_to_resolution"]].apply(pd.to_datetime)
    reference_ts = dates.max().max()

    valid, separated = split_inconsistent_dates(transform_tickets(original, reference_ts=reference_ts))
    quality = build_quality_summary(valid, separated=len(separated))
    require_publishable_data(valid, quality)

    report = generate_markdown_report(valid, compute_kpis(valid), quality=quality)
    valid.to_csv(SAMPLE_FILE, index=False)
    separated[original.columns].to_csv(SEPARATED_FILE, index=False)
    summary = {"data_referencia": reference_ts.strftime("%d/%m/%Y %H:%M"), **asdict(quality)}
    SUMMARY_FILE.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    REPORT_OUTPUT_FILE.write_text(report + "\n", encoding="utf-8")
    print(f"Referência: {reference_ts} | válidos: {len(valid)} | separados: {len(separated)}")


if __name__ == "__main__":
    main()
