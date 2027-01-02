# Automation and Operations Center

[Português](README.md) · **English**

[![CI](https://github.com/samuelmaia-analytics/central-automacao-operacoes/actions/workflows/ci.yml/badge.svg)](https://github.com/samuelmaia-analytics/central-automacao-operacoes/actions/workflows/ci.yml)

Anyone running a service queue needs to know what is overdue, what has no owner and where to start. This project reads Pipefy cards and tickets from a file, calculates deadlines, picks the most urgent alert for each item and shows everything in a dashboard.

[Open the demo](https://central-automacao-operacoes.streamlit.app/), which uses example data. The dashboard is in Portuguese.

![Pipefy dashboard with total, overdue, at-risk, unassigned and critical cards](assets/painel.png)

## How it works

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/diagrama-en-claro-celular.svg">
  <source media="(max-width: 640px)" srcset="assets/diagrama-en-celular.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/diagrama-en-claro.svg">
  <img src="assets/diagrama-en.svg" alt="Diagram with two paths, Pipefy cards and tickets from a file, leading to the dashboard" width="960">
</picture>

- **One alert per item.** For Pipefy cards, the order is overdue, critical, unassigned, stalled, at risk and bottleneck. A bottleneck in a phase never hides an overdue card.
- **The data source is always visible.** If any page of the Pipefy read fails, the dashboard uses the example data and states why.
- **Checks before saving.** Empty or repeated identifiers, and a resolution dated before the first response, prevent the data from being saved.

## What the demo shows

| Data | Result |
|---|---|
| 30 example Pipefy cards | 10 overdue, 9 at risk and 11 on time |
| 8,469 example tickets | 1,365 set aside because the resolution comes before the first response |
| 7,104 tickets analyzed | 5,700 open, 50 of them overdue |

Deadlines are calculated on the date of the data itself: April 2026 for the cards and June 2023 for the tickets. To reproduce the ticket figures, run `python -m scripts.build_demo_sample`.

## How to run

Use Python 3.11 or 3.12.

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

To read a real Pipefy pipe, set these variables in a `.env` file, which stays out of Git:

```bash
PIPEFY_TOKEN=
PIPEFY_PIPE_ID=
USE_PIPEFY_MOCK=false
```

To process a ticket file:

```bash
python main.py --input tickets.csv
```

With `--separate-inconsistent-dates`, records with inconsistent dates go to a separate file and the others continue.

To run the tests:

```bash
python -m pytest
```

## Limits

- The results show how the rules behave. No time savings were measured in a real operation.
- The Pipefy tests use simulated responses and do not call the API.
- The ticket data has no opening date. The deadline counts from the first response, and the 2,819 tickets still without one appear as "at risk".
- The dashboard has no login. Add access control before using real data.

## Documentation

These documents are in Portuguese.

- [Pipefy card rules](docs/automation_rules_pipefy.md)
- [Ticket rules](docs/business_rules.md)
- [Pipefy integration](docs/pipefy_integration.md)
- [Architecture](docs/project_architecture.md)
- [Governance](docs/data_governance.md) and [privacy](docs/lgpd_compliance.md)

## License

[CC BY-NC 4.0](LICENSE): non-commercial use, with attribution.

## Author

**Samuel de Andrade Maia**, Analyst, Data Engineering at Avanade since October 2026. This is a personal project. The code, data and results do not represent work delivered by Avanade or its clients.

[LinkedIn](https://www.linkedin.com/in/samuelmaia-analytics/) · [Portfolio](https://www.samuelmaia-analytics.com.br/en.html) · [Resume in PDF (Portuguese)](https://samuelmaia-analytics.github.io/samuelmaia-analytics/assets/Samuel_Maia_Curriculo.pdf)
