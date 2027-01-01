# Central de Automação e Operações - Regras de Automação Pipefy

## Regras de SLA
1. **SLA vencido**
   - `due_date < agora` e card aberto; ou
   - card encerrado depois de `due_date`. Conta como atraso, mas não gera alerta de prazo.
2. **SLA em risco**
   - `due_date` vence em até 2 dias e card aberto.

## Regras de risco
1. **Card parado**
   - Card aberto sem atualização por muitos dias (threshold padrão: 5).
2. **Demanda sem responsável**
   - `assignee` vazio ou `Unassigned`.
3. **Prioridade crítica**
   - Prioridade `Crítica`; ou
   - card vencido em fase inicial (`Nova solicitação`, `Triagem`, `Em análise`).
4. **Gargalo de workflow**
   - concentração alta de cards em uma fase (>=35% do aberto e pelo menos 3 cards).

## Ordem dos alertas
Cada card mostra um alerta. Quando mais de uma regra se aplica, vale a mais urgente:

1. `SLA vencido`
2. `Prioridade crítica`
3. `Sem responsável`
4. `Card parado`
5. `SLA em risco`
6. `Gargalo de workflow`

## Data de referência
Com a API, "agora" é o momento da leitura. Com os dados de exemplo, é a última atualização encontrada neles, para o resultado não mudar com o passar dos dias.

## Regras de recomendação automática
Com base no alerta gerado:
- `SLA vencido` -> **Priorizar atendimento**
- `Sem responsável` -> **Atribuir responsável**
- `Prioridade crítica` -> **Escalar para liderança**
- `Gargalo de workflow` -> **Redistribuir demanda**
- `Card parado` -> **Revisar processo**
- fase `Aguardando cliente` -> **Aguardar retorno do cliente**
- demais casos -> **Encerrar ou atualizar status**

## Motor de regras (Mermaid)
```mermaid
flowchart TD
    A[Card Pipefy] --> B{Card aberto?}
    B -- Não --> C[Sem risco alto]
    B -- Sim --> D{due_date expirou?}
    D -- Sim --> E[SLA vencido]
    D -- Não --> F{vence em até 2 dias?}
    F -- Sim --> G[SLA em risco]
    F -- Não --> H[Dentro do SLA]
    E --> I[Classificar risco e alerta]
    G --> I
    H --> I
    I --> J[Definir recommended_action]
```

## Colunas geradas
- `sla_status`
- `risk_level`
- `automation_alert`
- `recommended_action`

## Exemplos práticos
- Card sem dono e vencendo amanhã: `SLA em risco`, `Médio`, `Sem responsável`, ação `Atribuir responsável`.
- Card crítico vencido em triagem: `SLA vencido`, `Alto`, alerta `SLA vencido`, ação `Priorizar atendimento`.
- Fase com concentração elevada e sem alerta mais urgente: `Gargalo de workflow`, ação `Redistribuir demanda`.
