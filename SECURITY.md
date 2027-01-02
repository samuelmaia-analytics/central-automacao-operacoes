# Segurança

[English](SECURITY.en.md)

Projeto pessoal de portfólio. As correções são feitas só na versão atual da `main`.

## Como avisar sobre uma falha

Use o [aviso privado do GitHub](https://github.com/samuelmaia-analytics/central-automacao-operacoes/security/advisories/new). Não abra uma issue pública.

Conte qual arquivo ou função é afetado, como repetir o problema e o que ele permite fazer. Não envie senhas, tokens nem dados pessoais reais. Não há prazo garantido de resposta nem recompensa.

## O que já protege o projeto

- **Mudanças na `main`:** só por pull request, com lint, formatação e testes aprovados. Force push e exclusão da branch são bloqueados.
- **Token do Pipefy:** é lido de variável de ambiente, e o arquivo `.env` fica fora do Git.
- **Falha na leitura:** se uma página do Pipefy falhar, a lista incompleta é descartada. O painel passa a usar dados de exemplo e avisa.
- **No GitHub:** CodeQL, busca de segredos com bloqueio no envio e alertas de bibliotecas vulneráveis estão ligados.

## Limites conhecidos

- O painel não tem login. Antes de usar dados reais, é preciso incluir controle de acesso.
- A leitura do Pipefy foi testada com respostas simuladas, sem acessar a API.

Conferido em 02/01/2027.
