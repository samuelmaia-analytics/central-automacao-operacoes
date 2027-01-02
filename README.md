# Central de Automação e Operações

**Português** · [English](README.en.md)

[![CI](https://github.com/samuelmaia-analytics/central-automacao-operacoes/actions/workflows/ci.yml/badge.svg)](https://github.com/samuelmaia-analytics/central-automacao-operacoes/actions/workflows/ci.yml)

Quem acompanha uma fila de atendimento precisa saber o que já passou do prazo, o que está sem responsável e por onde começar. Este projeto lê cards do Pipefy e chamados de um arquivo, calcula os prazos, escolhe o alerta mais urgente de cada demanda e mostra tudo em um painel.

[Abrir a demonstração](https://central-automacao-operacoes.streamlit.app/), com dados de exemplo.

![Painel do Pipefy com total de cards, vencidos, em risco, sem responsável e críticos](assets/painel.png)

## Como funciona

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/diagrama-pt-claro-celular.svg">
  <source media="(max-width: 640px)" srcset="assets/diagrama-pt-celular.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/diagrama-pt-claro.svg">
  <img src="assets/diagrama-pt.svg" alt="Diagrama com dois caminhos, cards do Pipefy e chamados em arquivo, até o painel" width="960">
</picture>

- **Um alerta por demanda.** Nos cards do Pipefy, a ordem é vencido, crítico, sem responsável, parado, em risco e gargalo. Assim, um gargalo da fase não esconde um card vencido.
- **Origem sempre visível.** Se a leitura do Pipefy falhar em qualquer página, o painel usa os dados de exemplo e avisa o motivo.
- **Conferência antes de gravar.** Identificador vazio ou repetido e resolução anterior à primeira resposta impedem a gravação.

## O que aparece na demonstração

| Dados | Resultado |
|---|---|
| 30 cards de exemplo do Pipefy | 10 vencidos, 9 em risco e 11 dentro do prazo |
| 8.469 chamados de exemplo | 1.365 separados porque a resolução vem antes da primeira resposta |
| 7.104 chamados analisados | 5.700 abertos, 50 deles vencidos |

Os prazos são calculados na data dos próprios dados: abril de 2026 nos cards e junho de 2023 nos chamados. Para refazer os números dos chamados, execute `python -m scripts.build_demo_sample`.

## Como executar

Use Python 3.11 ou 3.12.

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

Para ler um Pipefy real, defina estas variáveis em um arquivo `.env`, que fica fora do Git:

```bash
PIPEFY_TOKEN=
PIPEFY_PIPE_ID=
USE_PIPEFY_MOCK=false
```

Para processar um arquivo de chamados:

```bash
python main.py --input chamados.csv
```

Com `--separate-inconsistent-dates`, os registros com datas incoerentes vão para um arquivo separado e os demais seguem.

Para rodar os testes:

```bash
python -m pytest
```

## Limites

- Os resultados mostram o funcionamento das regras. Não houve medição de ganho de tempo em uma operação real.
- Os testes da leitura do Pipefy usam respostas simuladas, sem acessar a API.
- A base de chamados não traz a data de abertura. O prazo é contado a partir da primeira resposta, e os 2.819 chamados ainda sem resposta aparecem como "em risco".
- O painel não tem login. Antes de usar dados reais, é preciso incluir controle de acesso.

## Documentação

- [Regras dos cards do Pipefy](docs/automation_rules_pipefy.md)
- [Regras dos chamados](docs/business_rules.md)
- [Integração com o Pipefy](docs/pipefy_integration.md)
- [Arquitetura](docs/project_architecture.md)
- [Governança](docs/data_governance.md) e [privacidade](docs/lgpd_compliance.md)

## Licença

[CC BY-NC 4.0](LICENSE): uso não comercial, com atribuição.

## Autor

**Samuel de Andrade Maia**, Analyst, Data Engineering na Avanade desde outubro de 2026. Este é um projeto pessoal. O código, os dados e os resultados não representam entregas da Avanade nem de seus clientes.

[LinkedIn](https://www.linkedin.com/in/samuelmaia-analytics/) · [Portfólio](https://www.samuelmaia-analytics.com.br/) · [Currículo em PDF](https://samuelmaia-analytics.github.io/samuelmaia-analytics/assets/Samuel_Maia_Curriculo.pdf)
