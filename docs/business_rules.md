# Regras de Negócio

## Objetivo
Formalizar as regras que sustentam cálculo de SLA, priorização automática, criticidade e alertas operacionais.

## Escopo
- Regras de SLA por prioridade.
- Regras de criticidade operacional.
- Regras de alerta com severidade e ação recomendada.

## Entradas
- `ticket_status`
- `ticket_priority`
- `prioridade_automatica`
- `first_response_time`
- `time_to_resolution`
- `idade_ticket_horas`
- `sla_horas`

## Saídas
- `status_sla`
- `risco_atraso`
- `prioridade_automatica`
- `flag_demanda_critica`
- `tipo_alerta`
- `severidade`
- `acao_recomendada`

## Riscos
- Superclassificação de criticidade em tickets já resolvidos.
- Interpretação ambígua de risco sem contexto de status.
- Variação de semântica entre regra operacional e regra analítica.

## Controles
- SLA por prioridade:
  - `critical` 24h
  - `high` 48h
  - `medium` 72h
  - `low` 96h
- Chamado aberto há mais tempo que o prazo da prioridade fica como `SLA vencido`. A idade é contada a partir da primeira resposta, porque a base não traz a data de abertura.
- Chamado aberto dentro do prazo ou ainda sem primeira resposta fica como `SLA em risco`.
- Quando mais de um alerta se aplica, o vencido vem primeiro, depois o crítico e então os demais.
- Criticidade operacional no dashboard considera tickets abertos com SLA vencido ou prioridade automática crítica. Estar apenas em risco não torna o ticket crítico.
- Quando a base não traz o responsável, o painel mostra "não disponível" e o Índice de Saúde Operacional não desconta pontos por isso.
- Regras de alerta explicitadas por tipo, severidade e ação recomendada.
- Revisão periódica das regras com áreas de negócio.

## Fluxo de decisão das regras
```mermaid
flowchart TD
    A[Ticket de entrada] --> B{Status aberto?}
    B -- Não --> C[Sem alerta crítico]
    B -- Sim --> D{Dentro do SLA?}
    D -- Sim --> E[Operacao normal]
    D -- Não --> F[SLA em risco ou vencido]
    F --> G{Prioridade critica?}
    G -- Sim --> H[flag_demanda_critica = true]
    G -- Não --> I[Monitorar risco de atraso]
    H --> J[Gerar tipo_alerta e severidade]
    I --> J
    J --> K[Definir acao_recomendada]
```
